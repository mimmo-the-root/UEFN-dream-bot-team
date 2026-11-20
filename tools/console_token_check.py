#!/usr/bin/env python3
"""Console token count check — compares Console totals with Router's usage.json.

The Console tracks input/output/cache_read/cache_creation separately.
The Router combines cache_read+cache_creation into "input" for its counters.

Exit 0 = match (within tolerance). Exit 1 = mismatch > tolerance.
"""
import json
import os
import sys
import urllib.request

TOLERANCE = 50  # allow small rounding differences


def read_console_tokens(project_dir):
    """Read agent-console-tokens.json"""
    path = os.path.join(project_dir, "Claude", "logs", "agent-console-tokens.json")
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def read_router_state():
    """Fetch /router/state from the Dream Router"""
    try:
        req = urllib.request.Request("http://127.0.0.1:8787/router/state")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def check(project_dir):
    console = read_console_tokens(project_dir)
    router = read_router_state()

    if console is None:
        return {"ok": False, "reason": "Console tokens file not found or invalid"}

    if router is None:
        return {"ok": False, "reason": "Could not fetch router state"}

    # Console totals
    c_input = console.get("input", 0)
    c_output = console.get("output", 0)
    c_cache_read = console.get("cache_read", 0)
    c_cache_creation = console.get("cache_creation", 0)
    c_total = console.get("total", c_input + c_output + c_cache_read + c_cache_creation)

    # Router's models — sum across all models for the session
    # The router combines cache_read+cache_creation into "input"
    r_total_input = 0
    r_total_output = 0
    for m in router.get("models", []):
        r_total_input += m.get("input", 0)
        r_total_output += m.get("output", 0)

    # Router's "input" already includes cache_read+cache_creation
    # So to compare: console_total = (c_input - c_cache_read - c_cache_creation) + c_output + c_cache_read + c_cache_creation
    # = c_input + c_output
    # But router input = c_input + c_cache_read + c_cache_creation
    # So: router_input should ≈ console_input + console_cache_read + console_cache_creation
    # And: router_output should ≈ console_output

    expected_router_input = c_input + c_cache_read + c_cache_creation
    expected_router_output = c_output

    diff_input = abs(r_total_input - expected_router_input)
    diff_output = abs(r_total_output - expected_router_output)

    ok = diff_input <= TOLERANCE and diff_output <= TOLERANCE

    return {
        "ok": ok,
        "console": {
            "input": c_input,
            "output": c_output,
            "cache_read": c_cache_read,
            "cache_creation": c_cache_creation,
            "total": c_total,
        },
        "router": {
            "total_input": r_total_input,
            "total_output": r_total_output,
        },
        "expected_router": {
            "input": expected_router_input,
            "output": expected_router_output,
        },
        "diff": {
            "input": diff_input,
            "output": diff_output,
        },
        "tolerance": TOLERANCE,
    }


if __name__ == "__main__":
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    result = check(project_dir)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["ok"] else 1)
