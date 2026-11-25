#!/usr/bin/env python3
"""telemetry_run.py - append ONE row per run to Claude/plan/telemetry/runs.jsonl (T-022) and resilience events (T-149).

  python Claude/hooks/telemetry_run.py add --agent coder --alias sonnet --start ISO --end ISO --outcome done [--area X] [--cmd X] [--notes X]
  python Claude/hooks/telemetry_run.py resolve --start ISO --end ISO     # prints the model found, writes nothing
  python Claude/hooks/telemetry_run.py event --kind owner_intervention|blocked_window|context_loss [--detail X] [--who X] [--at ISO] [--out PATH]
  python Claude/hooks/telemetry_run.py count-events [--events PATH]      # prints counts, writes nothing

Provider/model come from the router (Dream Router, %USERPROFILE%/.dream-router): usage-72h.json (hourly buckets per
provider/model, the router's own ledger) for the run's time window; if no bucket matches, GET /router/state "last"
(only when it is recent). Nothing found -> model "unknown", model_source "none" (never an agent type or alias).
The router has no alias table: every Claude alias is routed to whatever the chain picks, so the ledger is the map.
Append-only: the file is only ever opened with 'a'. New rows carry "src":"telemetry_run" (old rows do not); the test
checks only those. Row format: Claude/plan/telemetry/README.md."""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(PROJECT, "Claude", "plan", "telemetry", "runs.jsonl")
EVENTS = os.path.join(PROJECT, "Claude", "plan", "telemetry", "events.jsonl")
EVENT_TYPES = ("owner_intervention", "blocked_window", "context_loss")
ROUTER_HOME = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
ROUTER_PORT = int(os.environ.get("DREAM_ROUTER_PORT", "8787"))
SRC = "telemetry_run"


def _ts(s):
    if s is None:
        return time.time()
    if isinstance(s, (int, float)):
        return float(s)
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()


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


def build_row(agent, alias, t0, t1, outcome, area="", cmd="", notes="", ledger=None, state=None):
    model, models, source = resolve(t0, t1, ledger, state)
    return {"src": SRC, "ts_start": _iso(t0), "ts_end": _iso(t1), "cmd": cmd, "area": area, "agent": agent, "alias": alias,
            "model": model, "model_source": source, "models": models, "switched_model": len(models) > 1,
            "outcome": outcome, "notes": notes[:120]}


def append_row(row, path=None):
    path = path or RUNS
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:   # append-only, never 'w'
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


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
        kind = row.get("event")
        if kind in counts:
            counts[kind] += 1
    return counts


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    if not argv or argv[0] not in ("add", "resolve", "event", "count-events"):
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
    t0, t1 = _ts(_arg(argv, "--start")), _ts(_arg(argv, "--end"))
    if argv[0] == "resolve":
        print(json.dumps(resolve(t0, t1)))
        return 0
    row = build_row(_arg(argv, "--agent", ""), _arg(argv, "--alias", ""), t0, t1, _arg(argv, "--outcome", "done"),
                    _arg(argv, "--area", ""), _arg(argv, "--cmd", ""), _arg(argv, "--notes", ""))
    append_row(row)
    print("%s %s" % (row["model"], row["model_source"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
