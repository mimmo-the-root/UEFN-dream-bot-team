"""path_guard.py (T-817): temp roots only, nothing real is touched. Allowed and refused writes, redirects and copies in Bash, the
duplicate-in-projects-folder message, fail-open on bad input, and speed under 50 ms per verdict."""
import json, os, subprocess, sys, tempfile, time
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks")
G = os.path.join(H, "path_guard.py")
sys.path.insert(0, H)
import path_guard as pg
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

base = tempfile.mkdtemp()
projects = os.path.join(base, "projects")
lab = os.path.join(projects, "my_lab"); content = os.path.join(lab, "Content")
kit = os.path.join(base, "kitrepo"); vault = os.path.join(base, "vault"); home = os.path.join(base, "home")
downloads = os.path.join(base, "Downloads"); other = os.path.join(base, "elsewhere")
for d in (os.path.join(content, ".claude"), os.path.join(content, "Claude", "config"), kit, vault, projects, downloads, other,
          os.path.join(home, ".claude", "kit-rules")):
    os.makedirs(d, exist_ok=True)
json.dump({"permissions": {"additionalDirectories": [kit]}}, open(os.path.join(content, ".claude", "settings.json"), "w"))
cfgp = os.path.join(base, "roots.json")
json.dump({"roots": ["{project_root}", "{project}", "{additional}", "{vault}"], "projects_folder": projects,
           "home_allow": ["CLAUDE.md", "kit-rules"]}, open(cfgp, "w"))
ENV = {"KIT_PATH_ROOTS": cfgp, "CLAUDE_PROJECT_DIR": content, "SECOND_BRAIN": vault, "USERPROFILE": home, "HOME": home}
os.environ.update(ENV)
V = lambda tool, ti: pg.verdict(tool, ti, cwd=content, project=content)
bash = lambda c: V("Bash", {"command": c})
q = lambda p: p.replace("\\", "/")

ok(V("Write", {"file_path": os.path.join(content, "Claude", "docs", "x.md")}) == "", "a normal kit edit inside the project is allowed")
ok(V("Edit", {"file_path": os.path.join(kit, "tools", "x.py")}) == "", "the kit repo (additionalDirectories) is allowed")
ok(V("Write", {"file_path": os.path.join(vault, "wiki", "p.md")}) == "", "the second brain vault is allowed")
ok(V("Write", {"file_path": os.path.join(home, ".claude", "kit-rules", "01.md")}) == "", "a kit-managed file in ~/.claude is allowed")
ok(V("Write", {"file_path": os.path.join(lab, "Plugins", "p.txt")}) == "", "the UEFN project folder around Content is allowed")
ok(V("Write", {"file_path": "Claude/docs/rel.md"}) == "", "a relative path resolves against the cwd and is allowed")
ok("outside the allowed" in V("Write", {"file_path": os.path.join(other, "a.txt")}), "a write outside every root is refused")
ok("outside the allowed" in V("Write", {"file_path": os.path.join(downloads, "a.txt")}), "a write to Downloads is refused")
ok(V("Write", {"file_path": os.path.join(home, ".claude", "other-thing", "a")}) != "", "an unlisted name under ~/.claude is refused")
ok(V("Edit", {"file_path": os.path.join(content, "..", "..", "elsewhere2", "a")}) != "", "a .. path that leaves the project is refused")
d = V("Write", {"file_path": os.path.join(projects, "my_lab_copy", "Content", "a.uasset")})
ok("new folder inside the UEFN projects folder" in d and "copy of my_lab" in d, "a copy of the project in the projects folder is refused with its own message")
ok("new folder inside the UEFN projects folder" in V("Write", {"file_path": os.path.join(projects, "brand_new", "a")}), "any other new folder in the projects folder is refused")
ok(V("Read", {"file_path": os.path.join(other, "a")}) == "" and V("Glob", {"pattern": "x"}) == "", "other tools are not judged")

ok(bash("echo hi > %s" % q(os.path.join(downloads, "o.txt"))) != "", "a redirect to Downloads is refused")
ok(bash("echo hi >> '%s'" % q(os.path.join(downloads, "o.txt"))) != "", "an append to a quoted path outside is refused")
ok(bash("python x.py 2> %s" % q(os.path.join(other, "e.log"))) != "", "a 2> redirect outside is refused")
ok(bash("echo hi > %s/ok.txt" % q(content)) == "", "a redirect inside the project is allowed")
ok(bash("make 2>&1 | tail -3") == "" and bash("echo a > /dev/null 2>&1") == "", "2>&1 and /dev/null are not file targets")
ok(bash("echo 'a > b' && echo done") == "", "a > inside quotes is text, not a redirect")
ok(bash("python - <<'E'\nx = 1 > 0\nprint(x) > %s\nE" % q(os.path.join(other, "z"))) == "", "a heredoc body is not parsed")
ok(bash("cp a.txt %s" % q(os.path.join(downloads, "a.txt"))) != "", "cp to Downloads is refused")
ok(bash("cp -r a b") == "" and bash("mv a.txt %s/b.txt" % q(kit)) == "", "cp and mv inside the roots are allowed")
ok(bash("cp -r %s %s" % (q(lab), q(os.path.join(projects, "my_lab_backup")))) != "", "a duplicate of the project folder is refused")
ok(bash("cp -t %s a b" % q(other)) != "", "cp -t DIR outside is refused")
ok(bash("copy a.txt %s" % q(os.path.join(other, "a.txt"))) != "" and bash("xcopy a %s /E /I" % q(other)) != "", "copy and xcopy (with /E flags) outside are refused")
ok(bash("robocopy src %s /MIR" % q(other)) != "", "robocopy destination outside is refused")
ok(bash("cd %s && echo x > f.txt" % q(other)) != "", "cd outside then a relative redirect is refused")
ok(bash("cd %s && echo x > f.txt" % q(kit)) == "", "cd to the kit then a relative redirect is allowed")
ok(bash("echo x | tee %s" % q(os.path.join(other, "t"))) != "", "tee outside is refused")
ok(bash("curl -o %s http://x/y" % q(os.path.join(downloads, "y"))) != "" and bash("wget -O %s http://x/y" % q(os.path.join(downloads, "y"))) != "", "curl -o and wget -O outside are refused")
ok(bash("git clone https://x/y.git %s" % q(os.path.join(projects, "clone_of_lab"))) != "", "git clone into the projects folder is refused")
ok(bash("Copy-Item a.txt -Destination %s" % q(other)) != "" and bash("echo x | Out-File %s" % q(os.path.join(other, "o"))) != "", "PowerShell Copy-Item and Out-File outside are refused")
ok(bash("echo x > $UNKNOWN/f") == "" and bash("echo x > $(pwd)/f") == "", "a target built from a variable cannot be seen and is allowed (best effort)")
ok(bash("ls -la && git status") == "" and bash("") == "", "commands with no write target pass")
ok(bash("echo x > ~/.claude/kit-rules/n.md") == "" and bash("echo x > ~/Downloads/n.md") != "", "~ expands to the home folder")
if os.name == "nt":
    ok(bash("echo x > /tmp/n.txt") != "", "/tmp (the Windows Temp) is refused")
    ok(bash("echo x > /c/zz_not_a_root/n.txt") != "", "a git-bash /c/... path is converted and refused")

# kit_doctor support: missing()
ok(pg.missing(content) != "" and "not in .claude/settings.json" in pg.missing(content), "missing() says when the hook is not registered")
json.dump({"hooks": {"PreToolUse": [{"hooks": [{"command": 'python "${CLAUDE_PROJECT_DIR}/Claude/hooks/path_guard.py"'}]}]}}, open(os.path.join(content, ".claude", "settings.json"), "w"))
ok(pg.missing(content) == "", "missing() is empty when the hook is registered and the roots file works")
tpl = os.path.join(H, "..", "..", ".claude", "settings.json")
ok(any("path_guard.py" in h["command"] for e in json.load(open(tpl))["hooks"]["PreToolUse"] for h in e["hooks"]), "the shipped settings template registers path_guard.py")
tcfg = json.load(open(os.path.join(H, "..", "config", "path-roots.json")))
ok(tcfg["roots"] and "{additional}" in tcfg["roots"] and "{vault}" in tcfg["roots"], "the shipped roots file lists the roots (no hard-coded machine path)")
ok(not any(":" in r or r.startswith("/") for r in tcfg["roots"]), "the shipped roots are tokens only")

# fail open
os.environ["KIT_PATH_ROOTS"] = os.path.join(base, "missing.json")
ok(V("Write", {"file_path": os.path.join(other, "a")}) == "", "a missing config allows (fail open)")
open(cfgp + ".bad", "w").write("{not json"); os.environ["KIT_PATH_ROOTS"] = cfgp + ".bad"
ok(V("Write", {"file_path": os.path.join(other, "a")}) == "", "a broken config allows (fail open)")
os.environ["KIT_PATH_ROOTS"] = cfgp

# the real hook process: exit codes, stderr, switch, bad input
def run(payload, env=None, raw=None):
    e = dict(os.environ); e.update(env or {})
    t = time.perf_counter()
    r = subprocess.run([sys.executable, G], input=raw if raw is not None else json.dumps(payload), capture_output=True, text=True, env=e, cwd=content)
    return r.returncode, r.stderr, (time.perf_counter() - t) * 1000
rc, err, ms_proc = run({"tool_name": "Write", "tool_input": {"file_path": os.path.join(downloads, "a.txt")}, "cwd": content})
ok(rc == 2 and "Refused by the kit" in err and "Do not work around" in err, "the hook exits 2 with a clear message on stderr")
rc, err, _ = run({"tool_name": "Bash", "tool_input": {"command": "echo x > %s" % q(os.path.join(downloads, "a"))}, "cwd": content})
ok(rc == 2, "the hook exits 2 for a Bash redirect to Downloads")
rc, err, _ = run({"tool_name": "Edit", "tool_input": {"file_path": os.path.join(content, "Claude", "a.md")}, "cwd": content})
ok(rc == 0 and err == "", "the hook exits 0 for a normal kit edit")
rc, err, _ = run({"tool_name": "Write", "tool_input": {"file_path": os.path.join(downloads, "a")}}, env={"UEFN_KIT_PATH_GUARD": "0"})
ok(rc == 0, "UEFN_KIT_PATH_GUARD=0 switches it off")
rc, err, _ = run({"tool_name": "Write", "tool_input": {"file_path": os.path.join(downloads, "a")}}, env={"UEFN_KIT_GUARDS": "0"})
ok(rc == 0, "UEFN_KIT_GUARDS=0 switches it off")
rc, err, _ = run(None, raw="not json"); ok(rc == 0, "bad input never blocks")
rc, err, _ = run(None, raw=""); ok(rc == 0, "empty input never blocks")

# speed: the verdict itself (in-process) must stay under 50 ms; the process time is printed for information
cmd = "cd %s && cp -r a b && echo x > out.txt 2>&1 | tee log.txt" % q(content)
for args in (("Write", {"file_path": os.path.join(content, "Claude", "a.md")}), ("Bash", {"command": cmd})):
    t = time.perf_counter()
    for _ in range(20):
        V(*args)
    ms = (time.perf_counter() - t) * 1000 / 20
    ok(ms < 50, "verdict for %s takes %.2f ms (limit 50)" % (args[0], ms))
print("INFO whole hook process (python start included, about 45 ms of it is Python itself): %.0f ms" % ms_proc)
print("path guard tests OK")
