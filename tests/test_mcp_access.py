"""MCP-1A2: the server's accessMode is the truth for read/write/execute; the name only fills in when it is missing;
a contrast between the two counts as writing (never callable by the kit). No HTTP: stub client and a temporary map folder."""
import os, sys, json, time, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import toolset_diff as td  # noqa: E402
import mcp_map  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

# classify: (name, server mode) -> (access, contrast)
ok(td.classify("GetThing", "read") == ("read", False), "name read + server read = read, no contrast")
ok(td.classify("SetThing", "write") == ("write", False), "name write + server write = write")
ok(td.classify("SelectActor", "write") == ("write", False), "a name the kit does not know: the server decides")
ok(td.classify("SelectActor", "read") == ("read", False), "unknown name + server read = read (no contrast: the name says nothing)")
ok(td.classify("CheckIn", "execute") == ("execute", True), "name says read (Check...) but the server says execute: contrast, kept as execute")
ok(td.classify("GetView", "write") == ("write", True), "name read, server write: contrast, write")
ok(td.classify("LoadAsset", "read") == ("write", True), "name write, server read: contrast, WRITE wins (not callable)")
ok(td.classify("GetThing", None) == ("read", False) and td.classify("Frobnicate", None) == ("?", False), "no accessMode: the name is used, '?' only then")

SETS = {"T.A": [("GetOne", "read"), ("SetOne", "write"), ("CheckIn", "execute"), ("LoadAsset", "read"), ("Bake", "write"), ("Frame", "read"), ("GetView", "write")]}


class Stub:
    def start(self): pass
    def list_tools(self): return [{"name": n, "inputSchema": {"type": "object", "properties": {"toolset_name": {}, "tool_name": {}, "arguments": {}}}} for n in ("list_toolsets", "describe_toolsets", "call_tool")]
    def call(self, name, args):
        if name == "list_toolsets":
            return "- T.A: tools"
        return json.dumps({"toolsets": {"T.A": {"tools": [{"name": "T.A." + n, "description": "Does %s here." % n, "annotations": {"accessMode": m}} for n, m in SETS["T.A"]]}}})


cat, ent, mode, meta = mcp_map.fetch(Stub(), time.time() + 30)
ro = {e["name"]: e["readonly"] for e in ent.values()}
ok(ro["GetOne"] is True and ro["Frame"] is True, "server read (no contrast) is read-only")
ok(ro["LoadAsset"] is False and ro["CheckIn"] is False and ro["GetView"] is False and ro["SetOne"] is False and ro["Bake"] is False, "contrasts, write and execute are never read-only")
ok(not any(mcp_map.safe_to_call(dict(e, required=[])) for e in ent.values() if e["name"] in ("LoadAsset", "CheckIn", "GetView", "SetOne", "Bake")), "none of them can be called by the kit, even with no arguments")

d = tempfile.mkdtemp()
res, code = td.apply_map(cat, d, "9", True, "s", {k: e.get("schema") for k, e in ent.items()}, {k: e.get("mode") for k, e in ent.items()})
ok(res["state"] == "first_snapshot", "map saved")
s = mcp_map.summary(d)
ok((s["read"], s["write"], s["execute"], s["unclassified"], s["contrasts"]) == (2, 4, 1, 0, 3), "counts: read/write/execute separate, nothing unclassified, 3 contrasts (got %s)" % ((s["read"], s["write"], s["execute"], s["unclassified"], s["contrasts"]),))
ok(s["read"] + s["write"] + s["execute"] == s["count"], "the three counts add up to the total")
rows = mcp_map.contrasts(d)
ok(sorted(r[1] for r in rows) == ["CheckIn", "GetView", "LoadAsset"], "the contrast list names the tools")
proj = tempfile.mkdtemp()
path, n = mcp_map.write_contrasts(proj, d)
txt = open(path, encoding="utf-8").read()
ok(n == 3 and "| T.A | LoadAsset | write | read | write |" in txt and path.replace("\\", "/").endswith("Claude/logs/mcp-access-contrasts.md"), "the contrasts go to <project>/Claude/logs with toolset, name, accessMode")
ok("| Execute |" in open(os.path.join(d, "MAP.md"), encoding="utf-8").read(), "MAP.md has an Execute column")
print("ALL PASS")
