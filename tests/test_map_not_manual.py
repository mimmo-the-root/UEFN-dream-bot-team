"""T-197: the project CLAUDE.md is a short map; every old hard rule is still in the map or in a linked file; fixed context falls >= 30%."""
import json, os, re, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = os.path.join(root, "project-template")
fails = 0
def ok(c, m):
    global fails
    if not c:
        fails += 1; print("FAIL", m)
def rd(p): return open(p, encoding="utf-8").read().replace("\r\n", "\n")
cm = rd(os.path.join(T, "CLAUDE.md"))
links = set(re.findall(r"Claude/reference/rules/([\w-]+\.md)", cm))
ok("hard-rules.md" in links, "map links the hard-rules file")
linked = ""
for n in links:
    p = os.path.join(T, "Claude", "reference", "rules", n)
    ok(os.path.isfile(p), "linked file exists " + n)
    if os.path.isfile(p): linked += rd(p)
RULES = {  # old hard rule -> a distinctive phrase that must survive in map or linked file
    "privacy": ["***anonymized***", "Never touch assets created by Epic"],
    "genre-check": ["Claude/docs/.genre", "epic-template"],
    "never-kill-editor": ["Never close or kill a RUNNING UEFN editor", "auto-recover: yes"],
    "mcp-reconnect": ["uefn_mcp.py wait --max 3600"],
    "team-roles": ["intent-gate", "growth-manager"],
    "skill-harness": ["skill-reflector"], "ui-harvest": ["ui-screenshots-pending"],
    "console-fallback": ["8765/whoami"], "technique-skills": ["skills_lib.py techniques"],
    "brain-before-asking": ["wiki/hot.md"], "delivery-standard": ["P<phase>-R<n>"],
    "first-choices": ["AskUserQuestion"], "island-code": [".island-code"],
    "docs-format": ["docs_lint.py"], "cost-discipline": ["S = compliance-reviewer only"],
    "token-discipline": ["Identical calls batching", "never read ROADMAP.md"],
    "learning-first": ["learn_gate.py"], "relay": ["relay_plan.py"],
    "plain-language": ["Technical:"], "decisions": ["DECISIONS.md"],
    "player-clarity": ["ten seconds"], "check-and-gate": ["NEVER.md"],
    "no-delete": ["_to_delete"], "debug-flags": ["safety_samples", "debug_log.py"],
}
whole = cm + linked
for k, phr in RULES.items():
    for p in phr:
        ok(p in whole, "hard rule '%s' lost phrase %r" % (k, p))
for name in ["mcp-reconnect", "team-roles", "debug-flags", "relay", "island-code", "no-delete", "decisions"]:
    ok("KIT:BEGIN %s -->" % name in cm and "KIT:END %s -->" % name in cm, "block kept in map: " + name)
body = re.sub(r"<!--.*?-->", "", cm, flags=re.S)
lines = len([l for l in body.splitlines() if l.strip()])
ok(lines <= 60, "map is short (%d content lines)" % lines)
base = json.load(open(os.path.join(root, "tests", "token-budget.json")))["project CLAUDE.md"]
ok(len(cm) <= base * 0.70, "fixed context fell >= 30%%: %d chars vs baseline %d" % (len(cm), base))
print("%d FAIL" % fails if fails else "ok map not manual (%d lines, %d chars, baseline %d)" % (lines, len(cm), base)); sys.exit(1 if fails else 0)
