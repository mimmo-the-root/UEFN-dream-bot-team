#!/usr/bin/env python3
"""T-025 / pkg-215 / T-099: budget_governor.py — flip routing mode between "paid" and "free" based on budget state.

The router (dream_router.py) calls governor() to ask which mode to use for the next request.
This keeps the budget decision in one place and makes it testable without touching the router.

T-099: decision() also reads the budget.* settings (tools/kit_config.py): warn_pct, throttle_pct,
block_pct, the owner's weekly_used_pct (state file first, settings as fallback) and
release_token_budget. With no threshold configured the legacy 50% rule is kept.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_route import MODES, migrate_mode  # noqa: E402

# Budget state file (written by budget_read.py / budget_decide.py consumers)
BUDGET_FILE = Path(__file__).resolve().parent.parent / "budget_state.json"

# Thresholds
WEEKLY_PCT_PLAN_MAX = 50.0  # legacy value when no budget.* threshold is configured
RESET_GRACE_SECONDS = 0  # no grace: reset time is the switch point
_PCT_KEYS = ("warn_pct", "throttle_pct", "block_pct")


def _kit_config():
    """The kit settings module, next to this file in the kit repo or in an installed project."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import kit_config
    return kit_config


def _present(data, key):
    """True when a dotted key is explicitly written in one settings file."""
    cur = data
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return False
        cur = cur[part]
    return True


def _number(value, fallback=None):
    try:
        n = float(value)
        return n if n == n and n not in (float("inf"), float("-inf")) else fallback
    except (TypeError, ValueError):
        return fallback


def settings(project=None):
    """Effective budget settings used by the governor (missing keys keep the old behaviour)."""
    kc = _kit_config()
    cfg, _note = kc.load(project)  # one read of each settings file, invalid values already defaulted
    project_data, global_data = kc._read(project)[0], kc._read_global()

    def configured(key):
        return _present(project_data, key) or _present(global_data, key)

    defaults = kc.defaults()["budget"]
    legacy = all(not configured("budget." + k) for k in _PCT_KEYS)
    out = {}
    for k in _PCT_KEYS:
        fallback = WEEKLY_PCT_PLAN_MAX if legacy else defaults[k]
        out[k] = _number(cfg["budget"][k], fallback) if configured("budget." + k) else fallback
    for k, key, fallback in (("release_token_budget", "budget.release_token_budget", 0),
                             ("weekly_used_pct", "budget.weekly_used_pct", None)):
        out[k] = _number(cfg["budget"][k], fallback) if configured(key) else fallback
    return out


def _now_ts():
    return int(time.time())


def _load_state():
    """Load budget state from disk; return {} if missing/unreadable."""
    try:
        with open(BUDGET_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


def _reset_passed(state, now=None):
    """True if the limit's reset time has already passed (now >= resets_at). `now` (epoch seconds) is a fake clock for tests."""
    now = _now_ts() if now is None else now
    limit = state.get("limit") or {}
    resets_at = limit.get("resets_at")
    if resets_at is None:
        return True  # no reset time = treat as reset
    if isinstance(resets_at, str):
        try:
            dt = datetime.fromisoformat(resets_at.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp() <= now
        except ValueError:
            return True
    try:
        return float(resets_at) <= now
    except (TypeError, ValueError):
        return True


def decision(state=None, project=None, now=None):
    """Return the full budget decision as a dict.

    mode:   "free" or "paid" (what governor() and the router consume)
    action: "none" | "warn" | "throttle" | "block", from the configured thresholds
    The settings used (warn_pct, throttle_pct, block_pct, release_token_budget,
    weekly_used_pct) are included so a caller can explain the decision.
    Decision order: limit hit, release token budget, block_pct, throttle_pct, warn_pct.
    """
    if state is None:
        state = _load_state()
    if not isinstance(state, dict):
        state = {}
    cfg = settings(project)
    limit = state.get("limit") or {}
    budget = state.get("budget") or {}
    passed = _reset_passed(state, now)
    pct = _number(budget.get("weekly_used_pct"), None)
    cfg["pct_source"] = "state" if pct is not None else ("settings" if cfg["weekly_used_pct"] is not None else None)
    if pct is None:
        pct = cfg["weekly_used_pct"]
    cfg["weekly_used_pct"] = pct
    used = _number(budget.get("release_tokens_used"), None)
    cfg["release_tokens_used"] = used

    def result(mode, action, reason):
        out = dict(cfg)
        out.update(mode=mode, action=action, reason=reason)
        return out

    limit_state = limit.get("state")
    if limit_state == "hit" and not passed:
        return result("free", "block", "limit")
    if limit_state == "hit" and passed:
        return result(MODES[0], "none", "reset")
    if used is not None and cfg["release_token_budget"] > 0 and used >= cfg["release_token_budget"]:
        return result("free", "block", "release_budget")
    if pct is not None:
        if pct >= cfg["block_pct"]:
            return result("free", "block", "block_pct")
        if pct >= cfg["throttle_pct"]:
            return result("free", "throttle", "throttle_pct")
        if pct >= cfg["warn_pct"]:
            return result(MODES[0], "warn", "warn_pct")
    return result(MODES[0], "none", "ok")


def governor(state=None, project=None):
    """Return "free" or the first mode for the current budget state."""
    return decision(state, project)["mode"]


def governor_mode(state=None, project=None):
    """Alias kept for callers that want the explicit name."""
    return governor(state, project)


def flip(project_dir, routing_path, log_path=None, state=None, now=None):
    """Read LIMIT.json + budget.json (budget_read), decide paid or free (the decision above, which also returns to paid once
    the reset time has passed) and write the mode into routing.json: the other keys are kept, the file is written to a temp
    file and renamed. Only a routing.json already on a budget mode is flipped; an owner-chosen mixed mode is left alone.
    T-239: a flip to free remembers the mode it left in routing.json["governor"]["prev_mode"]; the way back restores only
    that remembered mode, so a "free" the owner chose by hand stays free. Every flip, and every change of action or reason
    inside one mode, appends one log line with its reason.
    `now` (epoch seconds) is a fake clock for tests. Never prints or logs a key or token.
    Returns (old_mode, new_mode, flipped)."""
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    if state is None:
        from budget_read import read_budget_and_limit
        state = read_budget_and_limit(project_dir)
    verdict = decision(state, project_dir, now)
    new = verdict["mode"]
    try:
        with open(routing_path, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return None, new, False
    if not isinstance(cfg, dict):
        return None, new, False
    old = migrate_mode(cfg.get("mode"))
    if old not in (MODES[0], "free"):
        return old, new, False
    gov = cfg.get("governor") if isinstance(cfg.get("governor"), dict) else {}
    flipped = old != new
    if flipped and new == MODES[0] and gov.get("prev_mode") != MODES[0]:
        return old, old, False  # a free chosen by the owner is not the governor's to undo
    if flipped:
        if new == "free":
            gov["prev_mode"] = old
        else:
            gov.pop("prev_mode", None)
        cfg["mode"] = new
    seen = (gov.get("action", "none"), gov.get("reason", "ok"))  # nothing recorded = the quiet state
    gov["action"], gov["reason"] = verdict["action"], verdict["reason"]
    if not flipped and seen == (gov["action"], gov["reason"]):
        return old, new, False
    cfg["governor"] = gov
    tmp = str(routing_path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    os.replace(tmp, routing_path)
    if log_path:
        os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
        stamp = datetime.fromtimestamp(_now_ts() if now is None else now, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        what = "mode %s -> %s" % (old, new) if flipped else "mode %s action %s -> %s" % (old, seen[0], verdict["action"])
        with open(log_path, "a", encoding="utf-8") as f:
            f.write("%s %s reason=%s (limit=%s weekly_used_pct=%s action=%s)\n" % (
                stamp, what, verdict["reason"], (state.get("limit") or {}).get("state"), verdict["weekly_used_pct"], verdict["action"]))
    return old, new, flipped


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:  # python tools/budget_governor.py <project_dir> <routing.json> [log file]
        print(flip(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
    else:
        print(governor())
