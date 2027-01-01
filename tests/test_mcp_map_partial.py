"""T-1068: an incomplete tool list never replaces the map nor deletes test results, and the proofs shipped with the kit are shown to everybody."""
import json, os, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import toolset_diff as td  # noqa: E402
import recipes_status as rs  # noqa: E402
import mcp_map  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

def catalog(sets, each=20):
    return {"Set%02d/Tool%02d" % (s, t): "Does thing %d %d." % (s, t) for s in sets for t in range(each)}

def saved(d):
    return json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))["tools"]

d = tempfile.mkdtemp()
td.apply_map(catalog(range(20)), d)                       # 400 tools
res, code = td.apply_map(catalog(range(3)), d)            # 340 tools of whole groups are missing
ok(res["state"] == "partial" and code == 0 and len(saved(d)) == 400, "an incomplete list leaves the map as it was")
res, code = td.apply_map(catalog(range(19)), d)           # one small group really gone
ok(res["state"] == "changed" and len(saved(d)) == 380, "a small real removal is still recorded")
res, code = td.apply_map(catalog(range(18)), d, unread={"Set18"})
ok(len(saved(d)) == 380, "a toolset that did not answer keeps its tools")


class Gateway:
    """describe_toolsets fails for a whole batch when one toolset in it is broken."""
    server, unread = {}, None
    def start(self): pass
    def list_tools(self): return [{"name": n} for n in ("list_toolsets", "describe_toolsets", "call_tool")]
    def call(self, name, args):
        if name == "list_toolsets":
            return json.dumps({"toolsets": [{"name": "Good%d" % i} for i in range(5)] + [{"name": "Broken"}]})
        names = args["toolset_names"]
        if "Broken" in names:
            raise mcp_map.ToolError("one toolset failed")
        return json.dumps({"toolsets": {n: {"tools": [{"name": n + ".Get", "description": "x"}]} for n in names}})

import time
g = Gateway()
cat = mcp_map.fetch(g, time.time() + 30)[0]
ok(len(cat) == 5 and g.unread == {"Broken"}, "one broken toolset does not hide the others: %s %s" % (sorted(cat), g.unread))

merged = {"Kit/Proven": {"status": "proven"}, "Here/Proven#b": {"status": "proven"}, "Kit/Untested": {"status": "unverified"}}
ok(rs.kit_tested(merged, ["Here/Proven"]) == ["Kit/Proven"], "tools the kit proved are added to the user's list, once")

rs.load_recipes = lambda path=None: merged
d = tempfile.mkdtemp()
td.apply_map({"Here/Proven": "x", "Here/Other": "y"}, d)
s = mcp_map.summary(d)["recipes"]["tool_states"]
ok(s["total"] == 3 and s["proven"] == 2, "the console counts the kit's proven tools even when the map lacks them: %s" % s)
