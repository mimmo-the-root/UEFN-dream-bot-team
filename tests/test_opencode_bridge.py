"""OpenCode bridge: translates OpenCode V2 plugin events to the existing Python hooks.

Checks tool-name/key normalization, read_guard deny via the read tool, read-only UEFN MCP
auto-allow via permission.evaluate, changing MCP tools left alone, cod_activity logging and
a safe session.start. Temporary project only.
"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BRIDGE = os.path.join(ROOT, "project-template", ".opencode", "plugins", "dream-team", "bridge.py")
TPL = os.path.join(ROOT, "project-template")
d = tempfile.mkdtemp(prefix="oc-bridge-")
try:
    proj = os.path.join(d, "proj")
    os.makedirs(proj)
    shutil.copytree(os.path.join(TPL, "Claude"), os.path.join(proj, "Claude"))
    big = os.path.join(proj, "big.md")
    open(big, "w", encoding="utf-8").write("# Big\n" + "\n".join("line %d of the big document" % i for i in range(4000)))
    small = os.path.join(proj, "small.md")
    open(small, "w", encoding="utf-8").write("# Small\nhello\n")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=proj, UEFN_HOME=os.path.join(d, "home"),
               UEFN_LAB=os.path.join(proj, "Claude"), PYTHONIOENCODING="utf-8")

    def call(event, payload):
        r = subprocess.run([sys.executable, BRIDGE, event], input=json.dumps(payload), capture_output=True,
                           text=True, encoding="utf-8", env=env, timeout=60)
        assert r.returncode == 0, (r.returncode, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    res = call("tool.before", {"projectDir": proj, "tool": "read", "input": {"path": big}})
    assert res["decision"] == "deny" and "big.md" in res["reason"], res
    res = call("tool.before", {"projectDir": proj, "tool": "read", "input": {"path": small}})
    assert res["decision"] is None, res
    res = call("permission.evaluate", {"projectDir": proj, "action": "unreal-mcp_EditorToolset_GetProjectContext", "resources": ["*"], "effect": "ask"})
    assert res["decision"] == "allow", res
    res = call("permission.evaluate", {"projectDir": proj, "action": "unreal-mcp_EditorToolset_DeleteActor", "resources": ["*"], "effect": "ask"})
    assert res["decision"] is None, res
    call("tool.after", {"projectDir": proj, "tool": "shell", "input": {"command": "echo hi"}, "status": "completed", "result": {"output": "hi"}})
    log = os.path.join(proj, "Claude", "logs", "cod-activity.jsonl")
    row = json.loads(open(log, encoding="utf-8").read().strip().splitlines()[-1])
    assert row["tool"] == "Bash", row
    res = call("session.start", {"projectDir": proj, "sessionID": "ses_test", "first": True})
    assert isinstance(res.get("context"), list), res
    print("ok opencode bridge")
finally:
    shutil.rmtree(d, ignore_errors=True)
