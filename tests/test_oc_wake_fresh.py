#!/usr/bin/env python3
"""Test for pkg-518 / T-318: oc_wake_fresh accepts st=None (optional)."""
import os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import relay_lease as rl

fails = []

def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)

# 1. Test with st=None (should not crash, return True)
lab = os.path.join(os.path.dirname(__file__), "..", "project-template", "Claude")  # doesn't matter
now = time.time()
fresh, reason = rl.oc_wake_fresh(lab, now, st=None)
check("oc_wake_fresh with st=None returns True", fresh is True)
check("oc_wake_fresh with st=None gives reason", "no st" in reason.lower())

# 2. Test with st dict (should not crash)
fresh2, reason2 = rl.oc_wake_fresh(lab, now, st={"oc_wake": {}})
# No lease file means not fresh
check("oc_wake_fresh with st={} returns False", fresh2 is False)
check("oc_wake_fresh with st={} gives reason", "no oc-wake lease" in reason2.lower())

print("test_oc_wake_fresh: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)