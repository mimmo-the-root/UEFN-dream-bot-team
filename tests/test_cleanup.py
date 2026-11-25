"""tools/cleanup.py on a temporary repo: merged branches and worktrees go, unmerged and dirty ones stay."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "cleanup.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def git(repo, *a):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True)
    assert p.returncode == 0, (a, p.stderr)
    return p.stdout.strip()


def run(repo, *extra):
    return subprocess.run([sys.executable, TOOL, "--repo", repo, "--target", "main", "--json"] + list(extra), capture_output=True, text=True)


base = tempfile.mkdtemp(prefix="test-cleanup-")
try:
    repo = os.path.join(base, "repo")
    os.makedirs(repo)
    subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
    open(os.path.join(repo, "a.txt"), "w").write("a\n")
    git(repo, "add", "-A"); git(repo, "commit", "-q", "-m", "init")
    git(repo, "branch", "r1/pkg-1")                       # merged (same commit as main)
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "2"), "-b", "r1/pkg-2")
    open(os.path.join(repo, ".par", "2", "b.txt"), "w").write("b\n")
    git(os.path.join(repo, ".par", "2"), "add", "-A"); git(os.path.join(repo, ".par", "2"), "commit", "-q", "-m", "work")  # unmerged
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "3"), "-b", "r1/pkg-3")  # merged worktree, clean
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "4"), "-b", "r1/pkg-4")  # merged worktree, dirty
    open(os.path.join(repo, ".par", "4", "a.txt"), "w").write("edited\n")
    git(repo, "branch", "feature-x")                       # not a package branch
    old12 = time.time() - 13 * 3600
    for n in ("3", "4"):                                   # older than 12 h: eligible for removal
        g = os.path.join(repo, ".par", n, ".git"); os.utime(g, (old12, old12))

    p = run(repo)
    r = json.loads(p.stdout)
    ok(p.returncode == 0 and "r1/pkg-1" in r["branches"] and "3" in r["worktrees"], "dry run lists merged branch and clean worktree: %s" % r["summary"])
    ok(git(repo, "branch", "--list", "r1/pkg-1") != "" and os.path.isdir(os.path.join(repo, ".par", "3")), "dry run removes nothing")

    p = run(repo, "--apply")
    r = json.loads(p.stdout)
    ok(git(repo, "branch", "--list", "r1/pkg-1") == "", "merged branch deleted")
    ok(not os.path.exists(os.path.join(repo, ".par", "3")) and git(repo, "branch", "--list", "r1/pkg-3") == "", "clean merged worktree and its branch removed")
    ok(git(repo, "branch", "--list", "r1/pkg-2") != "" and os.path.isdir(os.path.join(repo, ".par", "2")), "unmerged branch and worktree kept")
    ok(os.path.isdir(os.path.join(repo, ".par", "4")) and git(repo, "branch", "--list", "r1/pkg-4") != "", "dirty worktree kept")
    ok(git(repo, "branch", "--list", "feature-x") != "" and git(repo, "branch", "--list", "main") != "", "other branches and the target untouched")
    ok(any("pkg-2" in k for k in r["kept"]) and any("pkg-4" in k for k in r["kept"]), "kept list explains why: %r" % r["kept"])

    # T-244: a fresh worktree on a branch at the target tip must survive
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "5"), "-b", "r1/pkg-5")   # young
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "6"), "-b", "r1/pkg-6")   # old, package in running/
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "7"), "-b", "r1/pkg-7")   # old, no result in outbox
    git(repo, "worktree", "add", "-q", os.path.join(repo, ".par", "8"), "-b", "r1/pkg-8")   # old, result in outbox
    lab = os.path.join(base, "lab")
    for d in ("running", "inbox", "outbox"):
        os.makedirs(os.path.join(lab, "relay", d))
    open(os.path.join(lab, "relay", "running", "6-x.md"), "w").write("id: pkg-6\n")
    open(os.path.join(lab, "relay", "outbox", "8-x.result.md"), "w").write("Status: Done\n")
    for n in ("6", "7", "8"):
        g = os.path.join(repo, ".par", n, ".git"); os.utime(g, (old12, old12))
    for extra in (["--lab", lab], []):
        run(repo, "--apply", *extra)
        ok(os.path.isdir(os.path.join(repo, ".par", "5")) and git(repo, "branch", "--list", "r1/pkg-5") != "",
           "fresh worktree kept (%s)" % ("lab" if extra else "no lab"))
        if extra:
            ok(os.path.isdir(os.path.join(repo, ".par", "6")), "worktree of a package in running/ kept")
            ok(os.path.isdir(os.path.join(repo, ".par", "7")), "old worktree without result in outbox kept when lab known")
    ok(not os.path.exists(os.path.join(repo, ".par", "8")) and git(repo, "branch", "--list", "r1/pkg-8") == "",
       "old worktree with result in outbox removed, with its branch")

    tmpd = os.path.join(base, "tmp"); os.makedirs(os.path.join(tmpd, "integrate-old")); os.makedirs(os.path.join(tmpd, "integrate-new")); os.makedirs(os.path.join(tmpd, "other-old"))
    old = time.time() - 48 * 3600
    for n in ("integrate-old", "other-old"):
        os.utime(os.path.join(tmpd, n), (old, old))
    env = dict(os.environ, TMPDIR=tmpd, TEMP=tmpd, TMP=tmpd)
    p = subprocess.run([sys.executable, TOOL, "--repo", repo, "--target", "main", "--apply", "--json"], capture_output=True, text=True, env=env)
    ok(not os.path.exists(os.path.join(tmpd, "integrate-old")) and os.path.exists(os.path.join(tmpd, "integrate-new")) and os.path.exists(os.path.join(tmpd, "other-old")),
       "only old integrate-* temp folders removed")
    p = subprocess.run([sys.executable, TOOL, "--bogus"], capture_output=True, text=True)
    ok(p.returncode == 2, "usage error exits 2")
finally:
    subprocess.run(["git", "-C", os.path.join(base, "repo"), "worktree", "prune"], capture_output=True)
    shutil.rmtree(base, ignore_errors=True)
print("ALL PASS")
