#!/usr/bin/env python3
"""telemetry_run.py - append ONE row per run to Claude/plan/telemetry/runs.jsonl (T-022) and resilience events (T-149).

  python Claude/hooks/telemetry_run.py add --agent coder --alias sonnet --start ISO --end ISO --outcome done [--area X] [--cmd X] [--notes X]
  python Claude/hooks/telemetry_run.py record --worker cod|opencode --cmd NNN-name --start ISO --end ISO [--agent X] [--out PATH]
  python Claude/hooks/telemetry_run.py resolve --start ISO --end ISO     # prints the model found, writes nothing
  python Claude/hooks/telemetry_run.py event --kind owner_intervention|blocked_window|context_loss [--detail X] [--who X] [--at ISO] [--out PATH]
  python Claude/hooks/telemetry_run.py count-events [--events PATH]      # prints counts, writes nothing
  python Claude/hooks/telemetry_run.py sync-answers [--answers PATH] [--events PATH] [--state PATH]

`record` is the relay path: one row per finished Cod, OpenCode or background-agent command, not only
when a Claude Code subagent stops. Malformed runs.jsonl lines are never fatal: they are ignored when
reading and quarantined in runs.jsonl.corrupt before the next row is appended.

Provider/model come from the router (Dream Router, %USERPROFILE%/.dream-router): usage-72h.json (hourly buckets per
provider/model, the router's own ledger) for the run's time window; if no bucket matches, GET /router/state "last"
(only when it is recent). Nothing found -> model "unknown", model_source "none" (never an agent type or alias).
The router has no alias table: every Claude alias is routed to whatever the chain picks, so the ledger is the map.
Append-only: the file is only ever opened with 'a'. New rows carry "src":"telemetry_run" (old rows do not); the test
checks only those. Row format: Claude/plan/telemetry/README.md."""
import hashlib, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(PROJECT, "Claude", "plan", "telemetry", "runs.jsonl")
EVENTS = os.path.join(PROJECT, "Claude", "plan", "telemetry", "events.jsonl")
EVENT_TYPES = ("owner_intervention", "blocked_window", "context_loss")
EVENT_ALIASES = {"owner_answer": "owner_intervention", "blocking_window": "blocked_window",
                 "limit_busy": "blocked_window", "session_compact": "context_loss"}
ANSWERS = os.path.join(PROJECT, "Claude", "plan", "ANSWERS.md")
ANSWERS_STATE = os.path.join(PROJECT, "Claude", "plan", "telemetry", "answers-sync.json")
ROUTER_HOME = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
ROUTER_PORT = int(os.environ.get("DREAM_ROUTER_PORT", "8787"))
SRC = "telemetry_run"
WORKERS = ("cod", "opencode", "background")


def _ts(s):
    if s is None:
        return time.time()
    if isinstance(s, (int, float)):
        return float(s)
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()


def _ts_lenient(s):
    """T-835: for the hook command `add`: an unreplaced placeholder such as {{start_time}} or any non-ISO text means the current time (never a traceback)."""
    try:
        if isinstance(s, str) and "{{" in s:
            return time.time()
        return _ts(s)
    except (ValueError, TypeError, OverflowError):
        return time.time()


def _iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def from_ledger(t0, t1, ledger):
    """Models that answered in [t0, t1] by hourly bucket: [(provider, model, requests)], biggest first."""
    h0, h1, out = int(t0 // 3600), int(t1 // 3600), []
    for e in (ledger or {}).values():
        n = sum(v[2] for h, v in e.get("hours", {}).items() if h0 <= int(h) <= h1)
        if n > 0:
            out.append((e["provider"], e["model"], n))
    return sorted(out, key=lambda x: -x[2])


def resolve(t0, t1, ledger=None, state=None):
    """-> (model 'provider/model' or 'unknown', models list, model_source 'router-log'|'router-state'|'none')."""
    if ledger is None:
        try:
            with open(os.path.join(ROUTER_HOME, "usage-72h.json"), encoding="utf-8") as f:
                ledger = json.load(f)
        except (OSError, ValueError):
            ledger = {}
    hit = from_ledger(t0, t1, ledger)
    if hit:
        ms = ["%s/%s" % (p, m) for p, m, _ in hit]
        return ms[0], ms, "router-log"
    if state is None:
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/router/state" % ROUTER_PORT, timeout=3) as r:
                state = json.load(r)
        except Exception:
            state = {}
    last = (state or {}).get("last") or {}
    if last.get("model") and time.time() - float(last.get("at", 0)) < 600 and t1 >= time.time() - 600:
        m = "%s/%s" % (last.get("provider", "?"), last["model"])
        return m, [m], "router-state"
    return "unknown", [], "none"


def build_row(agent, alias, t0, t1, outcome, area="", cmd="", notes="", ledger=None, state=None, worker="cod"):
    model, models, source = resolve(t0, t1, ledger, state)
    return {"src": SRC, "worker": worker if worker in WORKERS else "cod", "ts_start": _iso(t0), "ts_end": _iso(t1),
            "cmd": cmd, "area": area, "agent": agent, "alias": alias,
            "model": model, "model_source": source, "models": models, "switched_model": len(models) > 1,
            "outcome": outcome, "notes": notes[:120]}


def read_rows(path=None):
    """-> (valid JSON-object rows, number of corrupt lines). Blank lines are ignored, not corrupt."""
    path = path or RUNS
    rows, bad = [], 0
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return rows, bad
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if not isinstance(row, dict):
            bad += 1
            continue
        rows.append(row)
    return rows, bad


def repair_runs(path=None):
    """Move corrupt lines to <path>.corrupt and keep every valid row. Returns the number repaired."""
    path = path or RUNS
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return 0
    good, bad = [], []
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if isinstance(row, dict):
            good.append(line)
        else:
            bad.append(line)
    if not bad:
        return 0
    with open(path + ".corrupt", "a", encoding="utf-8", newline="\n") as f:
        for line in bad:
            f.write(line + "\n")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in good:
            f.write(line + "\n")
    return len(bad)


def append_row(row, path=None):
    path = path or RUNS
    repair_runs(path)   # old corrupt lines never block a new run row; their text is archived, not lost
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:   # append-only for valid rows, never 'w' for a clean file
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def record_worker_run(worker, cmd, t0, t1, agent="", alias="", area="", outcome="done", notes="",
                      path=None, ledger=None, state=None):
    """One run row per finished relay command; a repeated cmd/worker never writes twice."""
    path = path or RUNS
    rows, _ = read_rows(path)
    if any(r.get("src") == SRC and r.get("cmd") == cmd and r.get("worker") == worker for r in rows):
        return None
    row = build_row(agent or worker, alias, t0, t1, outcome, area, cmd, notes, ledger, state, worker)
    append_row(row, path)
    return row


def event_row(kind, detail="", who="", ts=None):
    """One T-149 event: {"ts","event","detail","who"}, no run text and no secrets."""
    if kind not in EVENT_TYPES:
        raise ValueError("unknown event %r; expected one of %s" % (kind, ", ".join(EVENT_TYPES)))
    return {"ts": _iso(_ts(ts)), "event": kind, "detail": str(detail)[:120], "who": str(who)[:40]}


def append_event(row, path=None):
    path = path or EVENTS
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def event_counts(path=None):
    """Counts only the three T-149 event types; malformed and other rows are ignored."""
    path = path or EVENTS
    counts = {kind: 0 for kind in EVENT_TYPES}
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return counts
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        kind = row.get("event")
        kind = EVENT_ALIASES.get(kind, kind)
        if kind in counts:
            counts[kind] += 1
    return counts


def answer_keys(path=None):
    path = path or ANSWERS
    keys = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return keys
    for line in lines:
        text = line.strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}.*\|", text) or text.startswith(">>>"):
            keys.append(hashlib.sha1(text.encode("utf-8")).hexdigest())
    return keys


def _load_json(path, fallback):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else fallback
    except (OSError, ValueError):
        return fallback


def sync_answers(answers_path=None, events_path=None, state_path=None):
    answers_path = answers_path or ANSWERS
    events_path = events_path or EVENTS
    state_path = state_path or ANSWERS_STATE
    keys = answer_keys(answers_path)
    state = _load_json(state_path, {})
    seen = state.get("keys") if isinstance(state.get("keys"), list) else []
    seen_set = set(str(item) for item in seen)
    fresh = [key for key in keys if key not in seen_set]
    for key in fresh:
        append_event(event_row("owner_intervention", "new answer in ANSWERS.md", "owner"), events_path)
    os.makedirs(os.path.dirname(os.path.abspath(state_path)), exist_ok=True)
    with open(state_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"keys": keys}, f, ensure_ascii=False)
        f.write("\n")
    return len(fresh)


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    if not argv or argv[0] not in ("add", "record", "resolve", "event", "count-events", "sync-answers"):
        print(__doc__)
        return 2
    if argv[0] == "event":
        try:
            row = event_row(_arg(argv, "--kind"), _arg(argv, "--detail", ""), _arg(argv, "--who", "cod"),
                            _arg(argv, "--at", _arg(argv, "--ts")))
        except ValueError as error:
            print(str(error))
            return 2
        append_event(row, _arg(argv, "--out"))
        print(json.dumps(row, ensure_ascii=False))
        return 0
    if argv[0] == "count-events":
        print(json.dumps(event_counts(_arg(argv, "--events"))))
        return 0
    if argv[0] == "sync-answers":
        print(json.dumps({"new_answers": sync_answers(_arg(argv, "--answers"), _arg(argv, "--events"),
                                                       _arg(argv, "--state"))}, ensure_ascii=False))
        return 0
    if argv[0] == "add":
        t0, t1 = _ts_lenient(_arg(argv, "--start")), _ts_lenient(_arg(argv, "--end"))
    else:
        t0, t1 = _ts(_arg(argv, "--start")), _ts(_arg(argv, "--end"))
    if argv[0] == "resolve":
        print(json.dumps(resolve(t0, t1)))
        return 0
    if argv[0] == "record":
        row = record_worker_run(_arg(argv, "--worker", "cod"), _arg(argv, "--cmd", ""), t0, t1,
                                _arg(argv, "--agent", ""), _arg(argv, "--alias", ""), _arg(argv, "--area", ""),
                                _arg(argv, "--outcome", "done"), _arg(argv, "--notes", ""), _arg(argv, "--out"))
        print(json.dumps(row or {"recorded": False}, ensure_ascii=False))
        return 0
    row = build_row(_arg(argv, "--agent", ""), _arg(argv, "--alias", ""), t0, t1, _arg(argv, "--outcome", "done"),
                    _arg(argv, "--area", ""), _arg(argv, "--cmd", ""), _arg(argv, "--notes", ""))
    append_row(row)
    print("%s %s" % (row["model"], row["model_source"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
