"""T-1014: argument names are checked against the map made by autodiscovery, nested ones too; no hook message suggests old names."""
import json, os, subprocess, sys, tempfile, uuid
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks")
sys.path.insert(0, H)
import toolset_diff as TD
D = tempfile.mkdtemp(prefix="schema-args-test-")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
schema = {"type": "object", "required": ["filter"], "properties": {"filter": {"type": "object", "properties": {"folderPath": {"type": "string"}, "name": {"type": "string"}}}}}
TD.apply_map({"X.AssetToolset/FindAssets": "Finds assets."}, D, schemas={"X.AssetToolset/FindAssets": schema})
def run(args, toolset="X.AssetToolset", tool="FindAssets"):
    e = dict(os.environ, UEFN_KIT_MCP_DIR=D, UEFN_KIT_NO_CONSOLE="1", UEFN_MCP_PREFLIGHT_STATE=os.path.join(D, uuid.uuid4().hex + ".json"), UEFN_MCP_PREFLIGHT_LEDGER=os.path.join(D, "l.jsonl"))
    p = json.dumps({"tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"toolset_name": toolset, "tool_name": tool, "arguments": args}})
    r = subprocess.run([sys.executable, os.path.join(H, "mcp_preflight.py")], input=p, capture_output=True, text=True, env=e)
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"] if r.stdout.strip() else ""
ok(run({"filter": {"folderPath": "/a", "name": "b"}}) == "", "the names of the schema pass")
why = run({"folder_path": "/a", "name": "b"}); ok("folder_path" in why and "filter" in why, "an old name is refused and the valid one is named")
why = run({"filter": {"folder_path": "/a"}}); ok("filter.folder_path" in why and "folderPath" in why, "a wrong nested name is refused")
ok("filter" in run({}), "a missing required argument is refused")
ok(run({"anything": 1}, tool="Unknown") == "", "a tool the map has never seen is not blocked")
ok(run({}, tool="Unknown") == "", "a call without arguments is not stopped")
def gate(name, args):
    e = dict(os.environ, UEFN_KIT_MCP_DIR=D, UEFN_KIT_NO_CONSOLE="1", UEFN_MCP_PREFLIGHT_STATE=os.path.join(D, "gate.json"), UEFN_MCP_PREFLIGHT_LEDGER=os.path.join(D, "l.jsonl"))
    p = json.dumps({"tool_name": "mcp__unreal-mcp__" + name, "tool_input": args})
    return subprocess.run([sys.executable, os.path.join(H, "mcp_preflight.py")], input=p, capture_output=True, text=True, env=e).stdout.strip()
for _ in range(2):   # twice: neither the missing schema nor the retry brake may stop a discovery call
    for name, args in (("list_toolsets", {}), ("describe_toolsets", {"toolset_names": ["X.AssetToolset"], "include_schemas": True}), ("describe_tools", {"tool_names": ["a"]})):
        ok(gate(name, args) == "", "discovery call %s is never refused" % name)
src = open(os.path.join(H, "mcp_heavy_guard.py"), encoding="utf-8").read()
msgs = src[src.index("def verdict"):src.index("def avoided")]
ok("folder_path" not in msgs and "asset_type" not in msgs, "the guard suggests no old argument name")
import mcp_map as M
class Gateway:
    def start(self): pass
    def list_tools(self): return [{"name": "list_toolsets"}, {"name": "describe_toolsets"}, {"name": "call_tool"}]
    def call(self, name, args):
        if name == "list_toolsets":
            return json.dumps({"toolsets": [{"name": "X.AssetToolset"}]})
        sch = schema if args.get("include_schemas") else None   # the server sends schemas only when asked
        return json.dumps({"toolsets": {"X.AssetToolset": {"tools": [{"name": "X.AssetToolset.FindAssets", "description": "Finds assets.", "inputSchema": sch}]}}})
import time
entries = M.fetch(Gateway(), time.time() + 30)[1]
ok(entries and all(e["schema"] for e in entries.values()), "the map asks the gateway for the argument schemas")
print("schema args tests OK")
