#!/usr/bin/env python3
"""Run every tests/test_*.py, then the repo checks. Prints one line per step; details only on failure."""
import glob, os, subprocess, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
steps = [(os.path.basename(f), [sys.executable, f]) for f in sorted(glob.glob(os.path.join(root, "tests", "test_*.py")))]
steps += [("privacy_scan", [sys.executable, os.path.join(root, "tools", "privacy_scan.py")]),
          ("validate_skills", [sys.executable, os.path.join(root, "tools", "validate_skills.py")]),
          ("token_budget", [sys.executable, os.path.join(root, "tools", "token_budget.py")])]
bad = 0
_calls = os.path.join(tempfile.mkdtemp(), "router-calls.jsonl")  # tests never write a live router log (T-220)
timeout = int(os.environ.get("UEFN_TEST_TIMEOUT", "300"))
for name, cmd in steps:
    print("RUN  " + name, flush=True)
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout, env=dict(os.environ, UEFN_KIT_NO_CONSOLE="1", DREAM_ROUTER_CALLS=_calls), encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        print("TIMEOUT  %s after %d s" % (name, timeout), flush=True)
        bad += 1
        continue
    ok = r.returncode == 0
    print(("ok    " if ok else "FAIL  ") + name)
    if not ok:
        bad += 1
        print("\n".join((r.stdout + r.stderr).strip().splitlines()[-25:]))
        err = (r.stderr or "").strip().splitlines()
        if err:
            print("STDERR: " + " / ".join(err[:15]))
print("%d/%d steps passed" % (len(steps) - bad, len(steps)))
sys.exit(1 if bad else 0)
