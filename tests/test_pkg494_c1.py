#!/usr/bin/env python3
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)

import relay_plan

fails = []
with tempfile.TemporaryDirectory() as lab:
    relay = os.path.join(lab, "Claude", "relay")
    os.makedirs(os.path.join(relay, "inbox"), exist_ok=True)
    with open(os.path.join(relay, "inbox", "604-cod.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-604\ntitle: T\nrisk: low\nneeds_owner: no\nneeds_mcp: no\ndo: x\nreport: x\napproved: yes\nparallel: no\nafter: \nworker: cod\n")
    dec = relay_plan.start_decision(relay, worker="cod", now=1000.0)
    if dec.get("run_now") != "604-cod.md":
        fails.append("start_decision did not return the only claimable package")
    if dec.get("blocked_reason") is not None:
        fails.append("start_decision reported a blocker for a claimable package")

with tempfile.TemporaryDirectory() as lab:
    relay = os.path.join(lab, "Claude", "relay")
    os.makedirs(os.path.join(relay, "inbox"), exist_ok=True)
    with open(os.path.join(relay, "inbox", "605-parallel.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-605\ntitle: T\nrisk: low\nneeds_owner: no\nneeds_mcp: no\ndo: x\nreport: x\napproved: yes\nparallel: yes\nworker: opencode\n")
    dec = relay_plan.start_decision(relay, worker="opencode", now=1000.0)
    if dec.get("run_now") != "605-parallel.md":
        fails.append("start_decision ignored a claimable parallel package")
    if dec.get("blocked_reason") is not None:
        fails.append("start_decision reported a blocker for a claimable parallel package")

watchdog = open(os.path.join(ROOT, "tools", "watchdog.py"), encoding="utf-8").read()
if watchdog.count("start_decision(") < 2:
    fails.append("watchdog does not execute the single decider for both workers")

if fails:
    print("FAIL test_pkg494_c1")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg-494 C1: watchdog executes the single may-run-now decider")
