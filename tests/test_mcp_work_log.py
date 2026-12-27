import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks"))
import mcp_work_log as W
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
ok = W.row_from_payload({"tool_input": {"toolset_name": "A.B", "tool_name": "Make", "arguments": {"x": 1}}, "tool_response": "{\"ok\": true}"})
check("a good call is logged as work/ok", ok and ok["r"] == "ok" and ok["src"] == "work" and ok["toolset"] == "A.B" and ok["tool"] == "Make")
check("the hook records the answer size and the caller", ok["chars"] == len('{"ok": true}') and ok["caller"] == "chief-of-staff")
worker = W.row_from_payload({"tool_input": {"toolset_name": "A.B", "tool_name": "Make", "arguments": {}}, "agent_type": "qa-regression", "tool_response": "{}"})
check("the hook records the agent that made the call", worker and worker["caller"] == "qa-regression")
os.environ["LAB_CALLER"] = "lab-agent"
lab = W.row_from_payload({"tool_input": {"toolset_name": "A.B", "tool_name": "Make", "arguments": {}}, "tool_response": "{}"})
del os.environ["LAB_CALLER"]
check("the lab wrapper caller is used when there is no agent type", lab and lab["caller"] == "lab-agent")
bad = W.row_from_payload({"tool_input": {"toolset_name": "A.B", "tool_name": "Make", "arguments": {}}, "tool_response": {"isError": True, "content": "bad path"}})
check("an error is logged as rejected with a reason", bad["r"] == "rejected" and "bad path" in bad["why"])
fl = W.row_from_payload({"hook_event_name": "PostToolUseFailure", "tool_input": {"toolset_name": "A.B", "tool_name": "Load", "arguments": {"p": "/x"}}, "error": "Unable to load /x"})
check("a PostToolUseFailure event is logged as rejected", fl and fl["r"] == "rejected" and "Unable to load" in fl["why"] and fl["src"] == "work")
check("other tools are ignored", W.row_from_payload({"tool_input": {"command": "ls"}}) is None)
check("junk does not raise", W.row_from_payload({}) is None)
long_ = W.row_from_payload({"tool_input": {"toolset_name": "A.B", "tool_name": "Run", "arguments": {"script": "x = 1\\n" * 500, "dry": True}}, "tool_response": "{}"})
la = json.loads(long_["args"])
check("a long script argument keeps valid JSON with its names and booleans", la["dry"] is True and "script" in la and len(long_["args"]) < 400)
import tempfile, time
with tempfile.TemporaryDirectory() as d:
    check("no marker: real work", not W.replay_on(d))
    open(os.path.join(d, "replay.on"), "w").close()
    check("fresh replay.on marks a replay run", W.replay_on(d))
    old = time.time() - 13 * 3600
    os.utime(os.path.join(d, "replay.on"), (old, old))
    check("a forgotten marker (over 12 h) is ignored", not W.replay_on(d))
import recipes_status as R, mcp_lessons as L
check("work rows are not battery rows", not L.is_battery(ok))
# T-896: the hook run as a process must feed the brake, so the guard stops the same rejected call
import subprocess
HOOKS = os.path.dirname(os.path.abspath(W.__file__))
with tempfile.TemporaryDirectory() as d:
    env = dict(os.environ, CLAUDE_PROJECT_DIR=d, UEFN_MCP_PREFLIGHT_STATE=os.path.join(d, "brake.json"), UEFN_MCP_PREFLIGHT_LEDGER=os.path.join(d, "pf.jsonl"),
               UEFN_MCP_EVIDENCE=os.path.join(d, "evidence.json"), UEFN_KIT_MCP_DIR=os.path.join(d, "map"))
    call = {"tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"toolset_name": "No.Toolset", "tool_name": "Missing", "arguments": {}}}
    def hook(name, extra):
        return subprocess.run([sys.executable, os.path.join(HOOKS, name)], input=json.dumps(dict(call, **extra)), capture_output=True, text=True, env=env, cwd=d).stdout
    check("the guard lets the first call through", "deny" not in hook("mcp_heavy_guard.py", {"hook_event_name": "PreToolUse"}))
    hook("mcp_work_log.py", {"hook_event_name": "PostToolUseFailure", "error": "Toolset 'No.Toolset' not found."})
    check("the same rejected call is stopped", "retry brake" in hook("mcp_heavy_guard.py", {"hook_event_name": "PreToolUse"}))
    hook("mcp_work_log.py", {"hook_event_name": "PostToolUse", "tool_response": "{}"})
    check("a success lifts the brake", "deny" not in hook("mcp_heavy_guard.py", {"hook_event_name": "PreToolUse"}))
print("ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
