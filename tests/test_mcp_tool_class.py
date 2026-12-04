"""T-183: every known MCP tool has a class; only 377 are read-only (T-703: 839 live keys); golden set read-only; unknown verbs never read."""
import os, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(root, "tools"))
import mcp_tool_class as m
errs, d = m.check()
assert not errs, errs
assert d["count"] == 839 and d["classes"]["read"] == 377, d["classes"]
assert sum(d["classes"].values()) == 839
assert m.classify("X/GetThing") == "read" and m.classify("X/GetAndSetThing") == "write"
assert m.classify("X/Frobnicate") == "write" and m.classify("X/DeleteThing") == "dangerous"
assert m.classify("editor_toolset/execute_python") == "dangerous" and m.classify("X/SelectActors") == "scratch"
assert m.classify("a/find_or_create_track") == "write"
print("ok mcp_tool_class")
