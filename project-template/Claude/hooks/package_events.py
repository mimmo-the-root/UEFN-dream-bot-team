#!/usr/bin/env python3
"""package_events.py - one-line writers for the package path shown on the Architecture page (T-219).

Appends {"event": assigned|gate|integration|release, "pkg": "395", "worker": "cod", "sha": "...", "ts": ISO}
to plan/telemetry/events.jsonl (the file the worker heartbeats already use). `assigned` is written once per package.
CLI: python package_events.py <claude_dir> <event> <pkg> [worker] [sha]
"""
import json
import os
import sys
import time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

EVENTS = ("assigned", "gate", "integration", "release")


def _path(claude_dir):
    return os.path.join(claude_dir, "plan", "telemetry", "events.jsonl")


def _has(path, event, pkg):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for ln in f:
                if '"%s"' % event in ln and '"pkg":"%s"' % pkg in ln.replace(" ", ""):
                    return True
    except OSError:
        pass
    return False


def emit(claude_dir, event, pkg, worker="", sha="", once=True):
    """Never raises. Returns True when a row was written."""
    try:
        if event not in EVENTS or not pkg:
            return False
        p = _path(claude_dir)
        pkg = str(pkg).lower()
        if once and _has(p, event, pkg):
            return False
        os.makedirs(os.path.dirname(p), exist_ok=True)
        row = {"event": event, "pkg": pkg, "worker": worker or "", "sha": sha or "",
               "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(p, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n")
        return True
    except (OSError, TypeError, ValueError):
        return False


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3:
        print(_msg("package_events.usage_package_events_py_claude"))
        sys.exit(2)
    print("written" if emit(a[0], a[1], a[2], a[3] if len(a) > 3 else "", a[4] if len(a) > 4 else "", once=a[1] == "assigned") else "skipped")
