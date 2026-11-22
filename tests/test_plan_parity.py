#!/usr/bin/env python3
"""Tests for tools/plan_parity.py and tools/plan_check_baseline.py on temp fixtures only."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(ROOT, "tools", "plan_parity.py")
BASE = os.path.join(ROOT, "tools", "plan_check_baseline.py")
BUILD = os.path.join(ROOT, "tools", "plan_json.py")
QUEUE = os.path.join(ROOT, "tools", "pm_queue.py")
HEAD = "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
ROAD = (HEAD
        + "| T-001 | [R1] a | In progress | run `python tests/a.py` | P1 | R1 | feature | o |\n"
        + "| T-002 | [R1] b | To do | run `python tests/b.py` | P1 | R1 | feature | o |\n"
        + "| T-003 | [Owner] c | Blocked | run `python tests/c.py` | P1 | R1 | feature | o |\n"
        + "| T-027 | [R1] owner step | To do | owner agrees to the live check | P1 | R1 | feature | o |\n"
        + "| T-004 | [R1] d | Done - yes | run `python tests/d.py` | P1 | R1 | feature | o |\n")

fails = []


def check(name, ok):
    if not ok:
        fails.append(name)


def run(tool, *args):
    return subprocess.run([sys.executable, tool] + list(args), capture_output=True, text=True)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return path


with tempfile.TemporaryDirectory() as d:
    road, plan, out = [os.path.join(d, n) for n in ("ROADMAP.md", "plan.json", "QUEUE.json")]
    with open(road, "w", newline="") as f:
        f.write(ROAD)
    check("fixture build", run(BUILD, "build", "--roadmap", road, "--out", plan).returncode == 0)
    check("fixture queue", run(QUEUE, "--plan", plan, "--out", out).returncode == 0)
    built = json.load(open(plan, encoding="utf-8"))
    good = json.load(open(out, encoding="utf-8"))
    check("fixture counts", built["count"] == 4 and good["count"] == 2
          and len(good["queue"]) == 2 and len(good["excluded"]) == 2)
    check("contracts on every item", all(
        set(("contract", "needs_owner", "size", "lane", "depends_on", "gate")) <= set(it)
        and set(("inputs", "allowed_paths", "allowed_tools", "acceptance", "proofs")) <= set(it["contract"])
        for it in built["items"]))
    check("owner task marked", next(it for it in built["items"] if it["id"] == "T-027")["needs_owner"] is True)

    r = run(TOOL, "--plan", plan, "--roadmap", road)
    check("parity ok", r.returncode == 0 and "PARITY OK" in r.stdout and "plan=4 console=4 queue=4" in r.stdout)
    r = run(TOOL, "--plan", plan, "--roadmap", road, "--queue", out)
    check("parity with queue file", r.returncode == 0 and "PARITY OK" in r.stdout)

    r = run(BASE, "--plan", plan)
    check("baseline ok", r.returncode == 0 and "4 open items, 0 problems" in r.stdout)
    r = run(BASE, "--plan", plan, "--task", "T-027")
    check("baseline one task", r.returncode == 0 and "4 open items, 0 problems" in r.stdout)

    broken = json.load(open(plan, encoding="utf-8"))
    broken["items"] = broken["items"][:-1]
    bp = dump(os.path.join(d, "broken-plan.json"), broken)
    r = run(TOOL, "--plan", bp, "--roadmap", road)
    check("missing plan item fails", r.returncode == 1 and "T-027" in r.stdout and "PARITY FAIL" in r.stdout)

    badq = json.loads(json.dumps(good))
    badq["excluded"] = []
    bq = dump(os.path.join(d, "broken-queue.json"), badq)
    r = run(TOOL, "--plan", plan, "--roadmap", road, "--queue", bq)
    check("queue drop fails", r.returncode == 1 and "T-003" in r.stdout)

    badcommand = json.load(open(plan, encoding="utf-8"))
    badcommand["items"][0]["command"] = ""
    bc = dump(os.path.join(d, "bad-command.json"), badcommand)
    r = run(TOOL, "--plan", bc, "--roadmap", road)
    check("invalid plan fails", r.returncode == 1 and "missing command" in r.stdout)

    badpaths = json.load(open(plan, encoding="utf-8"))
    badpaths["items"][0]["contract"]["allowed_paths"] = []
    r = run(BASE, "--plan", dump(os.path.join(d, "bad-paths.json"), badpaths))
    check("baseline rejects empty allowed_paths", r.returncode == 1 and "allowed_paths" in r.stdout)

    badowner = json.load(open(plan, encoding="utf-8"))
    next(it for it in badowner["items"] if it["id"] == "T-027")["needs_owner"] = False
    r = run(BASE, "--plan", dump(os.path.join(d, "bad-owner.json"), badowner))
    check("baseline rejects owner flag off", r.returncode == 1 and "needs_owner" in r.stdout)

    badsize = json.load(open(plan, encoding="utf-8"))
    badsize["items"][0]["size"] = "XL"
    r = run(BASE, "--plan", dump(os.path.join(d, "bad-size.json"), badsize))
    check("baseline rejects dishonest size", r.returncode == 1 and "size" in r.stdout)

if fails:
    print("FAIL test_plan_parity")
    print("\n".join(fails))
    sys.exit(1)
print("ok test_plan_parity")
