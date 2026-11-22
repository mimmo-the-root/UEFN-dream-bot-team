#!/usr/bin/env python3
"""Tests for tools/plan_parity.py on temp fixtures only."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(ROOT, "tools", "plan_parity.py")
BUILD = os.path.join(ROOT, "tools", "plan_json.py")
QUEUE = os.path.join(ROOT, "tools", "pm_queue.py")
HEAD = "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
ROAD = (HEAD
        + "| T-001 | [R1] a | In progress | run `python tests/a.py` | P1 | R1 | feature | o |\n"
        + "| T-002 | [R1] b | To do | run `python tests/b.py` | P1 | R1 | feature | o |\n"
        + "| T-003 | [Owner] c | Blocked | run `python tests/c.py` | P1 | R1 | feature | o |\n"
        + "| T-004 | [R1] d | Done - yes | run `python tests/d.py` | P1 | R1 | feature | o |\n")

fails = []


def check(name, ok):
    if not ok:
        fails.append(name)


def run(tool, *args):
    return subprocess.run([sys.executable, tool] + list(args), capture_output=True, text=True)


with tempfile.TemporaryDirectory() as d:
    road, plan, out = [os.path.join(d, n) for n in ("ROADMAP.md", "plan.json", "QUEUE.json")]
    with open(road, "w", newline="") as f:
        f.write(ROAD)
    check("fixture build", run(BUILD, "build", "--roadmap", road, "--out", plan).returncode == 0)
    check("fixture queue", run(QUEUE, "--plan", plan, "--out", out).returncode == 0)
    built = json.load(open(plan, encoding="utf-8"))
    good = json.load(open(out, encoding="utf-8"))
    check("fixture counts", built["count"] == 3 and good["count"] == 2
          and len(good["queue"]) == 2 and len(good["excluded"]) == 1)

    r = run(TOOL, "--plan", plan, "--roadmap", road)
    check("parity ok", r.returncode == 0 and "PARITY OK" in r.stdout and "plan=3 console=3 queue=3" in r.stdout)
    r = run(TOOL, "--plan", plan, "--roadmap", road, "--queue", out)
    check("parity with queue file", r.returncode == 0 and "PARITY OK" in r.stdout)

    broken = json.load(open(plan, encoding="utf-8"))
    broken["items"] = broken["items"][:-1]
    bp = os.path.join(d, "broken-plan.json")
    with open(bp, "w", encoding="utf-8") as f:
        json.dump(broken, f)
    r = run(TOOL, "--plan", bp, "--roadmap", road)
    check("missing plan item fails", r.returncode == 1 and "T-003" in r.stdout and "PARITY FAIL" in r.stdout)

    badq = json.loads(json.dumps(good))
    badq["excluded"] = []
    bq = os.path.join(d, "broken-queue.json")
    with open(bq, "w", encoding="utf-8") as f:
        json.dump(badq, f)
    r = run(TOOL, "--plan", plan, "--roadmap", road, "--queue", bq)
    check("queue drop fails", r.returncode == 1 and "T-003" in r.stdout)

    badcommand = json.load(open(plan, encoding="utf-8"))
    badcommand["items"][0]["command"] = ""
    bc = os.path.join(d, "bad-command.json")
    with open(bc, "w", encoding="utf-8") as f:
        json.dump(badcommand, f)
    r = run(TOOL, "--plan", bc, "--roadmap", road)
    check("invalid plan fails", r.returncode == 1 and "missing command" in r.stdout)

if fails:
    print("FAIL test_plan_parity")
    print("\n".join(fails))
    sys.exit(1)
print("ok test_plan_parity")
