#!/usr/bin/env python3
"""pkg-472 / T-274: one model decision point, with fake state and no lab writes outside temp folders."""
import glob
import json
import os
import re
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t274-no-global-kit-settings.json")
import model_health as mh  # noqa: E402
import model_route as mr  # noqa: E402

NOW = time.time()
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)


def mklab(tier="T2", pct=10):
    lab = os.path.join(tempfile.mkdtemp(prefix="t274-lab-"), "Claude")
    for d in ("logs", "relay/inbox", "relay/running", "relay/outbox", "plan"):
        os.makedirs(os.path.join(lab, d), exist_ok=True)
    pkg = os.path.join(lab, "relay", "inbox", "501-t274-a.md")
    with open(pkg, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: x\ntier: %s\ndo: fake job\nrisk: low\n" % tier)
    store = {}
    mh.record_result(store, "groq", "g-fast", {"ok": True}, NOW)
    mh.record_result(store, "plan", "claude-plan", {"ok": True}, NOW)
    put(os.path.join(lab, "logs", "fake-health.json"), store)
    put(os.path.join(lab, "logs", "fake-tiers.json"), {"tiers": {"agents": {"intent-reviewer": "T3"}}})
    put(os.path.join(lab, "relay", "outbox", "budget.json"), {"weekly_used_pct": pct})
    return lab, pkg, store


def route(lab, pkg, store, mode=None, **kwargs):
    hp = os.path.join(lab, "logs", "fake-health.json")
    tp = os.path.join(lab, "logs", "fake-tiers.json")
    if mode is not None:
        put(os.path.join(lab, "logs", "routing.json"), {"mode": mode})
    return mr.current_route(lab, "cod", pkg, health_path=hp, tiers_path=tp, now=NOW, **kwargs)


lab, pkg, store = mklab()
r = route(lab, pkg, store, mode="free")
check("mode free never returns a paid id", r["mode"] == "free" and r["provider"] not in mr.PAID_IDS and r["model"] not in mr.PAID_IDS, r)
check("mode free uses a free model", r["provider"] == "groq" and r["model"] == "g-fast", r)
check("route is written once with time", os.path.isfile(os.path.join(lab, "logs", "current-route.json")) and bool(r["at"]), r)

lab, pkg, store = mklab(tier="T3", pct=10)
put(os.path.join(lab, "relay", "outbox", "LIMIT.json"), {"state": "hit", "kind": "limit", "resets_at": NOW + 3600})
r = route(lab, pkg, store, mode="plan")
check("governor free at the limit parks the paid tier", r["mode"] == "free" and r["status"] == "parked" and not r["cli"], r)
put(os.path.join(lab, "relay", "outbox", "LIMIT.json"), {"state": "hit", "kind": "limit", "resets_at": NOW - 5})
r = route(lab, pkg, store, mode="plan")
check("governor flips back after reset", r["mode"] == "paid" and r["provider"] == "plan" and r["model"] == "claude-plan", r)

lab, pkg, store = mklab(tier="T3")
r = route(lab, pkg, store, mode="paid")
check("mode paid with budget left uses the plan", r["mode"] == "paid" and r["provider"] == "plan" and r["model"] == "claude-plan", r)

lab, pkg, store = mklab()
mh.record_result(store, "groq", "g-fast", {"ok": False, "error": "timeout"}, NOW)
mh.record_result(store, "gemini", "m-flash", {"ok": True}, NOW)
put(os.path.join(lab, "logs", "fake-health.json"), store)
r = route(lab, pkg, store, mode="free")
check("a failing health model is not returned", r["provider"] == "gemini" and r["model"] == "m-flash", r)

lab, pkg, store = mklab()
good = route(lab, pkg, store, mode="free")
def boom(state=None, project=None, now=None):
    raise RuntimeError("governor unavailable")
r = route(lab, pkg, store, mode="free", governor_func=boom)
check("a failed decision keeps the previous route as stale", r["stale"] is True and r["model"] == good["model"] and r["mode"] == good["mode"], r)
check("stale route never invents a paid id", r["provider"] not in mr.PAID_IDS, r)

skip = {"model_route.py", "budget_governor.py", "check_findings.py"}
mode_files = r"routing\.json|router-mode\.json|router-state\.json|router-mode\.txt"
bad_reads, bad_calls = [], []
for path in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
    base = os.path.basename(path)
    text = open(path, encoding="utf-8").read()
    if "budget_governor.decision(" in text and base != "model_route.py":
        bad_calls.append(base)
    if base not in skip and re.search(r"(?:open|load|path\.join)\([^\n]*?(?:" + mode_files + r")", text):
        bad_reads.append(base)
check("no other tool reads the mode files", not bad_reads, ", ".join(bad_reads))
check("no other tool calls the governor decision", not bad_calls, ", ".join(bad_calls))

print("test_model_route: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
