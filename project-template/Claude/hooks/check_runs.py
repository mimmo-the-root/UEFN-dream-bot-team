#!/usr/bin/env python3
"""check_runs.py (T-075): fail when a NEW run row says model 'unknown'.
Usage: python Claude/hooks/check_runs.py [runs.jsonl] [--since 2026-11-19T03:00:00Z]
Rows with ts_start before the cutoff are old history and are left as they are. Lines that are not valid JSON are
counted and reported but never make the check fail (they are old damage, not new runs). Exit 0 = ok, 1 = a new row
says unknown, 2 = file missing."""
import json, os, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

CUTOFF = "2026-11-19T03:00:00Z"  # the day the run hook started writing the real provider/model

def check(path, since=CUTOFF):
    """-> (new_rows, unknown_rows, bad_lines)"""
    new = unknown = bad = 0
    with open(path, encoding="utf-8-sig") as f:
        for ln in f:
            if not ln.strip():
                continue
            try:
                r = json.loads(ln)
            except Exception:
                bad += 1
                continue
            if str(r.get("ts_start") or r.get("ts") or "") < since:
                continue
            new += 1
            if str(r.get("model", "unknown")).strip().lower() in ("unknown", "", "none"):
                unknown += 1
    return new, unknown, bad

def main(argv):
    since = CUTOFF
    if "--since" in argv:
        i = argv.index("--since")
        since = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    path = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan", "telemetry", "runs.jsonl")
    if not os.path.isfile(path):
        print(_msg("check_runs.check_runs_no_file") % path)
        return 2
    new, unknown, bad = check(path, since)
    print(_msg("check_runs.check_runs_new_rows_unknown") % (new, unknown, bad))
    return 1 if unknown else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
