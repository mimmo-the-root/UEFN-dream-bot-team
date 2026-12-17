"""MCP-1A: the gateway lists 4 tools; the real ones are read with list_toolsets + describe_toolsets (plural, list of names).
Uses a stub client (no HTTP), so it runs where a local fake server cannot."""
import os, sys, json, time
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import mcp_map  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

SETS = {"Gate.T%d" % i: [("Get%d" % i, True), ("Set%d" % i, False)] for i in range(30)}
SETS["Odd"] = []


class Stub:
    def __init__(self, gateway=True):
        self.calls, self.gateway = [], gateway

    def start(self): pass

    def list_tools(self):
        names = ["list_toolsets", "describe_toolsets", "describe_tools", "call_tool"] if self.gateway else ["list_toolsets", "describe_toolset", "call_tool"]
        return [{"name": n, "inputSchema": {"type": "object", "properties": {"toolset_name": {}, "tool_name": {}, "arguments": {}}}} for n in names]

    def call(self, name, args):
        self.calls.append((name, args))
        if name == "list_toolsets":
            return "\n".join("- %s: Tools of %s,\nwrapped." % (t, t) for t in SETS) + "\n- Graph: noise word"
        if name == "describe_toolsets":
            return json.dumps({"toolsets": {t: {"tools": [{"name": "%s.%s" % (t, n), "description": "d", "annotations": {"accessMode": "read" if r else "write"}} for n, r in SETS[t]]} for t in args["toolset_names"] if t in SETS}})
        raise AssertionError("no tool may be called while mapping: " + name)


c = Stub()
cat, ent, mode, meta = mcp_map.fetch(c, time.time() + 60)
ok(mode == "meta" and meta["name"] == "call_tool", "gateway is read in meta mode")
ok(len(ent) == 60 and len({e["toolset"] for e in ent.values()}) == 30, "30 toolsets / 60 tools mapped, not the 4 gateway tools")
ok(all(e["toolset_name"] == e["toolset"] and "." not in e["tool_name"] for e in ent.values()), "toolset_name and tool_name are kept apart, the tool name unprefixed")
ok(ent["Gate.T3/Get3"]["readonly"] is True and ent["Gate.T3/Set3"]["readonly"] is False, "accessMode read/write is kept")
ok({n for n, _ in c.calls} == {"list_toolsets", "describe_toolsets"}, "only the two list calls were made")
batches = [a["toolset_names"] for n, a in c.calls if n == "describe_toolsets"]
ok(len(batches) >= 3 and max(map(len, batches)) <= 12, "toolsets described in batches of at most 12")
c2 = Stub(gateway=False)
try:
    mcp_map.fetch(c2, time.time() + 60)
except Exception:
    pass
ok(not any(n == "describe_toolsets" for n, _ in c2.calls), "the old singular server keeps the old path")
print("ALL PASS")
