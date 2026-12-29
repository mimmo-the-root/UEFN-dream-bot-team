#!/usr/bin/env python3
"""T-1044, T-1045: the router's pins and background threads and the keeper's call history have a limit. No network."""
import os
import sys
import tempfile
import threading
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["DREAM_ROUTER_DIR"] = tempfile.mkdtemp(prefix="t1044-")
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dream_router as dr  # noqa: E402
import model_keeper as mk  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


for i in range(1000):
    dr._pin_model_for_package("pkg-%d" % i, "p", "m")
pins = dr.STATE.get("pinned", {})
check("router: the package pins are limited", len(pins) <= 200, len(pins))
check("router: the newest pin is kept", "pkg-999" in pins and "pkg-0" not in pins)

release, ran = threading.Event(), []


def slow():
    ran.append(1)
    release.wait(10)


before = threading.active_count()
for _ in range(20):
    dr._judge_in_background(slow)
time.sleep(0.5)
grown = threading.active_count() - before
check("router: 20 judges at once start at most 2 threads", grown <= 2, grown)
release.set()
time.sleep(0.5)
n = len(ran)
dr._judge_in_background(slow)
time.sleep(0.5)
check("router: a free slot takes the next judge", len(ran) == n + 1, (n, len(ran)))

now = time.time()
state = {"calls": [{"provider": "p", "model": "m", "ts": now - d * 86400, "day": mk._day(now - d * 86400)} for d in range(60, -1, -1)]}
mk._trim_calls(state, now)
days = sorted({c["day"] for c in state["calls"]})
check("keeper: only today and yesterday are kept", days == sorted({mk._day(now), mk._day(now - 86400)}), days)
src = open(os.path.join(ROOT, "tools", "model_keeper.py"), encoding="utf-8").read()
check("keeper: both probes trim the history", src.count("_trim_calls(state, now)") >= 3)

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
