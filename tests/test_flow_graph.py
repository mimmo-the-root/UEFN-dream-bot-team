import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import flow_graph as fg

EXPECTED = (
    ("intent-gate", "coder"),
    ("coder", "intent-reviewer"),
    ("intent-reviewer", "compliance-reviewer"),
    ("intent-reviewer", "coder"),
    ("compliance-reviewer", "planner-docs"),
    ("compliance-reviewer", "coder"),
    ("planner-docs", "intent-gate"),
)

assert fg.NODES == ("intent-gate", "coder", "intent-reviewer", "compliance-reviewer", "planner-docs")
assert tuple((a, b) for a, b, _ in fg.arrows()) == EXPECTED
adr = open(os.path.join(ROOT, "docs", "adr", "0004-plan-first-flow-arrows.md"), encoding="utf-8").read()
for a, b in EXPECTED:
    assert ("| %s | %s |" % (a, b)) in adr, (a, b)

state = {}
h1 = fg.digest("code v1")
state = fg.freeze_pass(state, "intent-gate", {"task.md": h1})
state = fg.freeze_pass(state, "coder", {"work.verse": h1})
state = fg.freeze_pass(state, "intent-reviewer", {"intent.result.md": h1})
state = fg.freeze_pass(state, "compliance-reviewer", {"compliance.result.md": h1})
assert all(state[n]["verdict"] == "PASS" for n in fg.NODES[:-1])

try:
    fg.freeze_pass(state, "intent-reviewer", {"intent.result.md": fg.digest("changed")})
except ValueError as e:
    assert "read-only" in str(e)
else:
    raise AssertionError("PASSed artifact hash was overwritten")

state = fg.record_fail(state, "coder", "acceptance exit 1")
assert state["intent-reviewer"]["verdict"] == "PASS"
assert state["compliance-reviewer"]["verdict"] == "PASS"
assert fg.rerun_nodes(state, "coder") == ["coder"]
assert fg.rerun_nodes(state, "intent-reviewer") == []
assert fg.rerun_nodes(state, "planner-docs") == ["planner-docs"]
assert fg.downstream("intent-gate") == fg.NODES[1:]
assert fg.downstream("planner-docs") == ()
print("ok flow_graph")
