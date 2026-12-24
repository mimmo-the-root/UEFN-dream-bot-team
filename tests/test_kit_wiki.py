"""The kit wiki for the second brain (second-brain-template/wiki/kit) is exactly what the manual produces, passes the vault's own free checks, and is rebuilt by the release step."""
import json, os, shutil, subprocess, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = os.path.join(root, "tools", "build_kit_wiki.py")
V = os.path.join(root, "user-level-skills", "second-brain-query", "scripts", "vault_check.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
r = subprocess.run([sys.executable, B, "--check"], cwd=root, capture_output=True, text=True)
ok(r.returncode == 0, "the kit wiki is up to date with the manual (run tools/build_kit_wiki.py if not): " + r.stdout.strip()[:200])
d = tempfile.mkdtemp()
try:
    shutil.copytree(os.path.join(root, "second-brain-template", "wiki", "kit"), os.path.join(d, "wiki", "kit"))
    open(os.path.join(d, "wiki", "index.md"), "w").write("# Wiki index\n- [[kit/wiki-index|Kit]]\n")
    os.makedirs(os.path.join(d, "raw"))
    out = subprocess.run([sys.executable, V, "links", "--vault", d], capture_output=True, text=True).stdout
    ok("0 broken link" in out, "no broken link in the kit wiki: " + out.strip()[:200])
    out = subprocess.run([sys.executable, V, "stats", "--vault", d], capture_output=True, text=True).stdout
    ok("missing created/sources fields: 0" in out and "without a Sources section: 0" in out, "every kit page has its fields and a Sources section")
    ok("how-the-kit-thinks.md" in os.listdir(os.path.join(d, "wiki", "kit")), "the page that explains the kit is there")

    repo = os.path.join(d, "repo")
    os.makedirs(repo)
    for rel in ("tools", "i18n/en", "docs/manual", "second-brain-template/wiki/kit"):
        shutil.copytree(os.path.join(root, *rel.split("/")), os.path.join(repo, *rel.split("/")))
    os.makedirs(os.path.join(repo, "project-template", "Claude"))
    shutil.copy2(os.path.join(root, "project-template", "Claude", "KIT-VERSION"),
                 os.path.join(repo, "project-template", "Claude", "KIT-VERSION"))
    page = os.path.join(repo, "second-brain-template", "wiki", "kit", "how-the-kit-thinks.md")
    os.remove(page)

    lab = os.path.join(d, "lab")
    os.makedirs(os.path.join(lab, ".claude"))
    os.makedirs(os.path.join(lab, "docs"))
    os.makedirs(os.path.join(lab, "plan"))
    settings = os.path.join(lab, ".claude", "settings.json")
    open(settings, "w").write('{"permissions": {"deny": []}}\n')
    open(os.path.join(lab, "docs", "ROADMAP.md"), "w").write(
        "| ID | Task | Status | Acceptance | Prio | Release | Kind | Source |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| T-001 | old | Done | acc | P1 | P0-R1 | feature | src |\n"
        "| T-002 | new | To do | acc | P1 | P0-R2 | feature | src |\n")
    vault = os.path.join(d, "vault")
    os.makedirs(vault)
    home = os.path.join(d, "home")
    os.makedirs(home)
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `%s`\n" % vault)
    env = dict(os.environ, UEFN_HOME=home)
    env.pop("SECOND_BRAIN", None)
    env["UEFN_KIT_NO_CONSOLE"] = "1"
    cmd = [sys.executable, os.path.join(repo, "tools", "orchestrate.py"), "--lab", lab,
           "--repo", repo, "--integrate-cmd", ""]

    p = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, env=env)
    ok(p.returncode == 0, "release step on a temp copy exits 0: " + (p.stderr or p.stdout).strip()[:200])
    ok("RELEASE P0-R1 READY" in p.stdout and "kit wiki: rebuilt" in p.stdout, "the READY release ran the wiki rebuild")
    ok(os.path.isfile(page), "the release step rebuilt the wiki page deleted from the temp copy")
    chk = subprocess.run([sys.executable, os.path.join(repo, "tools", "build_kit_wiki.py"), "--check"],
                         cwd=repo, capture_output=True, text=True)
    ok(chk.returncode == 0, "the temp copy's wiki now matches its manual: " + chk.stdout.strip()[:200])
    rule = "Edit(%s/raw/**)" % vault.replace("\\", "/")
    deny = json.load(open(settings, encoding="utf-8"))["permissions"]["deny"]
    ok(rule in deny, "a vault path set writes an Edit deny rule for its raw folder")

    p2 = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, env=env)
    ok(p2.returncode == 0 and json.load(open(settings, encoding="utf-8"))["permissions"]["deny"] == deny,
       "a second release step is idempotent")
finally:
    shutil.rmtree(d, ignore_errors=True)
print("kit wiki tests OK")
