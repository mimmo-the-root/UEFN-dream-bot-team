"""T-812: the Stop hook. A failing fast test blocks three times then lets the session stop with a message; a passing one
clears the counter; outside the kit and the Lab it does nothing. Works on temp projects only."""
import json, os, shutil, subprocess, sys, tempfile

KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOK = os.path.join(KIT, "project-template", "Claude", "hooks", "on-stop.py")
failed = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        failed.append(m)


def put(root, rel, text):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    return p


def run(root, transcript="", session="s1", env_extra=None):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root, **(env_extra or {}))
    env.pop("UEFN_KIT_GUARDS", None)
    p = subprocess.run([sys.executable, HOOK], input=json.dumps({"session_id": session, "transcript_path": transcript}),
                       capture_output=True, text=True, env=env, timeout=120)
    return p.returncode, p.stdout.strip(), p.stderr


def counters(root):
    d = os.path.join(root, "local-evidence", "on-stop")
    return [f for f in os.listdir(d) if f.endswith(".json") and f != "model-health.json"] if os.path.isdir(d) else []


tmp = tempfile.mkdtemp()
try:
    kit = os.path.join(tmp, "kit")
    put(kit, "project-template/Claude/KIT-VERSION", "1.0.0\n")
    put(kit, "tools/fast-tests.txt", "# fast tier\ntest_thing.py: helper.py\ntest_other.py\n")
    put(kit, "tests/test_thing.py", "print('FAIL boom')\nraise SystemExit(1)\n")
    put(kit, "tests/test_other.py", "raise SystemExit(1)\n")
    edit = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "C:\\x\\helper.py"}}]}}
    tr = put(tmp, "transcript.jsonl", json.dumps(edit) + "\n")

    for n in (1, 2, 3):
        rc, out, err = run(kit, tr)
        ok(rc == 2 and "FAIL boom" in err and "test_thing.py" in err and out.splitlines()[-1].startswith("on-stop:"),
           "failing fast test: try %d gives exit 2 with the reason on stderr (rc=%s)" % (n, rc))
    ok("test_other.py" not in err, "a listed test of a file that did not change is not run")
    rc, out, err = run(kit, tr)
    msg = json.loads(out.splitlines()[-1]).get("systemMessage", "") if rc == 0 else ""
    ok(rc == 0 and "test_thing.py" in msg, "fourth try: exit 0 with a systemMessage (rc=%s)" % rc)

    rc, _, _ = run(kit, tr)
    ok(rc == 2 and len(counters(kit)) == 1, "the counter lives in the kit local-evidence folder")
    put(kit, "tests/test_thing.py", "raise SystemExit(0)\n")
    rc, out, _ = run(kit, tr)
    ok(rc == 0 and "passed" in out.splitlines()[-1] and not counters(kit), "passing test: exit 0 and the counter is cleared")

    put(kit, "tests/test_thing.py", "import time\ntime.sleep(30)\n")
    rc, _, err = run(kit, tr, "slow", {"UEFN_ONSTOP_BUDGET": "5"})
    ok(rc == 2 and "did not finish" in err, "a test over the time budget is a failure, not a hang (rc=%s)" % rc)

    # privacy_scan: a finding blocks without repeating the personal text; a finding in a git-ignored file does not
    shutil.copy(os.path.join(KIT, "tools", "privacy_scan.py"), os.path.join(kit, "tools", "privacy_scan.py"))
    leak = "C:\\" + "Users\\" + "zorro\\file\n"
    put(kit, ".gitignore", "_to_delete/\nlocal-evidence/\n")
    subprocess.run(["git", "init", "-q", kit], check=True, capture_output=True)
    put(kit, "_to_delete/old.txt", leak)
    rc, out, err = run(kit, "", "p1")
    ok(rc == 0, "a finding in an ignored file does not block (rc=%s %s)" % (rc, err))
    put(kit, "notes.txt", leak)
    rc, out, err = run(kit, "", "p2")
    ok(rc == 2 and "notes.txt:1" in err and "zorro" not in err + out, "a publishable finding blocks and the name is not repeated (rc=%s)" % rc)

    plain = os.path.join(tmp, "plain")
    put(plain, "Claude/KIT-VERSION", "1.0.0\n")  # a normal game project with the kit installed: not the Lab
    put(plain, "tests/test_thing.py", "raise SystemExit(1)\n")
    rc, out, err = run(plain, tr)
    ok(rc == 0 and out and not err and not os.path.isdir(os.path.join(plain, "local-evidence")), "outside the kit and the Lab: exit 0 at once")

    lab = os.path.join(tmp, "lab")
    put(lab, "Claude/KIT-VERSION", "1.0.0\n")
    put(lab, "Claude/LAB-PROJECT.txt", "lab\n")
    put(lab, "Claude/hooks/docs_lint.py", "print('ROADMAP.md: broken row')\nraise SystemExit(1)\n")
    put(lab, "Claude/docs/ROADMAP.md", "x\n")
    rc, _, err = run(lab, "", "l1", {"DREAM_KIT_DIR": os.path.join(tmp, "nowhere")})
    ok(rc == 2 and "broken row" in err, "in the Lab a docs_lint problem blocks (rc=%s)" % rc)

    s = json.load(open(os.path.join(KIT, "project-template", ".claude", "settings.json"), encoding="utf-8-sig"))
    hooks = [h for e in s["hooks"]["Stop"] for h in e["hooks"] if "on-stop.py" in h.get("command", "")]
    if hooks:
        ok(len(hooks) == 1 and hooks[0].get("timeout", 0) >= 130, "the hook is registered once on Stop with time for the fast tier")
    else:  # T-876: writing settings.json was refused again, the owner adds the entry
        print("SKIP BLOCKED: on-stop.py is not registered in project-template/.claude/settings.json yet")
    sys.path.insert(0, os.path.dirname(HOOK))
    import kit_sync
    entry = {"type": "command", "command": 'python "${CLAUDE_PROJECT_DIR}/Claude/hooks/on-stop.py"', "timeout": 150}
    tpl = os.path.join(tmp, "tpl")
    put(tpl, ".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [entry]}]}}))
    old = os.path.join(tmp, "old")
    put(old, ".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}))
    added = kit_sync.merge_settings(old, tpl)
    cmds = [h["command"] for e in json.load(open(os.path.join(old, ".claude", "settings.json"), encoding="utf-8"))["hooks"]["Stop"] for h in e["hooks"]]
    ok(any("on-stop.py" in c for c in cmds) and "echo mine" in cmds and added, "the managed merge adds it and keeps the owner's hooks")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("FAILED: %s" % failed if failed else "OK")
sys.exit(1 if failed else 0)
