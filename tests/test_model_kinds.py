#!/usr/bin/env python3
"""T-783: model kinds, translation probe, best_for. Part 1 (step 1): the keeper never sets tool_call_ok."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def test_tool_call_ok():
    store = {}
    mh.ensure(store, "p", "m")["tool_call_ok"] = False   # the sweep saw a failed real tool call
    mh.record_result(store, "p", "m", {"ok": True, "latency_ms": 5, "context_ok": True}, 1000.0)
    check("a keeper result leaves the sweep's tool_call_ok False", store[mh.key_of("p", "m")]["tool_call_ok"] is False)
    src = open(mk.__file__, encoding="utf-8").read()
    check("the keeper source does not write tool_call_ok from the score", '"tool_call_ok": score' not in src)


test_tool_call_ok()

if __name__ == "__main__":
    print("test_model_kinds: " + ("ok" if not fails else "FAIL " + ", ".join(fails)))
    sys.exit(1 if fails else 0)
