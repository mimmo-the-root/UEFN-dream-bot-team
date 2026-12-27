"""When a tool itself asks to be called again, the retry brake must not refuse the identical second call."""
import json, os, subprocess, sys, tempfile
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
def brake_after(error):
    d = tempfile.mkdtemp(prefix="retry-asked-")
    e = dict(os.environ, CLAUDE_PROJECT_DIR=d, USERPROFILE=d, HOME=d, UEFN_KIT_NO_CONSOLE="1", UEFN_MCP_PREFLIGHT_STATE=os.path.join(d, "s.json"), UEFN_MCP_PREFLIGHT_LEDGER=os.path.join(d, "l.jsonl"))
    call = {"tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"toolset_name": "A.TargetToolset", "tool_name": "ListTargets", "arguments": {}}}
    run = lambda script, p: subprocess.run([sys.executable, os.path.join(H, script)], input=json.dumps(p), capture_output=True, text=True, env=e).stdout.strip()
    run("mcp_work_log.py", dict(call, hook_event_name="PostToolUseFailure", error=error))
    return run("mcp_preflight.py", call)
ok(brake_after("Target discovery has just started, so processes are still reporting in. Call ListTargets again.") == "", "a call the tool asked to repeat is let through")
ok(brake_after("No such target.") != "", "a real rejection is still braked")
print("retry asked tests OK")
