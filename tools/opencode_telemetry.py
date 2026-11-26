#!/usr/bin/env python3
"""opencode_telemetry.py - read OpenCode's own storage and write worker telemetry (T-165).

  python tools/opencode_telemetry.py read [--storage DIR]
  python tools/opencode_telemetry.py probe --cmd NNN-name [--storage DIR] [--events PATH] [--runs PATH]
  python tools/opencode_telemetry.py watch --cmd NNN-name [--interval 30] [--once] [--storage DIR] [--events PATH] [--runs PATH]

Storage is the OpenCode folder with its SQLite database (message/session tables). Only providerID, modelID and token
counters are read. Prompt text, token values and personal paths are never printed or stored.
"""
import json, os, sqlite3, sys, time
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DEFAULT_STORAGE = os.path.join(os.path.expanduser("~"), ".local", "share", "opencode")
EVENTS = os.path.join(ROOT, "plan", "telemetry", "events.jsonl")
RUNS = os.path.join(ROOT, "plan", "telemetry", "runs.jsonl")
WORKER = "opencode"
INTERVAL = 30


def _iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _int(value):
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def db_path(storage=None):
    storage = storage or DEFAULT_STORAGE
    if os.path.isfile(storage):
        return storage
    direct = os.path.join(storage, "opencode.db")
    if os.path.isfile(direct):
        return direct
    for root, _dirs, files in os.walk(storage):
        for name in sorted(files):
            if name.endswith(".db"):
                return os.path.join(root, name)
    return None


def collect(storage=None):
    out = {"session": "", "provider": "unknown", "model": "unknown", "tokens_in": 0,
           "tokens_out": 0, "tokens_reasoning": 0, "tokens_cache_read": 0,
           "tokens_cache_write": 0, "tokens_cache": 0, "messages": 0, "last_ts": 0}
    path = db_path(storage)
    if not path:
        return out
    connection = None
    try:
        connection = sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)
        rows = connection.execute("select session_id, data from message order by time_created desc").fetchall()
        try:   # newest message of ANY session: proof that OpenCode is doing something right now (ms or s epoch)
            t = connection.execute("select max(time_created) from message").fetchone()[0] or 0
            out["last_ts"] = int(t / 1000) if t > 10 ** 11 else int(t)
        except (sqlite3.Error, TypeError, ValueError):
            pass
    except (OSError, sqlite3.Error):
        return out
    finally:
        if connection is not None:
            connection.close()
    current = None
    for session_id, raw in rows:
        try:
            data = json.loads(raw)
        except (TypeError, ValueError):
            continue
        if data.get("role") != "assistant":
            continue
        sid = str(session_id or "")
        if current is None:
            current = sid
        if sid and current and sid != current:
            continue
        if not out["session"]:
            out["session"] = sid or current
        if out["provider"] == "unknown" and data.get("providerID") and data.get("modelID"):
            out["provider"] = str(data["providerID"])
            out["model"] = str(data["modelID"])
        tokens = data.get("tokens") or {}
        cache = tokens.get("cache") or {}
        out["tokens_in"] += _int(tokens.get("input"))
        out["tokens_out"] += _int(tokens.get("output"))
        out["tokens_reasoning"] += _int(tokens.get("reasoning"))
        out["tokens_cache_read"] += _int(cache.get("read"))
        out["tokens_cache_write"] += _int(cache.get("write"))
        out["messages"] += 1
    out["tokens_cache"] = out["tokens_cache_read"] + out["tokens_cache_write"]
    return out


def append_jsonl(path, row):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def heartbeat_row(cmd, snapshot, ts=None, source="worker"):
    return {"ts": _iso(time.time() if ts is None else ts), "event": "worker_heartbeat",
            "worker": WORKER, "cmd": cmd, "session": snapshot["session"], "source": source,
            "provider": snapshot["provider"], "model": snapshot["model"],
            "tokens_in": snapshot["tokens_in"], "tokens_out": snapshot["tokens_out"], "tokens_cache": snapshot["tokens_cache"],
            "last_msg_ts": snapshot.get("last_ts", 0), "detail": cmd, "who": WORKER}


def beat(cmd, storage=None, events=None, ts=None, source="worker"):
    """Write ONE heartbeat row (no worker_end, no run row): what the watchdog calls every cycle while OpenCode has a package running.
    Rows written by the watchdog carry source=watchdog and never prove worker progress."""
    row = heartbeat_row(cmd, collect(storage), ts, source)
    append_jsonl(events or EVENTS, row)
    return row


def worker_end_row(cmd, snapshot, ts=None):
    return {"ts": _iso(time.time() if ts is None else ts), "event": "worker_end",
            "worker": WORKER, "cmd": cmd, "session": snapshot["session"],
            "provider": snapshot["provider"], "model": snapshot["model"],
            "tokens_in": snapshot["tokens_in"], "tokens_out": snapshot["tokens_out"],
            "tokens_reasoning": snapshot["tokens_reasoning"],
            "tokens_cache_read": snapshot["tokens_cache_read"],
            "tokens_cache_write": snapshot["tokens_cache_write"],
            "tokens_cache": snapshot["tokens_cache"], "detail": cmd, "who": WORKER}


def run_row(cmd, snapshot, ts=None):
    return {"src": "opencode_telemetry", "ts": _iso(time.time() if ts is None else ts),
            "worker": WORKER, "cmd": cmd, "session": snapshot["session"],
            "provider": snapshot["provider"], "model": snapshot["model"],
            "tokens_in": snapshot["tokens_in"], "tokens_out": snapshot["tokens_out"],
            "tokens_reasoning": snapshot["tokens_reasoning"],
            "tokens_cache": snapshot["tokens_cache"],
            "tokens_cache_read": snapshot["tokens_cache_read"],
            "tokens_cache_write": snapshot["tokens_cache_write"],
            "messages": snapshot["messages"]}


def write_probe(cmd, storage=None, events=None, runs=None, ts=None):
    snapshot = collect(storage)
    heartbeat = heartbeat_row(cmd, snapshot, ts)
    end = worker_end_row(cmd, snapshot, ts)
    run = run_row(cmd, snapshot, ts)
    append_jsonl(events or EVENTS, heartbeat)
    append_jsonl(events or EVENTS, end)
    append_jsonl(runs or RUNS, run)
    return {"heartbeat": heartbeat, "worker_end": end, "run": run}


def watch(cmd, storage=None, events=None, runs=None, interval=INTERVAL, once=False,
          stop_after=None, now=None, sleep=None):
    clock = time.time if now is None else now
    nap = time.sleep if sleep is None else sleep
    beats = 0
    try:
        while True:
            snapshot = collect(storage)
            append_jsonl(events or EVENTS, heartbeat_row(cmd, snapshot, clock()))
            beats += 1
            if once or (stop_after is not None and beats >= stop_after):
                break
            nap(interval)
    except KeyboardInterrupt:
        pass
    snapshot = collect(storage)
    end = worker_end_row(cmd, snapshot, clock())
    run = run_row(cmd, snapshot, clock())
    append_jsonl(events or EVENTS, end)
    append_jsonl(runs or RUNS, run)
    return {"heartbeats": beats, "worker_end": end, "run": run}


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    action = argv[0]
    storage = _arg(argv, "--storage")
    if action == "read":
        print(json.dumps(collect(storage), ensure_ascii=False))
        return 0
    if action == "beat":
        print(json.dumps(beat(_arg(argv, "--cmd", WORKER), storage, _arg(argv, "--events")), ensure_ascii=False))
        return 0
    if action not in ("probe", "watch"):
        print(__doc__)
        return 2
    cmd = _arg(argv, "--cmd", WORKER)
    events = _arg(argv, "--events")
    runs = _arg(argv, "--runs")
    if action == "probe":
        result = write_probe(cmd, storage, events, runs)
    else:
        stop_after = _arg(argv, "--stop-after")
        result = watch(cmd, storage, events, runs,
                       interval=int(_arg(argv, "--interval", INTERVAL)),
                       once="--once" in argv,
                       stop_after=int(stop_after) if stop_after else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
