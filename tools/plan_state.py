#!/usr/bin/env python3
"""T-857: the one record of what the Claude plan said, and the one decision made from it.

The router is the only writer: plan-state.json in its own folder, from the answers to real requests (the 429 reset time,
and the usage headers when an answer carries them). Nothing here is typed by hand and nothing probes the plan.
A stop ends at its reset time; a usage number ends at its window reset or after 24 hours. Then it is "unknown".
"""

import json
import os
import tempfile
import time

FILE = "plan-state.json"
MAX_AGE_S = 24 * 3600
BLOCK_PCT = 95.0
# anthropic-ratelimit-unified-<prefix>utilization / <prefix>reset, and the name of each window ("" = not said)
WINDOWS = (("5h-", "5 hours"), ("7d-", "7 days"), ("", ""))


def home():
    return os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")


def _num(value):
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if 0 <= n < float("inf") else None


def usage_from_headers(headers):
    """Usage windows carried by a plan answer: [{"pct": 0-100, "resets_at": epoch or None, "window": name}]. No header = []."""
    out = []
    for window, name in WINDOWS:
        used = _num(headers.get("anthropic-ratelimit-unified-%sutilization" % window))
        if used is not None:   # the header is a fraction of the window (1.0 = all used)
            out.append({"pct": round(min(used, 1.0) * 100, 1), "resets_at": _num(headers.get("anthropic-ratelimit-unified-%sreset" % window)), "window": name})
    return out


def full_window(windows):
    """Name of the window that is used up (the latest reset when both are), "" when the answer does not say."""
    full = [w for w in windows or [] if w.get("window") and (w.get("pct") or 0) >= 100]
    return max(full, key=lambda w: w.get("resets_at") or 0)["window"] if full else ""


def write(record, directory=None, now=None):
    """Save atomically; a failure never breaks a request."""
    directory = directory or home()
    data = dict(record, updated_at=time.time() if now is None else now)
    try:
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f)
        os.replace(tmp, os.path.join(directory, FILE))
    except OSError:
        pass


def read(directory=None, now=None):
    """What is known now: state "available", "stopped" or "unknown", with its source, age and usage (None = not known)."""
    now = time.time() if now is None else now
    out = {"state": "unknown", "until": None, "why": "", "limit_reached": False, "source": "", "updated_at": None,
           "age_s": None, "utilization": None, "resets_at": None, "window": ""}
    try:
        with open(os.path.join(directory or home(), FILE), encoding="utf-8") as f:
            data = json.load(f)
        stamp = _num(data.get("updated_at"))
        if stamp is None:
            return out
    except (OSError, ValueError, AttributeError):
        return out
    age = max(0, int(now - stamp))
    fresh = age <= MAX_AGE_S
    until = _num(data.get("until"))
    if data.get("state") == "stopped" and until is not None and until > now:
        out.update(state="stopped", until=until, why=str(data.get("why") or ""), limit_reached=bool(data.get("limit_reached")))
    elif data.get("state") == "available" and fresh:
        out["state"] = "available"
    live = [w for w in data.get("windows") or [] if isinstance(w, dict) and _num(w.get("pct")) is not None
            and (_num(w.get("resets_at")) is None or _num(w.get("resets_at")) > now)]
    if fresh and live:
        top = max(live, key=lambda w: _num(w["pct"]))
        out.update(utilization=_num(top["pct"]), resets_at=_num(top.get("resets_at")), window=str(top.get("window") or ""))
    if out["state"] != "unknown" or out["utilization"] is not None:
        out.update(source=str(data.get("source") or ""), updated_at=stamp, age_s=age)
    return out


def decide(mode, plan=None, safety=False, block_pct=BLOCK_PCT):
    """"plan" or "free" for one request. free: never the plan. safe: only the safety check. plan/paid: always the plan
    (its own 429 is the stop). auto: the plan unless it is stopped or its real usage reached the block threshold.
    Unknown usage follows the mode."""
    plan = plan or {}
    mode = str(mode or "auto").lower()
    if mode == "free":
        return "free"
    if mode in ("plan", "paid"):
        return "plan"
    stopped = plan.get("state") == "stopped"
    if mode == "safe":
        return "plan" if safety and not stopped else "free"
    used = plan.get("utilization")
    return "free" if stopped or (used is not None and used >= block_pct) else "plan"
