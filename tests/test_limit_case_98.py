#!/usr/bin/env python3
"""T-239 / pkg-432: the 98% window case. Hourly window at 98%, reset at 01:00: 90% -> 98% -> blocked -> free fallback ->
reset at the window edge -> back to the previous mode, for Cod (T3, paid plan) and OpenCode (T1, free) selection.
Temp folders and a fake clock only; nothing is written outside the temp folders (checked)."""
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
TMP = tempfile.mkdtemp(prefix="t239-")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(TMP, "no-global-kit-settings.json")
LIVE_CALLS = os.path.join(ROOT, "logs", "router-calls.jsonl")
os.environ["DREAM_ROUTER_CALLS"] = os.path.join(TMP, "router-calls.jsonl")
import budget_governor as bg  # noqa: E402
import model_health as mh  # noqa: E402
import router_select as rs  # noqa: E402


def utc(h, mi, s=0):
    return datetime(2026, 11, 26, h, mi, s, tzinfo=timezone.utc).timestamp()


def snap(path):
    return (os.path.getmtime(path), os.path.getsize(path)) if os.path.exists(path) else None


live_before = snap(LIVE_CALLS)
proj = os.path.join(TMP, "proj")
os.makedirs(os.path.join(proj, "Claude", "config"))
with open(os.path.join(proj, "Claude", "config", "kit-settings.json"), "w") as f:
    json.dump({"budget": {"warn_pct": 70, "throttle_pct": 85, "block_pct": 95}}, f)
routing = os.path.join(TMP, "routing.json")
log = os.path.join(TMP, "budget-governor.log")
RESET = utc(1, 0)


def pkg(tier):
    p = os.path.join(TMP, "%s.md" % tier)
    open(p, "w").write("id: x\ntier: %s\ndo: job\n" % tier)
    return p


store = {}
for p, m in (("groq", "g-fast"), ("opencode", "oc-free")):
    mh.record_result(store, p, m, {"ok": True}, utc(0, 40))
mh.record_result(store, "plan", "claude-plan", {"ok": True}, utc(0, 40))
tiers = rs.load_tiers(os.path.join(TMP, "none.json"))


def pick(tier, mode, now):
    return rs.select(store, [pkg(tier)], assignments={"packages": {}, "cursor": 0}, now=now, tiers=tiers, budget_mode=mode)[0]


def step(now, pct, limit=None):
    state = {"budget": {"weekly_used_pct": pct}, "limit": limit or {}}
    verdict = bg.decision(state, proj, now=now)
    flip = bg.flip(proj, routing, log, state, now=now)
    mode = json.load(open(routing))["mode"]
    return verdict, flip, mode


json.dump({"mode": "plan", "KEEP": 1}, open(routing, "w"))
hit = {"state": "hit", "resets_at": RESET}

# 00:30 pct 50: normal, plan, nothing logged
v, f, mode = step(utc(0, 30), 50)
assert (v["mode"], v["action"], f[2], mode) == ("plan", "none", False, "plan"), (v, f)
assert not os.path.exists(log)
# 00:50 pct 90: throttle is a warning (T-857), the mode stays plan and the action is logged
v, f, mode = step(utc(0, 50), 90)
assert (v["mode"], v["action"], v["reason"], f, mode) == ("plan", "throttle", "throttle_pct", ("plan", "plan", False), "plan"), (v, f)
# 00:52 pct 98: blocked (block_pct) -> free, logged with the reason
v, f, mode = step(utc(0, 52), 98)
assert (v["mode"], v["action"], v["reason"], mode) == ("free", "block", "block_pct", "free"), v
# 00:54 limit hit, reset ahead: blocked by the limit
v, f, mode = step(utc(0, 54), 98, hit)
assert (v["mode"], v["action"], v["reason"], mode) == ("free", "block", "limit", "free"), v
# selection while blocked: Cod (T3) parked, never failed; OpenCode (T1) runs on a free model, never the paid plan
cod = pick("T3", v["mode"], utc(0, 54))
oc = pick("T1", v["mode"], utc(0, 54))
assert cod["status"] == "parked" and "paid limit" in cod["reason"], cod
assert oc["status"] == "selected" and oc["plan"] == "free" and oc["provider"] != "plan", oc
# 00:59:59 one second before the window edge: still blocked
v, f, mode = step(utc(0, 59, 59), 98, hit)
assert (v["mode"], v["reason"], mode) == ("free", "limit", "free"), v
# 01:00:00 window edge: back to the previous mode (plan), even with the stale 98% still in budget.json
v, f, mode = step(utc(1, 0), 98, hit)
assert (v["mode"], v["action"], v["reason"], f, mode) == ("plan", "none", "reset", ("free", "plan", True), "plan"), (v, f)
cod = pick("T3", v["mode"], utc(1, 0))
oc = pick("T1", v["mode"], utc(1, 0))
assert cod["status"] == "selected" and cod["plan"] == "paid", cod
assert oc["status"] == "selected" and oc["plan"] == "free", oc
assert json.load(open(routing))["KEEP"] == 1 and not os.path.exists(routing + ".tmp")

# every transition is logged once, with its reason and the fake-clock time
lines = open(log).read().strip().split("\n")
want = [("00:50:00", "mode plan action none -> throttle", "reason=throttle_pct"),
        ("00:52:00", "mode plan -> free", "reason=block_pct"),
        ("00:54:00", "action block -> block", "reason=limit"),
        ("01:00:00", "mode free -> plan", "reason=reset")]
assert len(lines) == len(want), lines
for line, (clock, what, why) in zip(lines, want):
    assert clock in line and what in line and why in line, (line, clock, what, why)

# a mode the owner chose is never taken over: "free" chosen by hand stays free after the reset, "auto" stays auto
for owner_mode in ("free", "auto", "safe"):
    json.dump({"mode": owner_mode}, open(routing, "w"))
    step(utc(0, 54), 98, hit)
    v, f, mode = step(utc(1, 0), 98, hit)
    assert mode == owner_mode and v["mode"] == "plan", (owner_mode, mode)

# nothing written outside the temp folders: the live router log is untouched, only temp files exist
assert snap(LIVE_CALLS) == live_before, "live logs/router-calls.jsonl changed"
for p in (routing, log):
    assert os.path.abspath(p).startswith(os.path.abspath(TMP))
print("ok    98% window case: 90 -> 98 -> blocked -> free -> reset -> previous mode, Cod and OpenCode")
