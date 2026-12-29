#!/usr/bin/env python3
"""T-1048: memory of the kit processes, one sample a minute. Read only; writes one CSV under _private/.
Usage: python tools/memory_measure.py [--minutes 30] [--every 60] [--out FILE]"""
import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KIT = ("dream_router.py", "agent-console-server", "model_keeper.py", "pipeline_guardian.py", "watchdog.py")


def processes():
    """[(pid, script, private MB)] of the running kit processes (Windows)."""
    cmd = ("Get-CimInstance Win32_Process -Filter \"Name like 'python%' or Name like 'powershell%'\" | "
           "Select-Object ProcessId,CommandLine,PrivatePageCount | ConvertTo-Json -Compress")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60).stdout
    return kit_rows(json.loads(out or "[]"))


def kit_rows(data):
    data = data if isinstance(data, list) else [data]
    rows = []
    for d in data:
        line = d.get("CommandLine") or ""
        script = next((k for k in KIT if k in line), None)
        if script and " -Command " not in line:
            rows.append((d["ProcessId"], script, round((d.get("PrivatePageCount") or 0) / 1048576.0, 2)))
    return sorted(rows)


def summary(samples):
    """{(pid, script): (count, first, last, max)} over [(minute, pid, script, mb)]."""
    out = {}
    for _minute, pid, script, mb in samples:
        n, first, _last, top = out.get((pid, script), (0, mb, mb, mb))
        out[(pid, script)] = (n + 1, first, mb, max(top, mb))
    return out


def main(argv=None, read=processes, sleep=time.sleep):
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, default=30)
    ap.add_argument("--every", type=float, default=60)
    ap.add_argument("--out", default=os.path.join(ROOT, "_private", "memory-measure.csv"))
    a = ap.parse_args(argv)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    samples = []
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("minute,pid,script,private_mb\n")
        for minute in range(a.minutes):
            for pid, script, mb in read():
                samples.append((minute, pid, script, mb))
                f.write("%d,%d,%s,%.2f\n" % (minute, pid, script, mb))
            f.flush()
            if minute < a.minutes - 1:
                sleep(a.every)
    for (pid, script), (n, first, last, top) in sorted(summary(samples).items()):
        print("%s pid %d: %d samples, first %.2f MB, last %.2f MB, max %.2f MB" % (script, pid, n, first, last, top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
