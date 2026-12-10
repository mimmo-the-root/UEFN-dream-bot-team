#!/usr/bin/env python3
"""T-725 (v1.124.70): the kit acts only on UEFN projects."""
import importlib.util
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path, name, stub_exit=False):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    if stub_exit:
        orig = sys.exit
        sys.exit = lambda *a: None
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.exit = orig
    else:
        spec.loader.exec_module(mod)
    return mod


GLOBAL_HOOK = os.path.join(ROOT, "user-level-hooks", "kit-sync-global.py")
KSYNC = os.path.join(ROOT, "project-template", "Claude", "hooks", "kit_sync.py")

def load_hook(path, name):
    """The global hook ends with a line that RUNS main() (it reads stdin: it blocks on a real console and syncs real projects).
    Like test_kit_autoupdate, take only the code before that line."""
    import types
    text = open(path, encoding="utf-8").read().split("try:\n    sys.exit(main())")[0]
    mod = types.ModuleType(name)
    mod.__file__ = path
    exec(compile(text, path, "exec"), mod.__dict__)
    return mod


ghook = load_hook(GLOBAL_HOOK, "kit_sync_global_t725")
ks = load(KSYNC, "kit_sync_t725")


def test_non_uefn_folder_refused():
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "foreign")
        os.makedirs(proj)
        os.makedirs(os.path.join(proj, "Claude", "hooks"))
        with open(os.path.join(proj, "CLAUDE.md"), "w") as f:
            f.write("# test\n")
        with open(os.path.join(proj, "Claude", "hooks", "kit_sync.py"), "w") as f:
            f.write("# test\n")
        with open(os.path.join(proj, "Claude", "KIT-VERSION"), "w") as f:
            f.write("0.0.1\n")
        assert ghook.is_uefn_project(proj) is False
        assert ghook.has_marker(proj) is False
        assert ghook.eligible_for_sync(proj) is False


def test_map_layout_eligible():
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "MyMap")
        content = os.path.join(proj, "Content")
        os.makedirs(content)
        open(os.path.join(proj, "MyMap.uefnproject"), "w").close()
        os.makedirs(os.path.join(content, "Claude", "hooks"))
        with open(os.path.join(content, "CLAUDE.md"), "w") as f:
            f.write("# test\n")
        assert ghook.is_uefn_project(content) is True
        assert ks.eligible_for_sync(content) is True


def test_marker_allows_non_uefn():
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "marked")
        os.makedirs(os.path.join(proj, "Claude"))
        with open(os.path.join(proj, "CLAUDE.md"), "w") as f:
            f.write("# test\n")
        with open(os.path.join(proj, "Claude", "KIT-UEFN-PROJECT"), "w") as f:
            f.write("marker\n")
        assert ghook.is_uefn_project(proj) is False
        assert ghook.has_marker(proj) is True
        assert ghook.eligible_for_sync(proj) is True


def test_direct_sync_refuses_non_uefn():
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "foreign")
        os.makedirs(proj)
        os.makedirs(os.path.join(proj, "Claude", "hooks"))
        with open(os.path.join(proj, "CLAUDE.md"), "w") as f:
            f.write("# test\n")
        os.environ["CLAUDE_PROJECT_DIR"] = proj
        old = os.environ.get("UEFN_KIT_AUTOUPDATE")
        os.environ["UEFN_KIT_AUTOUPDATE"] = "0"
        try:
            rc = ks.main([proj])
        finally:
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
            if old is None:
                os.environ.pop("UEFN_KIT_AUTOUPDATE", None)
            else:
                os.environ["UEFN_KIT_AUTOUPDATE"] = old
        assert rc == 1


def main():
    tests = [(n, fn) for n, fn in sorted(globals().items()) if n.startswith("test_") and callable(fn)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as e:
            failed.append(name)
            print("FAIL %s: %s" % (name, e))
    print("kit_uefn_only: %d/%d passed" % (len(tests) - len(failed), len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())