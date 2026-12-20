"""T-810: deny rules v2. Each rule blocks on its own, the allowed commands and tool names still pass, and kit_doctor names
the rule that is missing. Works on temp copies of project-template: nothing real is touched."""
import fnmatch, json, os, shutil, sys, tempfile

KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TPL = os.path.join(KIT, "project-template")
H = os.path.join(TPL, "Claude", "hooks")
sys.path.insert(0, H)
sys.path.insert(0, os.path.join(KIT, "tools"))
import deny_rules  # noqa: E402
import mcp_heavy_guard as G  # noqa: E402

failed = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        failed.append(m)


def denies(deny, spec):
    return any(fnmatch.fnmatchcase(spec, p) for p in deny)


def rules():
    return json.load(open(os.path.join(TPL, "Claude", "config", "deny-rules.json"), encoding="utf-8-sig"))["rules"]


def project_without(*pattern_ids):
    """A temp project with the template's rules file and settings.json, minus the deny strings of the given rule ids."""
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, ".claude")); os.makedirs(os.path.join(d, "Claude", "config"))
    shutil.copy(os.path.join(TPL, "Claude", "config", "deny-rules.json"), os.path.join(d, "Claude", "config", "deny-rules.json"))
    s = json.load(open(os.path.join(TPL, ".claude", "settings.json"), encoding="utf-8-sig"))
    drop = [r["pattern"] for r in rules() if r["id"] in pattern_ids]
    s["permissions"]["deny"] = [p for p in s["permissions"]["deny"] if p not in drop]
    json.dump(s, open(os.path.join(d, ".claude", "settings.json"), "w", encoding="utf-8"))
    return d


settings = json.load(open(os.path.join(TPL, ".claude", "settings.json"), encoding="utf-8-sig"))["permissions"]
deny = settings["deny"]

# 1-3: each settings.json rule blocks by itself, and the doctor sees it missing when only that one is removed
for rid, spec in (("bash-git-push", "Bash(git push origin main)"), ("bash-rm-rf", "Bash(rm -rf some/dir)"),
                  ("chrome-tools", "mcp__claude-in-chrome__navigate")):
    ok(denies(deny, spec), "1-3 the template denies %s (%s)" % (spec, rid))
    d = project_without(rid)
    ok(deny_rules.missing(d) == [rid], "1-3 removing only %s makes missing() say exactly that: %s" % (rid, deny_rules.missing(d)))
    shutil.rmtree(d, ignore_errors=True)

# 4-5: the two enforced MCP name rules block alone (whole tokens, camelCase and snake_case)
for rid, names in (("mcp-publish", ("PublishIsland", "publish_island")), ("mcp-bump", ("BumpVersion", "bump_version"))):
    ok(all(rid in deny_rules.verdict(n) and G.denied({"tool": n}) for n in names), "4-5 %s blocks %s" % (rid, names))

# 6: allowed commands pass
ok(not any(denies(deny, c) for c in ("Bash(git status)", "Bash(git commit -m x)", "Bash(git add file)", "Bash(rm file.txt)",
                                      "Bash(python Claude/hooks/docs_lint.py)", "mcp__unreal-mcp__call_tool")),
   "6 allowed Bash and MCP calls are not denied")

# 7: allowed tool names pass, and the documented-but-disabled rules (push, delete, rm, rf) are not enforced
allowed = ("PushChanges", "DeleteAsset", "FindAssets", "SetTransform", "GetLogEntries", "BuildAll", "Transform", "FormatText")
ok(all(deny_rules.verdict(n) == "" and not G.denied({"tool": n}) for n in allowed), "7 allowed tool names pass: %s" % (allowed,))

# 8: kit_doctor lists the missing rule by id; with every rule in place it says all are in force
import kit_doctor  # noqa: E402
d = project_without("bash-git-push")
msgs = [t for s, t in kit_doctor.check(d) if "eny rules" in t]
ok(any("bash-git-push" in t for t in msgs), "8 kit_doctor names the missing rule: %s" % msgs[:1])
shutil.rmtree(d, ignore_errors=True)
ok(deny_rules.missing(TPL) == [], "8 the template itself has no missing rule")

sys.exit(1 if failed else 0)
