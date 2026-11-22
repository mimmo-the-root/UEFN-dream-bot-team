#!/usr/bin/env python3
"""Tests for tools/gate_stats.py on simulated gate results and temp fixtures."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TOOL = os.path.join(ROOT, "tools", "gate_stats.py")
BUILD = os.path.join(ROOT, "tools", "plan_json.py")
QUEUE = os.path.join(ROOT, "tools", "pm_queue.py")
HEAD = "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
TASKS = ["T-%03d" % n for n in range(101, 111)]
ROAD = HEAD + "".join("| %s | [R1] t%s | To do | run `python tests/x.py` | P1 | R1 | feature | o |\n" % (t, t) for t in TASKS)
SIM = [
    {"task": t, "verdict": "PASS", "reworks": 0, "first_pass": True} for t in TASKS[:6]
] + [
    {"task": "T-107", "verdict": "PASS", "reworks": 1, "first_pass": False},
    {"task": "T-108", "verdict": "PASS", "reworks": 1, "first_pass": False},
    {"task": "T-109", "verdict": "FAIL", "reworks": 2, "first_pass": False},
    {"task": "T-110", "verdict": "BLOCKED", "reworks": 3, "first_pass": False},
]

ok = True


def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond


def run(*args, **env_extra):
    env = dict(os.environ, **env_extra)
    return subprocess.run([sys.executable] + list(args), capture_output=True, text=True, env=env)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return path


with tempfile.TemporaryDirectory() as d:
    road, plan, queue, results = [os.path.join(d, n) for n in ("ROADMAP.md", "plan.json", "QUEUE.json", "results.json")]
    with open(road, "w", encoding="utf-8") as f:
        f.write(ROAD)
    check("fixture plan", run(BUILD, "build", "--roadmap", road, "--out", plan).returncode == 0)
    check("fixture queue", run(QUEUE, "--plan", plan, "--out", queue).returncode == 0)
    dump(results, SIM)
    env = {"KIT_GLOBAL_SETTINGS": os.path.join(d, "no-global.json")}
    base = [TOOL, "--input", results, "--plan", plan, "--roadmap", road, "--simulated"]

    r = run(*base, **env)
    check("targeted test exits 0", r.returncode == 0)
    check("simulated rate", "first_pass_approval_rate=60.0% (6/10)" in r.stdout)
    check("rework numbers", "mean_reworks=0.70" in r.stdout and "max_reworks=3" in r.stdout)
    check("verdict counts", "verdicts PASS=8 FAIL=1 BLOCKED=1" in r.stdout)
    check("default check model", "gate_check_model=haiku (default)" in r.stdout)
    check("console comparison", "PARITY OK: console, plan.json and queue show the same 10 task ids" in r.stdout)

    state = dump(os.path.join(d, "state.json"), {"S-1": 0, "S-2": 2, "S-3": 3})
    r = run(TOOL, "--input", state, "--plan", plan, "--roadmap", road, **env)
    check("gate.py state map", "first_pass_approval_rate=33.3% (1/3)" in r.stdout
          and "mean_reworks=1.67" in r.stdout and "verdicts PASS=1 FAIL=1 BLOCKED=1" in r.stdout)

    settings = dump(os.path.join(d, "gate-settings.json"), {"gate_check_model": "sonnet"})
    r = run(*(base + ["--settings", settings]), **env)
    check("configured check model", "gate_check_model=sonnet (config:gate-settings.json)" in r.stdout)

    empty = dump(os.path.join(d, "empty.json"), [])
    r = run(TOOL, "--input", empty, "--plan", plan, "--roadmap", road, **env)
    check("empty input", "first_pass_approval_rate=n/a (0/0)" in r.stdout and r.returncode == 0)

    with open(plan, "r", encoding="utf-8") as f:
        broken_items = json.load(f)["items"][:-1]
    broken = dump(os.path.join(d, "broken-plan.json"), {"items": broken_items})
    r = run(TOOL, "--input", results, "--plan", broken, "--roadmap", road, "--simulated", **env)
    check("parity failure propagates", r.returncode == 1 and "PARITY FAIL" in r.stdout)

sys.exit(0 if ok else 1)
