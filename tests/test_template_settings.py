"""Template OpenCode configuration stays safe and narrow; every kit command reaches existing projects through /kit-update."""
import os, sys, json, re
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
tpl = os.path.join(root, "project-template")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
config = json.load(open(os.path.join(tpl, "opencode.json"), encoding="utf-8-sig"))
perms = config["permissions"]
ok(isinstance(perms, list) and len(perms) > 0, "permissions are an ordered OpenCode rule list")
allow = [r for r in perms if r.get("effect") == "allow" and r.get("resource", "").startswith(("python", "py -3", "python3"))]
ok(len(allow) > 0, "kit scripts are pre-approved for the three python spellings")
ok(all(r["resource"].startswith(("python Claude/hooks/", "py -3 Claude/hooks/", "python3 Claude/hooks/")) for r in allow),
   "only the kit's own Claude/hooks scripts are pre-approved (no broad interpreter rule)")
bad = [r for r in perms if r.get("effect") == "allow" and re.search(r"\b(rm|mv|push|commit|reset|curl|chmod|del)\b", r.get("resource", ""))]
ok(not bad, "nothing that writes, deletes or publishes is pre-approved: %s" % bad)
ok(any(r.get("action") == "shell" and r.get("resource") == "*" and r.get("effect") == "ask" for r in perms),
   "shell commands not on the allow list ask the owner")
git_rules = [r["resource"] for r in perms if r.get("action") == "shell" and r.get("effect") == "allow" and r.get("resource", "").startswith("git ")]
def safe_git(r):
    w = r.split()
    return r.startswith("git ") and (w[1] in ("status", "diff", "log") or
           (w[1] == "worktree" and len(w) > 2 and w[2] in ("add", "remove", "prune", "list")))
ok(all(safe_git(r) for r in git_rules), "only read-only git commands and the four package worktree commands")
scripts = os.listdir(os.path.join(tpl, "Claude", "hooks"))
ok("bridge.py" in os.listdir(os.path.join(tpl, ".opencode", "plugins", "dream-team")), "OpenCode plugin bridge is in the template")
ok(os.path.isfile(os.path.join(tpl, ".opencode", "plugins", "dream-team", "index.ts")), "OpenCode plugin entry is in the template")
src = open(os.path.join(tpl, "Claude", "hooks", "kit_sync.py"), encoding="utf-8").read()
managed = re.search(r"^MANAGED = \((.*?)\)$", src, re.M).group(1)
for f in os.listdir(os.path.join(tpl, ".opencode", "commands")):
    ok(".opencode/commands/%s" % f in managed, "command %s is delivered to existing projects" % f)
ok('"codemode": false' in open(os.path.join(tpl, "opencode.json"), encoding="utf-8").read(),
   "UEFN MCP is configured with codemode false so the plugin bridge sees each call")
ok(config["mcp"]["servers"]["unreal-mcp"]["url"].startswith("http://127.0.0.1:"), "UEFN MCP server URL is configured")
ok(config["model"].startswith("deepseek/"), "default model is DeepSeek")
print("ok template settings")
