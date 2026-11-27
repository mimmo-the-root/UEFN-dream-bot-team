#!/usr/bin/env python3
"""pkg-492 / T-293: exactly three cost modes (paid, mixed, free), migration and truth table.

Every file this test writes is a temporary folder. No lab, router home or kit setting is touched.
"""
import glob
import json
import os
import re
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t293-no-global-kit-settings.json")

import budget_decide as bd  # noqa: E402
import budget_governor as bg  # noqa: E402
import kit_config as kc  # noqa: E402
import model_route as mr  # noqa: E402
import remote_control_check as rcc  # noqa: E402
import router_select as rs  # noqa: E402

MODES = ("paid", "mixed", "free")
NOW = time.time()
FAILS = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)[:400]) if not cond else ""))
    if not cond:
        FAILS.append(name)


def mklab(mode, tier, pct, limit=False, paid_only=False):
    lab = os.path.join(tempfile.mkdtemp(prefix="t293-lab-"), "Claude")
    for d in ("logs", "relay/inbox", "relay/running", "relay/outbox", "plan"):
        os.makedirs(os.path.join(lab, d), exist_ok=True)
    pkg = os.path.join(lab, "relay", "inbox", "501-t293.md")
    with open(pkg, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: x\ntier: %s\ndo: fake job\nrisk: low\n" % tier)
    health = {}
    base = __import__("model_health")
    base.record_result(health, "plan", "claude-plan", {"ok": True}, NOW)
    base.record_result(health, "groq", "g-fast", {"ok": True}, NOW)
    hp = os.path.join(lab, "logs", "fake-health.json")
    tp = os.path.join(lab, "logs", "fake-tiers.json")
    with open(hp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(health, f)
    with open(tp, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"tiers": {"agents": {"intent-reviewer": "T3"}}}, f)
    with open(os.path.join(lab, "logs", "routing.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"mode": mode}, f)
    with open(os.path.join(lab, "relay", "outbox", "budget.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"weekly_used_pct": pct}, f)
    if limit:
        with open(os.path.join(lab, "relay", "outbox", "LIMIT.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"state": "hit", "kind": "limit", "resets_at": NOW + 3600}, f)
    return lab, pkg, hp, tp


def route(mode, budget, worker, tier, paid_only=False):
    pct, limit = {"low": (10, False), "high": (98, False), "limit": (10, True)}[budget]
    lab, pkg, hp, tp = mklab(mode, tier, pct, limit, paid_only)
    if paid_only:
        real = mr.router_select.select

        def paid_choice(*a, **kw):
            out = real(*a, **kw)
            for c in out:
                c.update(provider="claude-plan", model="claude-plan", plan="paid", status="selected")
            return out
        mr.router_select.select = paid_choice
    try:
        return mr.current_route(lab, worker, pkg, health_path=hp, tiers_path=tp, now=NOW, require_cli=False)
    finally:
        if paid_only:
            mr.router_select.select = real


def test_only_three_modes():
    check("model_route declares exactly three modes", tuple(mr.MODES) == MODES, mr.MODES)
    for m in (bg, bd, kc, rcc, rs):
        check("%s imports the same MODES constant" % m.__name__, tuple(getattr(m, "MODES", ())) == MODES,
              getattr(m, "MODES", None))
    check("kit settings offer only three modes", tuple(kc.ROUTER_MODES) == MODES, kc.ROUTER_MODES)
    check("kit settings default is mixed", kc.defaults()["routing"]["mode"] == "mixed", kc.defaults()["routing"]["mode"])


def test_truth_table():
    expected = {
        ("paid", "low"): ("paid", "free", "groq/g-fast"),
        ("paid", "high"): ("free", "free", "groq/g-fast"),
        ("paid", "limit"): ("free", "free", "groq/g-fast"),
        ("mixed", "low"): ("mixed", "free", "groq/g-fast"),
        ("mixed", "high"): ("mixed", "free", "groq/g-fast"),
        ("mixed", "limit"): ("mixed", "free", "groq/g-fast"),
        ("free", "low"): ("free", "free", "groq/g-fast"),
        ("free", "high"): ("free", "free", "groq/g-fast"),
        ("free", "limit"): ("free", "free", "groq/g-fast"),
    }
    for mode in MODES:
        for budget in ("low", "high", "limit"):
            label, route_tier, model = expected[(mode, budget)]
            for worker in ("cod", "opencode"):
                r2 = route(mode, budget, worker, "T2")
                got = (r2["mode"], r2["route_tier"], "%s/%s" % (r2["provider"], r2["model"]))
                check("truth table %s %s %s T2" % (mode, budget, worker), got == (label, route_tier, model), got)
            r3 = route(mode, budget, "cod", "T3")
            parked = r3["status"] == "parked" and not r3["provider"] and not r3["model"] and not r3["cli"]
            paid_t3 = r3["status"] == "selected" and r3["provider"] == "plan" and r3["model"] == "claude-plan"
            want = (mode == "paid" and budget == "low")
            check("truth table %s %s T3" % (mode, budget), (paid_t3 if want else parked), r3)


def test_paid_id_refused():
    for mode in ("free", "mixed"):
        r = route(mode, "low", "cod", "T2", paid_only=True)
        check("paid id refused in %s work route" % mode,
              r["status"] == "held" and not r["provider"] and not r["model"] and not r["cli"], r)


def test_migration():
    want = {"plan": "paid", "auto": "mixed", "safe": "mixed", "hybrid": "mixed", "bogus": "mixed"}
    log = os.path.join(tempfile.mkdtemp(prefix="t293-migrate-"), "mode-migration.log")
    for old, new in want.items():
        got = mr.migrate_mode(old, log)
        check("migration %s -> %s" % (old, new), got == new, got)
    lines = open(log, encoding="utf-8").read().splitlines()
    check("one log line per migrated value", len(lines) == len(want), lines)
    check("mixed side explained in the log", sum("mixed is the cheaper side" in ln for ln in lines) == 3, lines)
    check("unknown value logged as unknown", any("unknown" in ln for ln in lines), lines)
    for old in want:
        check("migration is one-time and idempotent", mr.migrate_mode(old, log) == want[old])
    check("one-time log is not appended twice", len(open(log, encoding="utf-8").read().splitlines()) == len(want))
    for value in MODES:
        check("valid mode %s is left alone" % value, mr.migrate_mode(value, log) == value)
    from_lab = route("plan", "low", "cod", "T2")
    check("old stored plan value reads as paid", from_lab["mode"] == "paid", from_lab["mode"])


def test_no_old_mode_literals_outside_migration():
    files = [
        "tools/model_route.py", "tools/budget_governor.py", "tools/budget_decide.py",
        "tools/kit_config.py", "tools/remote_control_check.py", "tools/router_select.py",
        "tools/router_settings_sync.py", "project-template/Claude/hooks/kit_config.py",
        "user-level-hooks/dream_router.py", "user-level-hooks/cod.cmd",
    ]
    forbidden = re.compile(r"(?:mode|budget_mode)[\w\s.\[\]()'\"=:]*?(?:auto|plan|safe|hybrid)[\"']|"
                           r"\bMODE\s*=\s*(?:auto|plan|safe|hybrid)\b", re.I)
    bad = []
    for rel in files:
        path = os.path.join(ROOT, *rel.split("/"))
        if not os.path.isfile(path):
            bad.append(rel + " missing")
            continue
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
        for n, line in enumerate(lines, 1):
            low = line.lower()
            if "migration" in low or "legacy" in low or "check_findings" in low:
                continue
            if forbidden.search(line) and not low.lstrip().startswith("#"):
                bad.append("%s:%d %s" % (rel, n, line.strip()[:80]))
    check("no old mode literal outside migration", not bad, bad[:8])


def test_console_has_three_choices():
    pages = glob.glob(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console*.html"))
    check("console pages found", len(pages) == 9, len(pages))
    for path in pages:
        text = open(path, encoding="utf-8", errors="replace").read()
        mode_json = re.search(r'"routing\.mode"\s*:\s*\[([^\]]*)\]', text)
        got = re.findall(r'"(\w+)"', mode_json.group(1)) if mode_json else []
        check("%s offers three modes" % os.path.basename(path), got == list(MODES), got)


def main():
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                check(name + " raised %r" % e, False)
    print("test_cost_modes_492: %s" % ("FAIL " + ", ".join(FAILS) if FAILS else "ok"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
