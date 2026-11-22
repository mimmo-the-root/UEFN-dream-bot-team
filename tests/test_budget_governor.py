#!/usr/bin/env python3
"""T-055 pkg-215 / T-099: tests for tools/budget_governor.governor() and decision().

Decision matrix with the shipped settings (warn 70, throttle 85, block 95):
  limit hit + no reset -> free/block; limit hit + reset -> plan/none;
  release budget used up -> free/block; weekly >= block -> free/block;
  weekly >= throttle -> free/throttle; weekly >= warn -> plan/warn; else plan/none.
With no budget.* setting configured the legacy 50% rule is kept.
"""

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t099-no-global-kit-settings.json")

from budget_governor import decision, flip, governor, settings  # noqa: E402


def project(budget):
    """A temp project with one settings file holding the given budget block."""
    d = tempfile.mkdtemp(prefix="t099-gov-")
    p = os.path.join(d, "Claude", "config", "kit-settings.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"budget": budget}, f)
    return d


def mkstate(limit_state=None, resets_at=None, weekly_pct=None, used=None):
    s = {}
    if limit_state is not None:
        s["limit"] = {"state": limit_state}
        if resets_at is not None:
            s["limit"]["resets_at"] = resets_at
    b = {}
    if weekly_pct is not None:
        b["weekly_used_pct"] = weekly_pct
    if used is not None:
        b["release_tokens_used"] = used
    if b:
        s["budget"] = b
    return s


def verdict(state, p):
    d = decision(state, p)
    return d["mode"], d["action"], d["reason"]


def test_hit_before_reset_free():
    now = int(time.time())
    assert governor(mkstate("hit", now + 3600, 10)) == "free", "limit hit before reset => free"
    assert verdict(mkstate("hit", now + 3600, 10), None)[1:] == ("block", "limit")


def test_hit_after_reset_plan():
    now = int(time.time())
    assert governor(mkstate("hit", now - 3600, 10)) == "plan", "limit hit after reset => plan"
    assert verdict(mkstate("hit", now - 3600, 10), None)[1:] == ("none", "reset")


def test_weekly_over_50_free():
    assert governor(mkstate(None, None, 50.0)) == "free", "weekly 50 => free (legacy threshold)"
    assert governor(mkstate(None, None, 99)) == "free", "weekly 99 => free"


def test_weekly_under_50_plan():
    assert governor(mkstate(None, None, 49)) == "plan", "weekly 49 => plan"
    assert governor(mkstate(None, None, 0)) == "plan", "weekly 0 => plan"


def test_default_plan():
    assert governor(mkstate()) == "plan", "no state => plan"
    assert settings()["warn_pct"] == 50.0, "no settings => legacy thresholds"


def test_warn_pct_setting_changes_decision():
    low = project({"warn_pct": 60, "throttle_pct": 85, "block_pct": 95})
    high = project({"warn_pct": 80, "throttle_pct": 85, "block_pct": 95})
    state = mkstate(None, None, 60)
    assert verdict(state, low) == ("plan", "warn", "warn_pct"), decision(state, low)
    assert verdict(state, high) == ("plan", "none", "ok"), decision(state, high)


def test_throttle_pct_setting_changes_decision():
    low = project({"warn_pct": 50, "throttle_pct": 60, "block_pct": 95})
    high = project({"warn_pct": 50, "throttle_pct": 80, "block_pct": 95})
    state = mkstate(None, None, 60)
    assert verdict(state, low) == ("free", "throttle", "throttle_pct"), decision(state, low)
    assert verdict(state, high) == ("plan", "warn", "warn_pct"), decision(state, high)


def test_block_pct_setting_changes_decision():
    low = project({"warn_pct": 50, "throttle_pct": 60, "block_pct": 70})
    high = project({"warn_pct": 50, "throttle_pct": 60, "block_pct": 90})
    state = mkstate(None, None, 70)
    assert verdict(state, low) == ("free", "block", "block_pct"), decision(state, low)
    assert verdict(state, high) == ("free", "throttle", "throttle_pct"), decision(state, high)


def test_release_token_budget_setting_changes_decision():
    small = project({"release_token_budget": 1000})
    large = project({"release_token_budget": 2000})
    unlimited = project({"release_token_budget": 0})
    state = mkstate(None, None, 10, used=1000)
    assert verdict(state, small) == ("free", "block", "release_budget"), decision(state, small)
    assert verdict(state, large) == ("plan", "none", "ok"), decision(state, large)
    assert verdict(state, unlimited) == ("plan", "none", "ok"), "0 = no limit"


def test_weekly_used_pct_from_owner_setting_and_state():
    thresholds = {"warn_pct": 50, "throttle_pct": 85, "block_pct": 95}
    low = project(dict(thresholds, weekly_used_pct=10))
    high = project(dict(thresholds, weekly_used_pct=90))
    assert verdict(mkstate(), low) == ("plan", "none", "ok"), decision(mkstate(), low)
    assert verdict(mkstate(), high) == ("free", "throttle", "throttle_pct"), decision(mkstate(), high)
    assert decision(mkstate(), high)["pct_source"] == "settings"
    fresh = decision(mkstate(None, None, 10), high)
    assert fresh["mode"] == "plan" and fresh["pct_source"] == "state", fresh


def test_flip_both_ways_on_a_temp_copy():
    """T-025: a simulated limit hit and a reset flip routing.json both ways; other keys kept; one log line per flip; no restart."""
    d = tempfile.mkdtemp()
    routing = os.path.join(d, "routing.json")
    log = os.path.join(d, "budget-governor.log")
    json.dump({"mode": "plan", "spread": True, "chain": ["a", "b"], "KEEP": 1}, open(routing, "w"))
    now = int(time.time())
    hit = {"limit": {"state": "hit", "resets_at": now + 3600}, "budget": {"weekly_used_pct": 10}}
    assert flip(d, routing, log, hit) == ("plan", "free", True)
    cfg = json.load(open(routing))
    assert cfg["mode"] == "free" and cfg["KEEP"] == 1 and cfg["chain"] == ["a", "b"], cfg
    assert flip(d, routing, log, hit) == ("free", "free", False), "no change = no flip and no log line"
    reset = {"limit": {"state": "hit", "resets_at": now - 60}, "budget": {"weekly_used_pct": 10}}
    assert flip(d, routing, log, reset) == ("free", "plan", True), "back to plan at the reset"
    lines = open(log).read().strip().split("\n")
    assert len(lines) == 2 and "plan -> free" in lines[0] and "free -> plan" in lines[1], lines
    for mode in ("safe", "auto"):  # the owner's choice is never overridden
        json.dump({"mode": mode}, open(routing, "w"))
        assert flip(d, routing, log, hit)[2] is False
        assert json.load(open(routing))["mode"] == mode
    assert not os.path.exists(routing + ".tmp")


if __name__ == "__main__":
    test_flip_both_ways_on_a_temp_copy()
    test_hit_before_reset_free()
    test_hit_after_reset_plan()
    test_weekly_over_50_free()
    test_weekly_under_50_plan()
    test_default_plan()
    test_warn_pct_setting_changes_decision()
    test_throttle_pct_setting_changes_decision()
    test_block_pct_setting_changes_decision()
    test_release_token_budget_setting_changes_decision()
    test_weekly_used_pct_from_owner_setting_and_state()
    print("All tests passed")
