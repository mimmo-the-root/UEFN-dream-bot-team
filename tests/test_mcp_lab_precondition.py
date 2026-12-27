#!/usr/bin/env python3
"""mcp_lab.call: a read refused for a missing step does the step, retries once, and remembers it."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks"))
import mcp_lab as L  # noqa: E402

state, seen = {"open": False}, []


def once(ts, tool, args=None, peek=600):
    seen.append(tool)
    if tool == "OpenLevelSequenceAsync":
        state["open"] = True
        return "ok"
    if not state["open"]:
        raise RuntimeError("GetNodes: No Level Sequence is open in Sequencer.")
    return "nodes"


L._call_once = once
L._is_read = lambda ts, tool: tool != "SetNodes"
L.PRECONDITIONS = os.path.join(tempfile.mkdtemp(), "pre.json")
TS = L.SEQ_OPENER.split("/")[0]


def refused(tool):
    try:
        L.call(TS, tool)
    except RuntimeError:
        return True
    return False


assert refused("GetNodes") and seen == ["GetNodes"], "no sequence known: the refusal stays"
L.call(TS, "OpenLevelSequenceAsync", {"sequence": {"refPath": "/x/S.S"}})
state["open"] = False
del seen[:]
assert refused("SetNodes") and seen == ["SetNodes"], "a write is never retried"
del seen[:]
assert L.call(TS, "GetNodes") == "nodes" and seen == ["GetNodes", "OpenLevelSequenceAsync", "GetNodes"], seen
L._opened.clear()
state["open"] = False
del seen[:]
assert L.call(TS, "GetNodes") == "nodes" and seen == ["OpenLevelSequenceAsync", "GetNodes"], seen
print("OK test_mcp_lab_precondition")
