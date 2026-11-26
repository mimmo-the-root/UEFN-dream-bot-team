"""tools/integrate.py --trial on temporary git repos (fixtures only, never the real repo)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "integrate.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
TRIAL = "release/auto-trial"


def git(repo, *a):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                       capture_output=True, text=True)
    assert p.returncode == 0, (a, p.stderr)
    return p.stdout.strip()


def has(repo, ref):
    return subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + ref],
                          capture_output=True).returncode == 0


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="\n") as f:
        f.write(t)


def fixture(base, name, specs):
    repo, lab = os.path.join(base, name, "repo"), os.path.join(base, name, "lab")
    os.makedirs(repo)
    os.makedirs(os.path.join(lab, "plan"))
    subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
    write(os.path.join(repo, "a.txt"), "a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    for br, f, t, msg in specs:
        git(repo, "checkout", "-q", "-B", br, "main")
        write(os.path.join(repo, f), t)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", msg)
        git(repo, "checkout", "-q", "main")
    git(repo, "checkout", "-q", "--detach")
    return repo, lab, os.path.join(base, name, "runs.txt")


def run(repo, lab, counter, *extra):
    helper = os.path.join(os.path.dirname(counter), "suite.py")
    write(helper, "import os,sys\nopen(sys.argv[1], 'a').write('x\\n')\n"
                  "sys.exit(1 if os.path.exists('BAD') else 0)\n")
    cmd = [sys.executable, TOOL, "--repo", repo, "--target", "main", "--lab", lab, "--trial",
           "--test-cmd", '"%s" "%s" "%s"' % (sys.executable, helper, counter), "--json"] + list(extra)
    p = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {"results": [], "messages": []}
    return p, {r["branch"]: r for r in data["results"]}


base = tempfile.mkdtemp(prefix="test-integrate-trial-")
try:
    specs = [("r1/pkg-1", "f1.txt", "x\n", "T-701: good"), ("r1/pkg-2", "BAD", "x\n", "T-702: bad")]
    repo, lab, cnt = fixture(base, "t1", specs)
    main0 = git(repo, "rev-parse", "main")

    # dry run creates nothing
    p, st = run(repo, lab, cnt, "--dry-run")
    ok(not has(repo, TRIAL) and git(repo, "rev-parse", "main") == main0, "dry run: no trial branch created")

    # real run: trial created from stable, good merged there, bad failed, stable untouched
    p, st = run(repo, lab, cnt)
    ok(has(repo, TRIAL), "trial branch created")
    ok(git(repo, "rev-parse", "main") == main0, "stable branch untouched")
    ok(st["r1/pkg-1"]["status"] == "merged" and st["r1/pkg-2"]["status"] == "failed" and p.returncode == 1,
       "good merged, bad failed")
    ok("f1.txt" in git(repo, "ls-tree", "--name-only", TRIAL) and "BAD" not in git(repo, "ls-tree", "--name-only", TRIAL),
       "trial holds the good package only")
    ok(git(repo, "rev-parse", TRIAL) == st["r1/pkg-1"]["sha"], "trial tip is the reported merge sha")
    pr = open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")).read()
    ok("| integrate | r1/pkg-2 |" in pr and "tests failed" in pr, "failure reason recorded")

    # planner fast-forwards stable; next run follows stable, nothing to do
    git(repo, "update-ref", "refs/heads/main", git(repo, "rev-parse", TRIAL))
    p, st = run(repo, lab, cnt, "--dry-run")
    ok(p.returncode == 0 and "r1/pkg-1" not in st, "after planner ff: good package not offered again")

    # stable moved ahead of a stale trial: trial follows (fast-forward), never the other way
    write(os.path.join(repo, "n.txt"), "n\n")
    git(repo, "checkout", "-q", "--detach", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "stable moves")
    git(repo, "update-ref", "refs/heads/main", git(repo, "rev-parse", "HEAD"))
    main1 = git(repo, "rev-parse", "main")
    p, st = run(repo, lab, cnt)
    ok(git(repo, "rev-parse", TRIAL) == main1 and git(repo, "rev-parse", "main") == main1, "trial follows stable ff")

    # refuses trial branch == stable
    p = subprocess.run([sys.executable, TOOL, "--repo", repo, "--target", "main", "--trial", "--trial-branch", "main"],
                       capture_output=True, text=True)
    ok(p.returncode == 2 and git(repo, "rev-parse", "main") == main1, "trial branch == stable refused")

    # batch mode works in trial mode too
    repo, lab, cnt = fixture(base, "t2", [("r1/pkg-1", "f1.txt", "x\n", "T-711: a"), ("r1/pkg-2", "f2.txt", "x\n", "T-712: b")])
    m0 = git(repo, "rev-parse", "main")
    p, st = run(repo, lab, cnt, "--batch", "2")
    ok(all(r["status"] == "merged" for r in st.values()) and git(repo, "rev-parse", "main") == m0
       and git(repo, "rev-list", "--merges", "--count", TRIAL) == "2", "batch in trial: merged on trial, stable untouched")
finally:
    shutil.rmtree(base, ignore_errors=True)
print("all ok")
