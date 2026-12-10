#!/usr/bin/env python3
"""T-158: kit-sync copies only from a clean, exactly tagged kit tree and prints that tag."""
import importlib.util
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(ROOT, "project-template", "Claude", "hooks", "kit_sync.py")
SPEC = importlib.util.spec_from_file_location("kit_sync_stable", SYNC)
ks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ks)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)


def write(path, text="1.99.9\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def make_repo(root, tag=None, dirty=False):
    repo = os.path.join(root, "kit")
    os.makedirs(repo)
    assert git(repo, "init", "-q").returncode == 0
    write(os.path.join(repo, "project-template", "Claude", "KIT-VERSION"))
    assert git(repo, "add", ".").returncode == 0
    commit = ["-c", "user.name=Tester", "-c", "user.email=test@localhost", "commit", "-qm", "stable base"]
    assert git(repo, *commit).returncode == 0
    if tag:
        assert git(repo, "tag", tag).returncode == 0
    if dirty:
        write(os.path.join(repo, "project-template", "Claude", "hooks", "local-change.py"), "x = 1\n")
    return repo


def clean_env():
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    env.pop("UEFN_KIT_REQUIRE_STABLE", None)
    env.pop("UEFN_KIT_REPO", None)
    return env


def test_clean_tagged_repo_has_tag():
    with tempfile.TemporaryDirectory() as root:
        tag, error = ks.stable_tag(make_repo(root, "v9.9.9"))
        assert (tag, error) == ("v9.9.9", ""), (tag, error)


def test_untagged_tree_is_refused():
    with tempfile.TemporaryDirectory() as root:
        tag, error = ks.stable_tag(make_repo(root))
        assert tag == "" and "untagged" in error, (tag, error)


def test_dirty_tree_is_refused_even_when_tagged():
    with tempfile.TemporaryDirectory() as root:
        tag, error = ks.stable_tag(make_repo(root, "v9.9.9", dirty=True))
        assert tag == "" and "dirty" in error, (tag, error)


def test_cli_refuses_untagged_tree_before_copying():
    with tempfile.TemporaryDirectory() as root:
        repo = make_repo(root)
        project = os.path.join(root, "project")
        os.makedirs(project)
        # v1.124.70: fake projects need a .uefnproject file for the sync guard
        open(os.path.join(project, "project.uefnproject"), "w").close()
        env = clean_env()
        proc = subprocess.run([sys.executable, SYNC, project, "--require-stable", "--kit-repo", repo],
                              capture_output=True, text=True, env=env)
        assert proc.returncode == 2, (proc.returncode, proc.stdout, proc.stderr)
        assert "refusing to copy" in proc.stderr and "untagged" in proc.stderr, proc.stderr
        assert not os.path.isfile(os.path.join(project, "Claude", "KIT-VERSION"))


def test_cli_prints_tag_and_copies_from_clean_tagged_tree():
    with tempfile.TemporaryDirectory() as root:
        repo = make_repo(root, "v9.9.9")
        project = os.path.join(root, "project")
        os.makedirs(project)
        # v1.124.70: fake projects need a .uefnproject file for the sync guard
        open(os.path.join(project, "project.uefnproject"), "w").close()
        env = clean_env()
        proc = subprocess.run([sys.executable, SYNC, project, "--require-stable", "--kit-repo", repo],
                              capture_output=True, text=True, env=env)
        assert proc.returncode == 0, (proc.stdout, proc.stderr)
        assert "copying from stable tag v9.9.9" in proc.stdout, proc.stdout
        assert os.path.isfile(os.path.join(project, "Claude", "KIT-VERSION"))


def main():
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_") and callable(fn)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as exc:  # noqa: BLE001
            failed.append(name)
            print("FAIL %s: %s" % (name, exc))
    print("kit_sync_stable: %d/%d cases passed" % (len(tests) - len(failed), len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
