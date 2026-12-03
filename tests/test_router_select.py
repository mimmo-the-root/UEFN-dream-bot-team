#!/usr/bin/env python3
"""T-218 / pkg-408: router_select picks one model per package from tier, health table and ready queue.
Fake health data only: no model, network or live lab file is touched."""
import copy
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import router_select as rs  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def utc(y, mo, d, h=0, mi=0, s=0):
    return datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc).timestamp()


NOW = utc(2026, 11, 26, 14, 30, 10)
FREE = [("groq", "g-fast"), ("kilo", "k-coder"), ("gemini", "m-flash")]


def health():
    """Three healthy free providers plus the paid plan, all written by the real health table."""
    s = {}
    for p, m in FREE:
        mh.record_result(s, p, m, {"ok": True}, NOW)
    mh.record_result(s, "plan", "claude-plan", {"ok": True}, NOW)
    return s


def queue(n, header="tier: T2"):
    d = tempfile.mkdtemp(prefix="t218-ready-")
    paths = []
    for i in range(n):
        p = os.path.join(d, "%03d-t218-pkg.md" % (400 + i))
        with open(p, "w", newline="\n") as f:
            f.write("id: x\n%s\ndo: fake package %d\n" % (header, i))
        paths.append(p)
    return paths


def tiers_file():
    d = tempfile.mkdtemp(prefix="t218-tiers-")
    p = os.path.join(d, "tiers.json")
    with open(p, "w", newline="\n") as f:
        json.dump({"tiers": {"skills": {"docs-librarian": "T1"},
                             "agents": {"coder": "T2", "intent-reviewer": "T3"}}}, f)
    return p


# 1. tier comes from the package header, then from the agent/skill tables, else T2 (unknown never paid)
t = tiers_file()
check("explicit tier wins", rs.tier_of(queue(1, "tier: T3")[0], tiers_path=t) == "T3")
check("agent name maps through tiers.json", rs.tier_of(queue(1, "agent: intent-reviewer")[0], tiers_path=t) == "T3")
check("skill name maps through tiers.json", rs.tier_of(queue(1, "skill: docs-librarian")[0], tiers_path=t) == "T1")
check("known coder agent is T2", rs.tier_of(queue(1, "agent: coder")[0], tiers_path=t) == "T2")
check("unknown package falls back to T2", rs.tier_of(queue(1, "agent: whoever")[0], tiers_path=t) == "T2")
check("a declared tier is reported (legacy packages keep the old route)", rs.package_tier(queue(1, "tier: T3")[0], tiers_path=t)[1] is True)
check("a package with no tier/agent is not declared", rs.package_tier(queue(1, "worker: cod")[0], tiers_path=t)[1] is False)

# 2. only working models that are not due for a retest enter the rotation; paid only for T3
s = health()
rows = rs.healthy(s, NOW)
check("three free providers + paid plan are healthy", len(rows) == 4, str(rows))
s["groq/g-fast"]["state"] = "failing"
s["groq/g-fast"]["error_class"] = "quota_429"
s["groq/g-fast"]["next_test"] = NOW + 600
check("a 429 model is out until its reset", "groq" not in [r["provider"] for r in rs.healthy(s, NOW)])
s["groq/g-fast"].update(state="working", error_class="", next_test=NOW + 7200)
check("the same model returns once retested and working", "groq" in [r["provider"] for r in rs.healthy(s, NOW + 601)])
s = health()
s["kilo/k-coder"]["next_test"] = NOW - 1
check("working but due for retest is out", "kilo" not in [r["provider"] for r in rs.healthy(s, NOW)])
s["gemini/m-flash"]["permanent"] = True
check("permanent failure is out", "gemini" not in [r["provider"] for r in rs.healthy(s, NOW)])
s = health()
check("paid filter keeps only the plan", [r["provider"] for r in rs.healthy(s, NOW, plan="paid")] == ["plan"])
check("free filter never returns the plan", "plan" not in [r["provider"] for r in rs.healthy(s, NOW, plan="free")])

# 3. five ready packages, three healthy providers: round robin, no two consecutive runs on one provider
s = health()
ready = queue(5)
assign_path = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "router-assignments.json")
choices = rs.select(s, ready, assignments_path=assign_path, now=NOW, tiers_path=t)
providers = [c["provider"] for c in choices]
check("five ready packages get a model each", all(c["status"] == "selected" for c in choices) and len(choices) == 5, str(choices))
check("five runs use three different providers", len(set(providers)) == 3, str(providers))
check("round robin starts A B C", providers[:3] == ["gemini", "groq", "kilo"], str(providers))
check("T2 never uses the paid plan", "plan" not in providers, str(providers))
check("assignments are persisted", len(rs.load_assignments(assign_path)["packages"]) == 5)
check("selection never writes the health table", s == health())

# 4. a restart keeps the model of a package already assigned
first = rs.load_assignments(assign_path)
same = rs.select(s, ready, assignments_path=assign_path, now=NOW + 10, tiers_path=t)
check("restart keeps the same model", all(c["status"] == "kept" for c in same) and
      [(c["provider"], c["model"]) for c in same] == [(c["provider"], c["model"]) for c in choices], str(same))
check("restart does not move the rotation cursor", rs.load_assignments(assign_path)["cursor"] == first["cursor"])
check("a kept model stays even when another provider becomes free", all(c["provider"] == "gemini" for c in same[:1]))

# 5. a 429 model is skipped until its reset even when the round robin points at it
s = health()
s["groq/g-fast"]["state"] = "failing"
s["groq/g-fast"]["error_class"] = "quota_429"
s["groq/g-fast"]["next_test"] = NOW + 3600
p = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "a.json")
c = rs.select(s, queue(2), assignments_path=p, now=NOW, tiers_path=t)
check("429 model skipped", "groq" not in [x["provider"] for x in c], str(c))
check("429 is not marked failed by the router", s["groq/g-fast"]["state"] == "failing" and s["groq/g-fast"]["error_class"] == "quota_429")
s["groq/g-fast"].update(state="working", error_class="", next_test=NOW + 7200)
p2 = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "b.json")
c2 = rs.select(s, queue(2), assignments_path=p2, now=NOW, tiers_path=t)
check("retested 429 model is back in rotation", "groq" in [x["provider"] for x in c2], str(c2))

# 6. the paid plan is only for T3, and at the limit T3 is parked, not failed
s = health()
p = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "paid.json")
t3 = rs.select(s, queue(1, "tier: T3"), assignments_path=p, now=NOW, tiers_path=t, budget_mode="plan")
check("T3 uses the paid plan when the budget allows", t3[0]["provider"] == "plan" and t3[0]["plan"] == "paid", str(t3))
p2 = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "limit.json")
before = copy.deepcopy(s)
parked = rs.select(s, queue(1, "tier: T3"), assignments_path=p2, now=NOW, tiers_path=t, budget_mode="free")
check("T3 is parked at the paid limit", parked[0]["status"] == "parked" and "limit" in parked[0]["reason"], str(parked))
check("parked package has no assignment", rs.load_assignments(p2)["packages"] == {})
check("parked package does not fail a model", s == before)
only_plan = {"plan/claude-plan": mh.record_result({}, "plan", "claude-plan", {"ok": True}, NOW)}
parked2 = rs.select(only_plan, queue(1, "tier: T3"), assignments_path=p2, now=NOW, tiers_path=t, budget_mode="free")
check("T3 with no free model at the limit is parked", parked2[0]["status"] == "parked", str(parked2))
free_no_plan = rs.select({"groq/g-fast": mh.record_result({}, "groq", "g-fast", {"ok": True}, NOW)},
                         queue(1, "tier: T3"), assignments_path=p2, now=NOW, tiers_path=t, budget_mode="plan")
check("T3 can use a free model when no paid one is healthy", free_no_plan[0]["provider"] == "groq", str(free_no_plan))

# 7. if rotation has nothing healthy, free work is unrouted (never paid, never failed)
s = {}
p = os.path.join(tempfile.mkdtemp(prefix="t218-assign-"), "none.json")
none = rs.select(s, queue(1), assignments_path=p, now=NOW, tiers_path=t)
check("no healthy model: unrouted, not paid", none[0]["status"] == "unrouted" and none[0]["provider"] == "", str(none))
check("no healthy model: no assignment stored", rs.load_assignments(p)["packages"] == {})


# T-620: a working model that failed the tool-call check is never routed; unknown (None) still is
tc = {"a/x": {"state": "working", "provider": "ap", "model": "x", "next_test": NOW + 1000, "tool_call_ok": False},
      "b/y": {"state": "working", "provider": "bp", "model": "y", "next_test": NOW + 1000, "tool_call_ok": True},
      "c/z": {"state": "working", "provider": "cp", "model": "z", "next_test": NOW + 1000}}
check("tool_call_ok false is not routable, true and unknown are",
      sorted(r["provider"] for r in rs.healthy(tc, NOW)) == ["bp", "cp"], str(rs.healthy(tc, NOW)))

print("test_router_select: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
