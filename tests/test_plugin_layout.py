#!/usr/bin/env python3
"""T-1064: old UEFN projects keep the kit in <project>/Plugins/<name>/Content, with the .uefnproject in <project>."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "user-level-hooks")
TEMPLATE = os.path.join(ROOT, "project-template")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ki = load(os.path.join(HOOKS, "kit_install.py"), "kit_install_t1064")
guard = load(os.path.join(TEMPLATE, "Claude", "hooks", "uefn_guard.py"), "uefn_guard_t1064")


def make(base, name="Old_prison", plugins=None, uefnproject=True):
    proj = os.path.join(base, name)
    for p in plugins or [name]:
        os.makedirs(os.path.join(proj, "Plugins", p, "Content"))
    if uefnproject:
        open(os.path.join(proj, name + ".uefnproject"), "w").close()
    return proj


def starts(proj, name="Old_prison"):
    plugin = os.path.join(proj, "Plugins", name)
    return proj, plugin, os.path.join(plugin, "Content")


def test_guard_accepts_plugin_content_and_plugin_folder():
    with tempfile.TemporaryDirectory() as t:
        _, plugin, content = starts(make(t))
        assert guard.eligible(content), "plugin Content refused"
        assert guard.eligible(plugin), "plugin folder refused"


def test_guard_still_refuses_other_folders():
    with tempfile.TemporaryDirectory() as t:
        proj = make(t)
        deep = os.path.join(proj, "Saved", "a", "Content")
        os.makedirs(deep)
        assert not guard.eligible(deep), "any descendant must not qualify"
        _, plugin, content = starts(make(t, name="NoProj", uefnproject=False), "NoProj")
        assert not guard.eligible(content) and not guard.eligible(plugin)


def test_installer_finds_plugin_content_from_every_start():
    with tempfile.TemporaryDirectory() as t:
        proj = make(t)
        want = (proj, starts(proj)[2])
        for start in starts(proj):
            assert ki.find_uefn_root(start) == want, (start, ki.find_uefn_root(start))


def test_installer_picks_the_plugin_named_like_the_project():
    with tempfile.TemporaryDirectory() as t:
        proj = make(t, plugins=["Extra", "Old_prison"])
        assert ki.find_uefn_root(proj) == (proj, starts(proj)[2])


def test_installer_does_not_guess_between_unrelated_plugins():
    with tempfile.TemporaryDirectory() as t:
        proj = make(t, plugins=["One", "Two"])
        assert ki.find_uefn_root(proj) is None


def test_normal_layout_unchanged():
    with tempfile.TemporaryDirectory() as t:
        proj = make(t, plugins=["Tool"])
        content = os.path.join(proj, "Content")
        os.makedirs(content)
        assert ki.find_uefn_root(proj) == (proj, content)
        assert ki.find_uefn_root(content) == (proj, content)


def test_session_start_syncs_a_plugin_layout_project():
    """The real global hook, from the three folders a session can be opened in."""
    want = open(os.path.join(TEMPLATE, "Claude", "KIT-VERSION"), encoding="utf-8").read().strip()
    for i in range(3):
        home = tempfile.mkdtemp()
        try:
            prof = os.path.join(home, ".claude")
            shutil.copytree(TEMPLATE, os.path.join(prof, "kit-template"), ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(HOOKS, os.path.join(prof, "hooks"), ignore=shutil.ignore_patterns("__pycache__"))
            proj = make(home)
            content = starts(proj)[2]
            os.makedirs(os.path.join(content, "Claude", "hooks"))
            with open(os.path.join(content, "CLAUDE.md"), "w") as f:
                f.write("# mine\n")
            with open(os.path.join(content, "Claude", "KIT-VERSION"), "w") as f:
                f.write("1.0.0\n")
            env = dict(os.environ, HOME=home, USERPROFILE=home, UEFN_KIT_AUTOUPDATE="0", UEFN_KIT_NO_CONSOLE="1")
            env.pop("UEFN_KIT_TEMPLATE", None)
            env.pop("CLAUDE_PROJECT_DIR", None)
            r = subprocess.run([sys.executable, os.path.join(prof, "hooks", "kit-sync-global.py")],
                               input=json.dumps({"cwd": starts(proj)[i]}), capture_output=True, text=True, env=env, timeout=120)
            got = open(os.path.join(content, "Claude", "KIT-VERSION"), encoding="utf-8").read().strip()
            assert got == want, "start %d: version %s, output %s %s" % (i, got, r.stdout[-300:], r.stderr[-300:])
            assert not os.path.exists(os.path.join(proj, "Content")), "a second Content folder was created"
        finally:   # Windows: a file still being closed in .claude makes the delete fail; that is not what this test checks
            shutil.rmtree(home, ignore_errors=True)


def main():
    tests = [(n, fn) for n, fn in sorted(globals().items()) if n.startswith("test_") and callable(fn)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as e:
            failed += 1
            print("FAIL %s: %s" % (name, str(e)[:400]))
    print("plugin_layout: %d/%d passed" % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
