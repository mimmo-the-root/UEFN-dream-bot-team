"""T-878: the kit update adds the kit's protection deny rules to a project. Deny only, nothing of the user's is removed or
reordered, settings.json is backed up first, a rule the user removed is not added again, the user is told. New installs get
the same rules. Temp projects and a temp user profile only: nothing real is touched."""
import glob, json, os, shutil, subprocess, sys, tempfile

KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TPL = os.path.join(KIT, "project-template")
HOOKS = os.path.join(TPL, "Claude", "hooks")
sys.path.insert(0, HOOKS)
sys.path.insert(0, os.path.join(KIT, "user-level-hooks"))
import kit_sync as ks  # noqa: E402
import kit_install as ki  # noqa: E402

RULE = "Edit(tests/acceptance/**)"
failed = []


def ok(c, m):
    print((("PASS " if c else "FAIL ") + m).encode("ascii", "replace").decode("ascii"))
    if not c:
        failed.append(m)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else json.dumps(data, indent=2).encode("utf-8"))


def read(path):
    with open(path, "rb") as f:
        return f.read()


def settings_of(proj):
    return os.path.join(proj, ".claude", "settings.json")


def perms(proj):
    return json.loads(read(settings_of(proj)).decode("utf-8-sig"))["permissions"]


def backups(proj):
    return glob.glob(os.path.join(proj, "Claude", "logs", "kit-backup", "*", ".claude", "settings.json"))


MINE = {"permissions": {"allow": ["Bash(ls)"], "ask": ["Bash(curl *)"], "deny": ["Bash(zzz)", "Bash(aaa)"]},
        "hooks": {}, "model": "x"}

root = tempfile.mkdtemp()
try:
    def project(name, settings=MINE):
        p = os.path.join(root, name)
        os.makedirs(os.path.join(p, "Claude"))
        if settings is not None:
            write(settings_of(p), settings)
        return p

    def template(name, rules):
        t = os.path.join(root, name)
        write(os.path.join(t, "Claude", "config", "protection-rules.json"), rules)
        return t

    # the list the kit ships: this one rule, nothing else from the template's own deny rules
    shipped = json.loads(read(os.path.join(TPL, "Claude", "config", "protection-rules.json")))
    ok(shipped["deny"] == [RULE], "the kit list holds exactly the acceptance-tests rule: %s" % shipped.get("deny"))

    # 1. adds the missing rule at the end; nothing else changes; backup first
    p = project("p1")
    before = read(settings_of(p))
    added = ks.add_protection_rules(p, TPL)
    ok(added == [RULE], "1 reports what it added: %s" % added)
    ok(perms(p)["deny"] == ["Bash(zzz)", "Bash(aaa)", RULE], "1 user entries kept in order, rule appended")
    ok(perms(p)["allow"] == ["Bash(ls)"] and perms(p)["ask"] == ["Bash(curl *)"], "1 allow and ask untouched")
    ok(json.loads(read(settings_of(p)))["model"] == "x", "1 other keys untouched")
    ok(len(backups(p)) == 1 and read(backups(p)[0]) == before, "1 settings.json backed up before the change")

    # 2. second run: nothing to do, file not rewritten
    b = read(settings_of(p))
    ok(ks.add_protection_rules(p, TPL) == [] and read(settings_of(p)) == b and len(backups(p)) == 1, "2 idempotent")

    # 3. the user removes the rule: it stays removed
    s = json.loads(read(settings_of(p)))
    s["permissions"]["deny"].remove(RULE)
    write(settings_of(p), s)
    ok(ks.add_protection_rules(p, TPL) == [] and RULE not in perms(p)["deny"], "3 a removed rule is not added again")

    # 4. a rule that is added to the list later still arrives, the removed one does not come back
    two = template("tpl2", {"deny": [RULE, "Edit(other/**)"]})
    ok(ks.add_protection_rules(p, two) == ["Edit(other/**)"] and RULE not in perms(p)["deny"], "4 only the new rule arrives")

    # 5. the user already had the rule: nothing added; after they remove it, it is not added
    p = project("p5", {"permissions": {"deny": [RULE]}})
    b = read(settings_of(p))
    ok(ks.add_protection_rules(p, TPL) == [] and read(settings_of(p)) == b, "5 already present: file untouched")
    write(settings_of(p), {"permissions": {"deny": []}})
    ok(ks.add_protection_rules(p, TPL) == [] and perms(p)["deny"] == [], "5 removed own rule is not added")

    # 6. the list can never widen permissions: only "deny" strings are read
    bad = template("tpl3", {"allow": ["Bash(*)"], "ask": ["Bash(*)"], "additionalDirectories": ["/"], "deny": [RULE, 5, "", RULE]})
    p = project("p6")
    ok(ks.add_protection_rules(p, bad) == [RULE], "6 only non-empty deny strings, once")
    ok(perms(p)["allow"] == ["Bash(ls)"] and perms(p)["ask"] == ["Bash(curl *)"] and "additionalDirectories" not in perms(p),
       "6 allow, ask and folders never written")

    # 7. unreadable or unexpected files are left byte for byte alone
    for name, data in (("p7a", b"{ not json"), ("p7b", b'{"permissions": {"deny": "x"}}'), ("p7c", b'{"permissions": []}'),
                       ("p7d", b"[]")):
        p = project(name, data)
        ok(ks.add_protection_rules(p, TPL) == [] and read(settings_of(p)) == data, "7 %s left alone" % name)
    p = project("p7e", None)
    ok(ks.add_protection_rules(p, TPL) == [] and not os.path.exists(settings_of(p)), "7 no settings.json: none created")
    p = project("p7f")
    write(os.path.join(p, ks.PROTECTION_STATE), b"{ broken")
    b = read(settings_of(p))
    ok(ks.add_protection_rules(p, TPL) == [] and read(settings_of(p)) == b,
       "7 broken memory file: nothing added (a removed rule could come back)")

    # 8. no permissions yet; BOM and CRLF are kept
    p = project("p8", b'\xef\xbb\xbf{\r\n  "hooks": {}\r\n}\r\n')
    ks.add_protection_rules(p, TPL)
    raw = read(settings_of(p))
    ok(perms(p) == {"deny": [RULE]}, "8 only a deny list is created")
    ok(raw.startswith(b"\xef\xbb\xbf") and raw.count(b"\r\n") == raw.count(b"\n"), "8 BOM and CRLF kept")

    # 9. the session-start summary names the rule, once, also when a one-shot run added it first
    home = os.path.join(root, "home")
    os.makedirs(home)

    def session(proj, headless=False):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
        env.update(HOME=home, USERPROFILE=home, UEFN_HOME=home, DREAM_HOME=home, CLAUDE_PROJECT_DIR=proj,
                   UEFN_KIT_TEMPLATE=TPL, UEFN_KIT_AUTOUPDATE="0", UEFN_KIT_NO_CONSOLE="1",
                   UEFN_KIT_HEADLESS="1" if headless else "0", PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, os.path.join(HOOKS, "kit_sync.py")], env=env, capture_output=True,
                           encoding="utf-8", timeout=120)
        return json.loads(r.stdout)["systemMessage"] if r.stdout.strip() else ""

    for name, first_headless in (("p9a", False), ("p9b", True)):
        p = project(name)
        write(os.path.join(p, "Claude", "KIT-UEFN-PROJECT"), b"x\n")
        if first_headless:
            ok(session(p, headless=True) == "" and RULE in perms(p)["deny"], "9 a one-shot run adds it silently")
        msg = session(p)
        ok(RULE in msg and "permissions.deny" in msg, "9 %s summary names the rule: %s" % (name, msg[:300]))
        ok(RULE not in session(p), "9 %s said once" % name)

    # 10. a new install gets the same rules
    game = os.path.join(root, "NewMap")
    content = os.path.join(game, "Content")
    os.makedirs(content)
    ki.apply(content, TPL)
    ok(RULE in perms(content)["deny"], "10 new install has the rule")
    ok(os.path.isfile(os.path.join(content, ks.PROTECTION_STATE)), "10 new install remembers it")
finally:
    shutil.rmtree(root, ignore_errors=True)

sys.exit(1 if failed else 0)
