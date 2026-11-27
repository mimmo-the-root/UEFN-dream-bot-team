"""tools/integrate.py --batch N on temporary git repos (fixtures only, never the real repo)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "integrate.py")
GIT_TIMEOUT = 30
RUN_TIMEOUT = int(os.environ.get("UEFN_INTEGRATE_TEST_TIMEOUT", "180"))
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def git(repo, *a):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                       capture_output=True, text=True, timeout=GIT_TIMEOUT, stdin=subprocess.DEVNULL)
    assert p.returncode == 0, (a, p.stderr)
    return p.stdout.strip()


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="\n") as f:
        f.write(t)


def commit_on(repo, branch, name, text, msg):
    git(repo, "checkout", "-q", "-B", branch, "main")
    write(os.path.join(repo, name), text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    git(repo, "checkout", "-q", "main")


def fixture(base, name, specs):
    """specs: list of (branch, file, text, msg). Returns repo, lab, counter file."""
    repo, lab = os.path.join(base, name, "repo"), os.path.join(base, name, "lab")
    os.makedirs(repo)
    os.makedirs(os.path.join(lab, "plan"))
    subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True,
                   timeout=GIT_TIMEOUT, stdin=subprocess.DEVNULL)
    write(os.path.join(repo, "a.txt"), "a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    for s in specs:
        commit_on(repo, *s)
    git(repo, "checkout", "-q", "--detach")
    return repo, lab, os.path.join(base, name, "runs.txt")


def run(repo, lab, counter, *extra):
    helper = os.path.join(os.path.dirname(counter), "suite.py")
    write(helper, "import os,sys\n"
                  "open(sys.argv[1], 'a').write('x\\n')\n"
                  "sys.exit(1 if os.path.exists('BAD') else 0)\n")
    lock = os.path.join(os.path.dirname(counter), "batch.lock")
    cmd = [sys.executable, TOOL, "--repo", repo, "--target", "main", "--lab", lab,
           "--lock-path", lock,
           "--test-cmd", '"%s" "%s" "%s"' % (sys.executable, helper, counter), "--json"] + list(extra)
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=RUN_TIMEOUT,
                       stdin=subprocess.DEVNULL)
    data = json.loads(p.stdout)
    runs = len(open(counter).read().split()) if os.path.exists(counter) else 0
    return p, {r["branch"]: r for r in data["results"]}, data, runs


base = tempfile.mkdtemp(prefix="test-integrate-batch-")
try:
    good = [("r1/pkg-%d" % i, "f%d.txt" % i, "x\n", "T-60%d: p%d" % (i, i)) for i in range(1, 6)]

    # 1. five good branches: one suite run, five merged, one log line for the batch
    repo, lab, cnt = fixture(base, "good", good)
    p, st, data, runs = run(repo, lab, cnt, "--batch", "5")
    ok(p.returncode == 0 and all(r["status"] == "merged" for r in st.values()) and len(st) == 5, "5 good: 5 merged")
    ok(runs == 1, "5 good: one suite run (%d)" % runs)
    ok(all(os.path.exists(os.path.join(repo, "f%d.txt" % i)) for i in range(1, 6)) or
       git(repo, "ls-tree", "--name-only", "main").count("f") == 5, "5 good: target holds all five")
    ok(git(repo, "rev-list", "--merges", "--count", "main") == "5", "5 good: five --no-ff merges")
    lines = [m for m in data["messages"] if m.startswith("batch")]
    ok(len(lines) == 1 and "r1/pkg-1" in lines[0] and "min" in lines[0], "one log line per batch: %s" % lines)
    ok(git(repo, "worktree", "list").count("\n") == 0, "no temp worktree left")

    # 2. third broken: the other four merged, third reported, at most 4 suite runs
    bad = list(good)
    bad[2] = ("r1/pkg-3", "BAD", "x\n", "T-603: p3")
    repo, lab, cnt = fixture(base, "bad3", bad)
    p, st, data, runs = run(repo, lab, cnt, "--batch", "5")
    ok(p.returncode == 1 and st["r1/pkg-3"]["status"] == "failed", "3rd broken: reported failed")
    ok(all(st["r1/pkg-%d" % i]["status"] == "merged" for i in (1, 2, 4, 5)), "3rd broken: other four merged")
    ok(runs <= 4, "3rd broken: at most 4 suite runs (%d)" % runs)
    ok(not os.path.exists(os.path.join(repo, "BAD")) and "BAD" not in git(repo, "ls-tree", "--name-only", "main"), "3rd broken: not in target")
    pr = open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")).read()
    ok("| integrate | r1/pkg-3 |" in pr and "tests failed" in pr, "3rd broken: problem line as today")
    ok(git(repo, "rev-list", "--merges", "--count", "main") == "4", "3rd broken: four merges")

    # 3. conflict: later branch skipped with a clear message, first merged
    repo, lab, cnt = fixture(base, "conf", [
        ("r1/pkg-1", "a.txt", "one\n", "T-601: one"),
        ("r1/pkg-2", "a.txt", "two\n", "T-602: two")])
    p, st, data, runs = run(repo, lab, cnt, "--batch", "2")
    ok(st["r1/pkg-1"]["status"] == "merged" and st["r1/pkg-2"]["status"] == "failed"
       and "merge failed" in st["r1/pkg-2"]["reason"], "conflict: later one skipped with message")
    ok(runs == 1, "conflict: one suite run (%d)" % runs)
    ok(git(repo, "status", "--porcelain") == "" and git(repo, "worktree", "list").count("\n") == 0, "conflict: clean")

    # 4. --batch 1 is today's behaviour: one suite run per branch
    repo, lab, cnt = fixture(base, "one", good[:2])
    p, st, data, runs = run(repo, lab, cnt, "--batch", "1")
    ok(runs == 2 and all(r["status"] == "merged" for r in st.values()), "--batch 1: one run per branch")
    repo, lab, cnt = fixture(base, "def", good[:2])
    p, st, data, runs = run(repo, lab, cnt)
    ok(runs == 2 and not [m for m in data["messages"] if m.startswith("batch")], "default batch: unchanged, no batch line")

    # 5. batch with a bad first branch and a bad last one
    two = list(good)
    two[0] = ("r1/pkg-1", "BAD", "x\n", "T-601: p1")
    two[4] = ("r1/pkg-5", "BAD", "x\n", "T-605: p5")
    repo, lab, cnt = fixture(base, "bad15", two)
    p, st, data, runs = run(repo, lab, cnt, "--batch", "5")
    ok([b for b, r in st.items() if r["status"] == "failed"] == ["r1/pkg-1", "r1/pkg-5"]
       and sum(r["status"] == "merged" for r in st.values()) == 3, "bad first and last: only those two fail")
finally:
    shutil.rmtree(base, ignore_errors=True)
print("all ok")
