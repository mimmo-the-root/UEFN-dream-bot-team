#!/usr/bin/env python3
"""T-195: independent verifier in tools/auditor.py (rejection-first, two answer forms). Temp files only."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AU = os.path.join(ROOT, "tools", "auditor.py")
fails = []


def check(name, cond):
    if not cond:
        fails.append(name)
        print("FAIL " + name)


def run(*args):
    return subprocess.run([sys.executable, AU] + list(args), capture_output=True, text=True)


GOOD = {"criteria": ["output has two forms", "tests pass"],
        "evidence": {"output has two forms": "auditor.py prints 'ACCEPT: ...' (line 12)",
                     "tests pass": "run_all: 274/274"},
        "edge_case": {"case": "empty criteria list", "result": "REJECT: no criteria"},
        "diff": "+def test_new():\n+    assert True\n"}
SKIPPED = dict(GOOD, diff="-    assert x == 1\n+    @unittest.skip('later')\n+def test_a():\n")
DELETED = dict(GOOD, diff="diff --git a/tests/test_a.py b/tests/test_a.py\ndeleted file mode 100644\n")
WEAK = dict(GOOD, diff="-    assert x == 1\n+    assert True\n")

with tempfile.TemporaryDirectory() as d:
    def go(name, data):
        p = os.path.join(d, name + ".json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return run("--verify", p)

    r = go("good", GOOD)
    out = r.stdout.strip().splitlines()
    check("accept exit 0", r.returncode == 0)
    check("accept first line", out and out[0].startswith("ACCEPT:"))
    check("accept one line per criterion", len([l for l in out if l.startswith("ACCEPT:")]) == 2 and len(out) == 2)
    for name, data, word in (("skip", SKIPPED, "skip"), ("del", DELETED, "deleted"), ("weak", WEAK, "weak")):
        r = go(name, data)
        check(name + " rejected", r.returncode == 1 and r.stdout.startswith("REJECT:"))
        check(name + " reason", word in r.stdout.lower() and "evidence" in r.stdout.lower())
        check(name + " single line", len(r.stdout.strip().splitlines()) == 1)
    r = go("noev", dict(GOOD, evidence={"tests pass": "ok"}))
    check("missing evidence rejected", r.returncode == 1 and "output has two forms" in r.stdout)
    r = go("noedge", {k: v for k, v in GOOD.items() if k != "edge_case"})
    check("missing edge case rejected", r.returncode == 1 and "edge" in r.stdout.lower())
    r = go("nocrit", dict(GOOD, criteria=[]))
    check("no criteria rejected", r.returncode == 1)

if fails:
    print("%d failed" % len(fails))
    sys.exit(1)
print("ok")
