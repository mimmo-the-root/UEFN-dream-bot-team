#!/usr/bin/env python3
"""robustness_card.py - data reader for the console home page Robustness card (T-152).

build(plan_dir) reads plan/robustness.json (written by tools/robustness_report.py) and returns
{"available": bool, "ts": str, "rows": [six rows]}; a row is
{key, label, op, target, value, state}; state is green, amber, red or unknown.
A missing or broken file, or a non-number value, is "unknown" and never 0.
Targets are the owner's six numbers; data/robustness-targets.json or
plan/robustness-targets.json may override them.
"""
import json
import os

AMBER_MAX = 1.5   # max-type: up to 1.5x the limit is amber
AMBER_MIN = 0.75  # min-type: down to 0.75x the goal is amber

ORDER = [
    ("blocked_windows_per_day", "Blocked windows per day", "max", 1),
    ("context_losses_per_package", "Context losses per package", "max", 0),
    ("paid_token_share", "Paid token share", "max", 0.2),
    ("first_pass_acceptance_free", "First-pass acceptance (free)", "min", 0.8),
    ("weekly_pro_use", "Weekly Pro use", "max", 0.5),
    ("owner_interventions_per_day", "Owner interventions per day", "max", 2),
]


def _read(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _targets(plan_dir):
    found = {key: {"op": op, "value": val} for key, _l, op, val in ORDER}
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, "..", "..", "data", "robustness-targets.json"),
                 os.path.join(plan_dir, "robustness-targets.json")):
        data = _read(path)
        for key, item in ((data or {}).get("targets") or {}).items():
            if key in found and isinstance(item, dict) and item.get("op") in ("max", "min") \
                    and _number(item.get("value")) is not None:
                found[key] = {"op": item["op"], "value": item["value"]}
    return found


def state_of(value, op, target):
    if value is None:
        return "unknown"
    if op == "max":
        if value <= target:
            return "green"
        return "amber" if target > 0 and value <= target * AMBER_MAX else "red"
    if value >= target:
        return "green"
    return "amber" if value >= target * AMBER_MIN else "red"


def build(plan_dir):
    data = _read(os.path.join(plan_dir, "robustness.json"))
    numbers = {}
    if data:
        numbers = data.get("numbers") if isinstance(data.get("numbers"), dict) else data
    targets = _targets(plan_dir)
    rows = []
    for key, label, _op, _val in ORDER:
        t = targets[key]
        value = _number(numbers.get(key))
        rows.append({"key": key, "label": label, "op": t["op"], "target": t["value"],
                     "value": value, "state": state_of(value, t["op"], t["value"])})
    return {"available": data is not None, "ts": str((data or {}).get("ts") or ""), "rows": rows}
