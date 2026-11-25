"""brain_brief.py: the second brain hooks (session start brief, check after a wiki edit). Off and silent while the vault path is the placeholder."""
import json, os, shutil, subprocess, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = os.path.join(root, "project-template", "Claude", "hooks", "brain_brief.py")
U = os.path.join(root, "project-template", "Claude", "hooks", "brain_upkeep.py")
SK = os.path.join(root, "user-level-skills", "second-brain-query")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
home, vault = tempfile.mkdtemp(), tempfile.mkdtemp()
try:
    shutil.copytree(SK, os.path.join(home, "skills", "second-brain-query"))
    # Also copy brain_upkeep.py to the skills location it expects
    hooks_dir = os.path.join(home, "project-template", "Claude", "hooks")
    os.makedirs(hooks_dir, exist_ok=True)
    shutil.copy2(U, os.path.join(hooks_dir, "brain_upkeep.py"))

    def run(mode, stdin="", **env):
        e = dict(os.environ, UEFN_HOME=home); e.pop("SECOND_BRAIN", None); e.update(env)
        return subprocess.run([sys.executable, B, mode], input=stdin, capture_output=True, text=True, env=e)

    def run_upkeep(mode, **env):
        e = dict(os.environ, UEFN_HOME=home); e.pop("SECOND_BRAIN", None); e.update(env)
        return subprocess.run([sys.executable, U, mode], capture_output=True, text=True, env=e)

    def w(rel, txt):
        p = os.path.join(vault, *rel.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(txt)
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `<SECOND_BRAIN_PATH>`\n")
    r = run("start"); ok(r.returncode == 0 and r.stdout == "", "the placeholder keeps the second brain off and silent")
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `%s`\n" % vault)
    w("raw/memex.md", "The essential feature is the association of ideas.\n")
    w("wiki/hot.md", "# Hot\n- working on the round timer\n")
    r = run("start")
    ok(r.returncode == 0 and "Second brain is on" in r.stdout and "round timer" in r.stdout and "1 pending" in r.stdout, "start prints the read order, hot.md and the pending ingest")
    w("wiki/mechanics/a.md", '---\ncreated: 2026-01-01\n---\n> "association of ideas" - raw/memex.md\n')
    page = os.path.join(vault, "wiki", "mechanics", "a.md")
    r = run("after-edit", json.dumps({"tool_input": {"file_path": page}})); ok(r.returncode == 0, "a page with a true quote and no broken link passes")
    w("wiki/mechanics/a.md", '---\ncreated: 2026-01-01\n---\n> "Bush invented hypertext in 1941" - raw/memex.md\nsee [[missing-page]]\n')
    r = run("after-edit", json.dumps({"tool_input": {"file_path": page}}))
    ok(r.returncode == 2 and "QUOTE NOT IN SOURCE" in r.stderr and "missing-page" in r.stderr, "a false quote and a broken link come back to Claude (exit 2)")
    r = run("after-edit", json.dumps({"tool_input": {"file_path": os.path.join(home, "other.md")}})); ok(r.returncode == 0, "an edit outside the vault wiki is ignored")
    r = run("after-edit", "not json"); ok(r.returncode == 0, "bad input never blocks")
    r = run("start", SECOND_BRAIN=os.path.join(home, "nowhere")); ok(r.returncode == 0 and r.stdout == "", "a path that is not a folder is treated as off")

    # T-209: the HOT cache is injected at every turn, even while the vault is off
    proj = tempfile.mkdtemp()
    os.makedirs(os.path.join(proj, "Claude", "plan"))
    hot = os.path.join(proj, "Claude", "plan", "HOT.md")
    open(hot, "w", encoding="utf-8").write("\n".join("cached line %d" % n for n in range(60)) + "\n")
    e = dict(os.environ, UEFN_HOME=home, CLAUDE_PROJECT_DIR=proj); e.pop("SECOND_BRAIN", None)
    r = subprocess.run([sys.executable, B, "turn"], capture_output=True, text=True, env=e)
    ok(r.returncode == 0 and "--- plan/HOT.md" in r.stdout, "turn prints the HOT cache with the vault off")
    ok(len(r.stdout.splitlines()) <= 40, "turn prints at most 40 lines")
    ok("cached line 38" in r.stdout and "cached line 39" not in r.stdout, "turn truncates the cache to 39 lines plus the header")
    os.remove(hot)
    r = subprocess.run([sys.executable, B, "turn"], capture_output=True, text=True, env=e)
    ok(r.returncode == 0 and r.stdout == "", "turn is silent when the cache is absent")
    shutil.rmtree(proj, ignore_errors=True)

    # Test brain_upkeep.py free mode
    r = run_upkeep("free", SECOND_BRAIN=vault)
    ok(r.returncode == 0, "brain_upkeep free mode returns 0")
    upkeep_dir = os.path.join(vault, "output", "upkeep")
    today = os.path.join(upkeep_dir, __import__("datetime").date.today().isoformat() + ".md")
    ok(os.path.isfile(today), "free check creates YYYY-MM-DD.md in output/upkeep")

    # Test brain_upkeep.py check-due mode
    r = run_upkeep("check-due", SECOND_BRAIN=vault)
    ok(r.returncode == 0 and "due=" in r.stdout, "check-due prints due status")

    # Test brain_upkeep.py maybe-start mode (should not start when inbox doesn't exist)
    r = run_upkeep("maybe-start", SECOND_BRAIN=vault)
    ok(r.returncode == 0, "maybe-start returns 0")

finally:
    shutil.rmtree(home, ignore_errors=True); shutil.rmtree(vault, ignore_errors=True)
print("brain brief tests OK")
