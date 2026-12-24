#!/usr/bin/env python3
"""Read budget and limit info from the relay outbox.

Claude/relay/outbox/LIMIT.json: limit hit and reset time (written by limit_resume.py).
plan-state.json (router folder, written only by the router): usage and stops measured from the plan's own answers.

Returns a small dict with the current usage status.
"""

import json
import os
import sys
from pathlib import Path

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.append(_HERE)
import plan_state  # noqa: E402


def read_limit(project_dir: str) -> dict:
    """Read LIMIT.json from relay/outbox.
    
    Returns:
        dict with keys: state, hit_at, resets_at, kind, session_id, transcript_path.
        Missing or broken file: returns empty dict.
    """
    limit_path = Path(project_dir) / "Claude" / "relay" / "outbox" / "LIMIT.json"
    try:
        with open(limit_path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "state" in data:
            return data
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    return {}


def read_budget(project_dir: str, now=None) -> dict:
    """Plan usage as the router measured it (plan-state.json). No file, expired or too old = {} (unknown).

    Returns weekly_used_pct (None when the plan's answers carried no usage), plan_state, source, age_s, resets_at, window ("5 hours", "7 days" or "").
    """
    rec = plan_state.read(now=now)
    if rec["state"] == "unknown" and rec["utilization"] is None:
        return {}
    return {"weekly_used_pct": rec["utilization"], "plan_state": rec["state"], "source": rec["source"],
            "age_s": rec["age_s"], "resets_at": rec["resets_at"], "window": rec["window"]}


def read_budget_and_limit(project_dir: str, now=None) -> dict:
    """Read both budget and limit info.
    
    Args:
        project_dir: Path to the project directory.
    
    Returns:
        dict with:
            - limit: result of read_limit()
            - budget: result of read_budget()
    """
    limit = read_limit(project_dir)
    rec = plan_state.read(now=now)
    if rec["state"] == "stopped" and rec["limit_reached"] and str(limit.get("state")) not in ("hit", "waiting"):
        limit = {"state": "hit", "kind": "limit", "resets_at": rec["until"]}
    return {"limit": limit, "budget": read_budget(project_dir, now)}


if __name__ == "__main__":
    import sys
    project_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    result = read_budget_and_limit(project_dir)
    print(json.dumps(result, indent=2, ensure_ascii=False))
