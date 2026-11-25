#!/usr/bin/env python3
"""robustness_report.py - count T-149 resilience events from telemetry events.jsonl.

This is the event-count slice used by the report; the six-number report stays T-148.
  python tools/robustness_report.py [--lab PATH] [--events PATH] [--out PATH]
With no --out the JSON goes to stdout. Input is append-only events.jsonl; nothing is rewritten.
"""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import telemetry_run as T


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    lab = _arg(argv, "--lab")
    default_events = os.path.join(lab, "Claude", "plan", "telemetry", "events.jsonl") if lab else T.EVENTS
    events = _arg(argv, "--events", default_events)
    out = _arg(argv, "--out")
    counts = T.event_counts(events)
    payload = {"src": "robustness_report/events-only", "ts": T._iso(time.time()),
               "events": counts, "total": sum(counts.values())}
    text = json.dumps(payload, ensure_ascii=False)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
