#!/usr/bin/env python3
"""Progress beat: a long test or integrate run must not look like a stopped worker.

  python tools/progress_beat.py --lab LAB --worker cod|opencode --pkg NNN --note "running test_x"
  python tools/progress_beat.py --lab LAB --worker cod --pkg NNN [--every 300] --wrap -- <command...>

LAB is the project's Claude folder. One beat appends {event, worker, pkg, note, ts} to LAB/logs/progress.jsonl and
refreshes last_poll in LAB/relay/outbox/HEARTBEAT-<worker>.md (state / current / the rest are left alone).
--wrap runs the command, beats every --every seconds (default 300) until it ends, kills nothing, returns its exit code.
"""
import argparse, json, os, subprocess, sys, time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402


def beat(lab, worker, pkg="", note=""):
    os.makedirs(os.path.join(lab, "logs"), exist_ok=True)
    row = {"event": "progress", "worker": worker, "pkg": str(pkg), "note": note, "ts": int(time.time())}
    with open(os.path.join(lab, "logs", "progress.jsonl"), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    out = os.path.join(lab, "relay", "outbox")
    os.makedirs(out, exist_ok=True)
    hb = os.path.join(out, "HEARTBEAT-%s.md" % worker)
    stamp = "last_poll: " + time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        lines = open(hb, encoding="utf-8").read().splitlines()
    except OSError:
        lines = []
    for i, ln in enumerate(lines):
        if ln.startswith("last_poll:"):
            lines[i] = stamp
            break
    else:
        lines.append(stamp)
    with open(hb, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True)
    ap.add_argument("--worker", required=True, choices=("cod", "opencode"))
    ap.add_argument("--pkg", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--every", type=float, default=300)
    ap.add_argument("--wrap", action="store_true")
    ap.add_argument("cmd", nargs="*")
    a = ap.parse_args(argv)
    if not a.wrap:
        beat(a.lab, a.worker, a.pkg, a.note)
        return 0
    cmd = [c for c in a.cmd if c != "--"] if a.cmd[:1] == ["--"] else a.cmd
    if not cmd:
        print(_msg("progress_beat.wrap_needs_a_command_after"), file=sys.stderr)
        return 2
    note = a.note or "running " + " ".join(cmd)[:80]
    beat(a.lab, a.worker, a.pkg, note)
    p = subprocess.Popen(cmd)
    while True:
        try:
            return p.wait(timeout=a.every)
        except subprocess.TimeoutExpired:
            beat(a.lab, a.worker, a.pkg, note)


if __name__ == "__main__":
    sys.exit(main())
