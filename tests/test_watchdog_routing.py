#!/usr/bin/env python3
"""pkg-408 / T-218: the watchdog uses router_select in its start path. Fake health data, fake commands, temp labs only."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WD = os.path.join(ROOT, "tools", "watchdog.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402

ENV = dict(os.environ, KIT_GLOBAL_SETTINGS=os.path.join(tempfile.gettempdir(), "t218-no-global-kit-settings.json"))
PY = sys.executable.replace("\\", "/")
NOW = time.time()
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(prefix="t218-lab-"), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    return lab


def fixture(lab, with_free=True):
    """Health table and tier table written into the temp lab; never into the kit repo."""
    s = {}
    if with_free:
        mh.record_result(s, "groq", "g-fast", {"ok": True}, NOW)
    mh.record_result(s, "plan", "claude-plan", {"ok": True}, NOW)
    hp = os.path.join(lab, "logs", "fake-health.json")
    with open(hp, "w", newline="\n") as f:
        json.dump(s, f)
    tp = os.path.join(lab, "logs", "fake-tiers.json")
    with open(tp, "w", newline="\n") as f:
        json.dump({"tiers": {"agents": {"coder": "T2", "intent-reviewer": "T3"}}}, f)
    return hp, tp, s


def pkg(lab, name, header):
    with open(os.path.join(lab, "relay", "inbox", name), "w", newline="\n") as f:
        f.write("id: x\n%s\ndo: fake job\nrisk: low\n" % header)


def fake(marker):
    return '%s -c "import sys;open(sys.argv[1],\'w\').write(\' \'.join(sys.argv[2:]))" "%s" {model}' % (PY, marker.replace("\\", "/"))


def cycle(lab, paid, free, hp, tp, ap):
    a = [sys.executable, WD, "--lab", lab, "--run-cmd", paid, "--free-cmd", free, "--oc-cmd", "",
         "--health-file", hp, "--tiers-file", tp, "--assign-file", ap]
    r = subprocess.run(a, capture_output=True, text=True, timeout=30, env=ENV)
    assert r.returncode == 0, r.stderr
    return r.stdout


def waitfor(p, n=60):
    for _ in range(n):
        if os.path.exists(p):
            return time.sleep(0.2) or open(p).read()
        time.sleep(0.1)
    return ""


def log(lab):
    return open(os.path.join(lab, "logs", "watchdog.log")).read()


# 1. a declared T2 package uses the free route even while the budget says plan, with the chosen model in the command
lab = mklab()
hp, tp, s = fixture(lab)
ap = os.path.join(lab, "logs", "fake-assign.json")
pkg(lab, "410-t218-a.md", "tier: T2")
mp, mf = os.path.join(lab, "paid.txt"), os.path.join(lab, "free.txt")
put = lambda p, d: json.dump(d, open(p, "w"))
put(os.path.join(lab, "relay", "outbox", "budget.json"), {"weekly_used_pct": 10})
out = cycle(lab, fake(mp), fake(mf), hp, tp, ap)
got = waitfor(mf)
check("declared T2 starts on the free route", "--model groq/g-fast" in got, "%s %s" % (got, log(lab)))
check("paid route untouched for T2", not os.path.exists(mp))
check("watchdog logs the chosen provider", "provider=free:" in log(lab) and "groq/g-fast" in log(lab), log(lab))
check("assignment written in the lab", "410-t218-a" in open(ap).read(), open(ap).read() if os.path.exists(ap) else "missing")

# 2. a watchdog restart keeps the model of the same package
st = os.path.join(lab, "logs", "watchdog-state.json")
d = json.load(open(st)); d["last_start"] = 0; json.dump(d, open(st, "w"))
os.replace(os.path.join(lab, "relay", "running", "410-t218-a.md"), os.path.join(lab, "relay", "inbox", "410-t218-a.md"))
os.remove(mf)
mh.record_result(s, "gemini", "m-flash", {"ok": True}, NOW)   # a new provider appeared while the run was away
json.dump(s, open(hp, "w"))
cycle(lab, fake(mp), fake(mf), hp, tp, ap)
got = waitfor(mf)
check("restart keeps the same model", "--model groq/g-fast" in got and "--model gemini" not in got, got)

# 3. a T3 package at the paid limit is parked, not failed, and stays in the inbox
lab = mklab()
hp, tp, s = fixture(lab)
ap = os.path.join(lab, "logs", "fake-assign.json")
pkg(lab, "411-t218-b.md", "agent: intent-reviewer")
mp, mf = os.path.join(lab, "paid.txt"), os.path.join(lab, "free.txt")
put(os.path.join(lab, "relay", "outbox", "LIMIT.json"),
    {"state": "hit", "kind": "limit", "hit_at": NOW, "resets_at": NOW + 3600})
before = open(hp, "rb").read()
out = cycle(lab, fake(mp), fake(mf), hp, tp, ap)
time.sleep(0.4)
check("T3 at the limit is parked", "parked 411-t218-b" in log(lab), out + log(lab))
check("parked package stays in the inbox", os.path.isfile(os.path.join(lab, "relay", "inbox", "411-t218-b.md")))
check("parked package starts no run", not os.path.exists(mp) and not os.path.exists(mf))
check("parking does not fail a model", open(hp, "rb").read() == before)

# 4. T3 with budget available uses the paid plan, never a free model
lab = mklab()
open(os.path.join(lab, "logs", "routing.json"), "w").write('{"mode": "paid"}')
hp, tp, s = fixture(lab)
ap = os.path.join(lab, "logs", "fake-assign.json")
pkg(lab, "412-t218-c.md", "tier: T3")
mp, mf = os.path.join(lab, "paid.txt"), os.path.join(lab, "free.txt")
put(os.path.join(lab, "relay", "outbox", "budget.json"), {"weekly_used_pct": 10})
cycle(lab, fake(mp), fake(mf), hp, tp, ap)
waitfor(mp)
check("T3 uses the paid route when allowed", os.path.exists(mp) and not os.path.exists(mf), log(lab))
check("paid route records the plan choice", "provider=paid:plan/claude-plan" in log(lab), log(lab))

print("test_watchdog_routing: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
