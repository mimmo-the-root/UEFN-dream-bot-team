"""tools/integrate.py on temporary git repos with a fake test command."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "integrate.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def git(repo, *a):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                       capture_output=True, text=True)
    assert p.returncode == 0, (a, p.stderr)
    return p.stdout.strip()


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="\n") as f:
        f.write(t)


def commit_on(repo, branch, name, text, msg, base="main"):
    git(repo, "checkout", "-q", "-B", branch, base)
    write(os.path.join(repo, name), text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    git(repo, "checkout", "-q", base)


def run(repo, lab, *extra):
    cmd = [sys.executable, TOOL, "--repo", repo, "--target", "main", "--lab", lab,
           "--test-cmd", '"%s" -c "import os,sys;sys.exit(1 if os.path.exists(\'BAD\') else 0)"' % sys.executable] + list(extra)
    return subprocess.run(cmd, capture_output=True, text=True)


def snapshot(repo, lab):
    refs = git(repo, "for-each-ref")
    logs = {}
    for r, _, fs in os.walk(lab):
        for f in fs:
            logs[os.path.join(r, f)] = open(os.path.join(r, f), "rb").read()
    return refs, logs


base = tempfile.mkdtemp(prefix="test-integrate-")
try:
    repo = os.path.join(base, "repo")
    lab = os.path.join(base, "lab")
    os.makedirs(repo)
    subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
    write(os.path.join(repo, "a.txt"), "a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    commit_on(repo, "r2/good", "good.txt", "g\n", "T-501: good package")
    commit_on(repo, "r1/pkg-bad", "BAD", "x\n", "T-502: bad package")
    commit_on(repo, "feature/other", "o.txt", "o\n", "not an integrator branch")
    write(os.path.join(lab, "docs", "ROADMAP.md"),
          "| T-501 | good | To do | acc | P1 |\r\n| T-502 | bad | To do | acc | P1 |\r\n")
    os.makedirs(os.path.join(lab, "plan"))

    before = snapshot(repo, lab)
    p = run(repo, lab, "--dry-run")
    ok(p.returncode == 0 and "would merge r2/good" in p.stdout and "feature/other" not in p.stdout, "dry-run lists only r1/r2 branches")
    ok(snapshot(repo, lab) == before, "dry-run changes nothing")

    p = run(repo, lab, "--dry-run", "--only", "r2/good")
    ok(p.returncode == 0 and "would merge r2/good" in p.stdout and "r1/pkg-bad" not in p.stdout,
       "--only narrows discovery to the named branch: %s" % p.stdout.strip())

    p = run(repo, lab, "--json")
    data = json.loads(p.stdout)
    st = {r["branch"]: r["status"] for r in data["results"]}
    ok(p.returncode == 1 and st == {"r2/good": "merged", "r1/pkg-bad": "failed"}, "one merged, one failed, exit 1: %s" % st)
    ok(os.path.exists(os.path.join(repo, "good.txt")) and not os.path.exists(os.path.join(repo, "BAD")),
       "checked-out target fast-forwarded with the good branch only")
    ok(git(repo, "rev-list", "--merges", "--count", "main") == "1", "merge commit is --no-ff")
    ok(git(repo, "status", "--porcelain") == "", "user working tree clean")
    ok(git(repo, "rev-parse", "r1/pkg-bad") == git(repo, "rev-parse", "r1/pkg-bad"), "failed branch still present")
    ok(git(repo, "worktree", "list").count("\n") == 0, "no temp worktree left")
    fb = open(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")).read()
    pr = open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")).read()
    ok("PLANNER-AUTO: COMMITTED r2/good " + git(repo, "rev-parse", "--short=9", "main") in fb and "tests ok" in fb, "COMMITTED line written")
    ok("| integrate | r1/pkg-bad |" in pr and "tests failed" in pr, "problem line written")
    road = open(os.path.join(lab, "docs", "ROADMAP.md"), "rb").read()
    ok(b"| T-501 | good | Done - merged" in road and b"suite ok" in road and b"| T-502 | bad | In progress" in road, "roadmap rows updated")
    ok(road.count(b"\r\n") == 2 and road.replace(b"\r\n", b"").count(b"\n") == 0, "CRLF kept")

    after = snapshot(repo, lab)
    p = run(repo, lab)
    ok(p.returncode == 0 and snapshot(repo, lab) == after, "second run changes nothing and exits 0")

    # target not checked out anywhere: update-ref path
    git(repo, "checkout", "-q", "--detach")
    commit_on(repo, "r2/second", "second.txt", "s\n", "T-503: second", base="main")
    git(repo, "checkout", "-q", "--detach")
    p = run(repo, lab)
    ok(p.returncode == 0 and git(repo, "rev-list", "--merges", "--count", "main") == "2", "target advanced by update-ref when not checked out")

    # unfinished merge blocks the run
    git(repo, "checkout", "-q", "main")
    open(os.path.join(repo, ".git", "MERGE_HEAD"), "w").write(git(repo, "rev-parse", "HEAD") + "\n")
    commit_on_ok = subprocess.run(["git", "-C", repo, "branch", "r2/more", "HEAD~1"], capture_output=True)
    p = run(repo, lab)
    ok(p.returncode == 1 and "unfinished merge" in p.stdout, "unfinished merge is reported")
    os.remove(os.path.join(repo, ".git", "MERGE_HEAD"))

    # --- T-116: cleanup, lock, stale lock (own tmp dir, fake slow test command) ---
    import signal
    import time
    tmpd = os.path.join(base, "tmp")
    os.makedirs(tmpd)
    env = dict(os.environ, TMPDIR=tmpd, TEMP=tmpd, TMP=tmpd)
    slow = os.path.join(base, "slow.py")
    write(slow, "import os,sys,time\nopen(sys.argv[1],'w').write(str(os.getpid()))\ntime.sleep(60)\n")
    marker = os.path.join(base, "started")
    slow_cmd = '"%s" "%s" "%s"' % (sys.executable, slow, marker)
    git(repo, "checkout", "-q", "main")
    commit_on(repo, "r2/slow", "slow.txt", "s\n", "T-504: slow package", base="main")

    logpath = os.path.join(base, "integrate1.log")
    def start(*extra):
        return subprocess.Popen([sys.executable, TOOL, "--repo", repo, "--target", "main", "--lab", lab,
                                 "--test-cmd", slow_cmd] + list(extra), stdout=open(logpath, "w"),
                                 stderr=subprocess.STDOUT, text=True, env=env,
                                 creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)

    def wait_marker():
        t0 = time.time()
        while not os.path.exists(marker) and time.time() - t0 < 30:
            time.sleep(0.1)
        ok(os.path.exists(marker), "fake test command started")
        time.sleep(0.2)
        return int(open(marker).read() or 0)

    def temp_leftovers():
        return [d for d in os.listdir(tmpd) if d.startswith("integrate-")]

    # stale leftover from a killed run is pruned at start (locked, under the temp dir, named integrate-*)
    stale = os.path.join(tmpd, "integrate-old")
    os.makedirs(stale)
    git(repo, "worktree", "add", "--detach", os.path.join(stale, "wt"), "main")
    git(repo, "worktree", "lock", os.path.join(stale, "wt"))
    other = os.path.join(base, "keep-wt")
    git(repo, "worktree", "add", "--detach", other, "main")

    p1 = start()
    child = wait_marker()
    ok("integrate-old" not in git(repo, "worktree", "list"), "stale locked integrate-* worktree pruned at start")
    ok(os.path.isdir(other) and "keep-wt" in git(repo, "worktree", "list"), "unrelated worktree untouched")
    ok(len(temp_leftovers()) == 1, "run is using one temp worktree")
    lockf = os.path.join(repo, ".git", "integrate.lock")
    ok(open(lockf).read().strip() == str(p1.pid), "lock file holds the pid")

    t0 = time.time()
    try:
        p2 = subprocess.run([sys.executable, TOOL, "--repo", repo, "--target", "main", "--lab", lab,
                             "--test-cmd", slow_cmd], capture_output=True, text=True, env=env, timeout=30)
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as e:
        p2 = subprocess.CompletedProcess(sys.executable, -1, stdout="", stderr="interrupted: %s" % e)
    ok(p2.returncode == 0 and "integrate: another run is active" in p2.stdout and time.time() - t0 < 10,
       "second concurrent run exits 0 at once")
    ok(open(lockf).read().strip() == str(p1.pid), "second run left the lock alone")

    if os.name == "nt":
        p1.terminate()
        p1.communicate(timeout=30)
        try:
            os.unlink(lockf)
        except OSError:
            pass
        try:
            os.kill(child, signal.SIGTERM)
        except OSError:
            pass
    else:
        p1.send_signal(signal.SIGTERM)
        p1.communicate(timeout=30)
        ok(not os.path.exists(lockf), "lock released after SIGTERM")
        ok(temp_leftovers() == [], "killed run leaves no temp dir")
        ok(git(repo, "worktree", "list").count("\n") == 1, "killed run leaves no worktree (only main and keep-wt)")
        time.sleep(0.3)
        try:
            os.kill(child, 0)
            alive = True
        except OSError:
            alive = False
        ok(not alive, "test command process killed with the run")

    # stale lock (dead pid) is taken over
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    write(lockf, "%d\n" % dead.pid)
    git(repo, "worktree", "remove", "--force", other)
    p = run(repo, lab, "--json")
    ok(p.returncode == 0 and not os.path.exists(lockf) and "another run" not in p.stdout,
       "stale lock taken over and released: rc=%s lock=%s out=%r" % (p.returncode, os.path.exists(lockf), p.stdout))

    # --min-pkg leaves older package branches alone; volatile tracked logs do not block the fast-forward
    repo2 = os.path.join(base, "repo2")
    lab2 = os.path.join(base, "lab2")
    os.makedirs(repo2)
    subprocess.run(["git", "init", "-q", "-b", "main", repo2], check=True)
    write(os.path.join(repo2, "a.txt"), "a\n")
    write(os.path.join(repo2, "logs", "x.json"), "{}\n")
    git(repo2, "add", "-A")
    git(repo2, "commit", "-q", "-m", "init")
    commit_on(repo2, "r1/pkg-200", "old.txt", "o\n", "T-601: old package")
    commit_on(repo2, "r1/pkg-400", "new.txt", "n\n", "T-602: new package")
    write(os.path.join(repo2, "logs", "x.json"), '{"run": 1}\n')
    p = run(repo2, lab2, "--min-pkg", "300", "--json")
    res = {r["branch"]: r["status"] for r in json.loads(p.stdout)["results"]}
    ok(res == {"r1/pkg-400": "merged"}, "min-pkg merges only pkg >= 300 with a volatile log dirty: %r" % res)
    ok(not os.path.exists(os.path.join(repo2, "old.txt")) and os.path.exists(os.path.join(repo2, "new.txt")),
       "old package left alone, new one merged into the checked-out target")
    commit_on(repo2, "r1/pkg-401", "new2.txt", "n2\n", "T-603: second new package")
    write(os.path.join(repo2, "a.txt"), "changed by hand\n")
    p = run(repo2, lab2, "--min-pkg", "300", "--json")
    res = {r["branch"]: r["status"] for r in json.loads(p.stdout)["results"]}
    ok(res == {"r1/pkg-401": "failed"} and not os.path.exists(os.path.join(repo2, "new2.txt")),
       "a real local change on the checked-out target blocks the merge: %r" % res)

    repo3 = os.path.join(base, "repo3")
    lab3 = os.path.join(base, "lab3")
    os.makedirs(repo3)
    subprocess.run(["git", "init", "-q", "-b", "main", repo3], check=True)
    write(os.path.join(repo3, "a.txt"), "a\n")
    write(os.path.join(repo3, "fake_test.py"), "import os,sys,time\nif os.path.exists('HANG'):\n    print('RUN  test_hang.py', flush=True)\n    time.sleep(10)\nif os.path.exists('NOISY'):\n    print('FAIL  test_noisy.py')\n    [print('STDERR: line%d' % i) for i in range(20)]\n    sys.exit(1)\n")
    git(repo3, "add", "-A")
    git(repo3, "commit", "-q", "-m", "init")
    commit_on(repo3, "r2/good3", "good3.txt", "g\n", "T-701: good")
    commit_on(repo3, "r1/pkg-hang", "HANG", "x\n", "T-702: hang")
    commit_on(repo3, "r1/pkg-noisy", "NOISY", "x\n", "T-703: noisy")
    p = subprocess.run([sys.executable, TOOL, "--repo", repo3, "--target", "main", "--lab", lab3,
                        "--test-cmd", '"%s" fake_test.py' % sys.executable.replace("\\", "/"),
                        "--timeout", "2", "--json"], capture_output=True, text=True)
    ok(p.stdout.strip().startswith("{"), "integrate json: rc=%s out=%r err=%r" % (p.returncode, p.stdout[:500], p.stderr[-1000:]))
    res = {r["branch"]: r["status"] for r in json.loads(p.stdout)["results"]}
    ok(res == {"r1/pkg-hang": "failed", "r1/pkg-noisy": "failed", "r2/good3": "merged"}
       and "TIMEOUT test_hang.py after 2 s" in p.stdout, "a hanging branch blocks only itself: %r" % res)
    pr3 = open(os.path.join(lab3, "plan", "PROBLEMS-FROM-COD.md")).read()
    ok("line0" in pr3 and "line14" in pr3 and "line19" not in pr3, "only the first 15 stderr lines are kept: %s" % pr3[-300:])

    repo4 = os.path.join(base, "repo4")
    lab4 = os.path.join(base, "lab4")
    os.makedirs(repo4)
    subprocess.run(["git", "init", "-q", "-b", "main", repo4], check=True)
    write(os.path.join(repo4, "a.txt"), "a\n")
    git(repo4, "add", "-A")
    git(repo4, "commit", "-q", "-m", "init")
    commit_on(repo4, "r1/pkg-blocked", "blocked.txt", "b\n", "T-801: blocked by dirty target")
    commit_on(repo4, "r1/pkg-red", "BAD", "x\n", "T-802: red package")
    tip_blocked = git(repo4, "rev-parse", "--short=9", "r1/pkg-blocked")
    tip_red = git(repo4, "rev-parse", "--short=9", "r1/pkg-red")
    write(os.path.join(lab4, "plan", "PROBLEMS-FROM-COD.md"),
          "2026-11-26 00:00 | integrate | r1/pkg-blocked | target release/stable-1.124.60 is checked out in /tmp/main with local changes; not touched (tip %s)\n"
          "2026-11-26 00:00 | integrate | r1/pkg-red | tests failed (exit 1) (tip %s)\n" % (tip_blocked, tip_red))
    p = run(repo4, lab4, "--json")
    res4 = {r["branch"]: r["status"] for r in json.loads(p.stdout)["results"]}
    ok(res4 == {"r1/pkg-blocked": "merged", "r1/pkg-red": "skipped"},
       "dirty-target block is retried, real test failure still skips: %r" % res4)
    ok(os.path.exists(os.path.join(repo4, "blocked.txt")) and not os.path.exists(os.path.join(repo4, "BAD")),
       "retried branch merges, red branch stays out")

    # T-269: a tracked file whose only local difference is EOL must not block the integrator
    repo5 = os.path.join(base, "repo5")
    lab5 = os.path.join(base, "lab5")
    os.makedirs(repo5)
    subprocess.run(["git", "init", "-q", "-b", "main", repo5], check=True)
    git(repo5, "config", "core.autocrlf", "false")
    write(os.path.join(repo5, "a.txt"), "a\n")
    write(os.path.join(repo5, "eol.txt"), "one\ntwo\n")
    git(repo5, "add", "-A")
    git(repo5, "commit", "-q", "-m", "init")
    commit_on(repo5, "r1/pkg-eol", "eol-branch.txt", "e\n", "T-804: eol package")
    p5 = os.path.join(repo5, "eol.txt")
    open(p5, "wb").write(b"one\r\ntwo\r\n")
    p = run(repo5, lab5, "--json")
    data5 = json.loads(p.stdout)
    res5 = {r["branch"]: r["status"] for r in data5["results"]}
    ok(p.returncode == 0 and res5 == {"r1/pkg-eol": "merged"}, "EOL-only dirty file is treated as clean: %r" % res5)
    ok(any("EOL-only" in m for m in data5["messages"]), "integrator logs the EOL-only file")
    ok(open(p5, "rb").read() == b"one\ntwo\n" and git(repo5, "status", "--porcelain") == "",
       "EOL-only file is normalized and the target stays clean")
    commit_on(repo5, "r1/pkg-real", "real-branch.txt", "r\n", "T-805: real package")
    open(p5, "wb").write(b"one\r\ntwo\r\n")
    pb = os.path.join(repo5, "a.txt")
    write(pb, "a changed\n")
    p = run(repo5, lab5, "--json")
    data5b = json.loads(p.stdout)
    res5b = {r["branch"]: r["status"] for r in data5b["results"]}
    ok(res5b == {"r1/pkg-real": "failed"} and not os.path.exists(os.path.join(repo5, "real-branch.txt")),
       "a real dirty file still blocks the merge: %r" % res5b)
    ok(open(p5, "rb").read() == b"one\r\ntwo\r\n" and open(pb).read() == "a changed\n",
       "other dirty files are not touched")

    p = subprocess.run([sys.executable, TOOL, "--bogus"], capture_output=True, text=True)
    ok(p.returncode == 2, "usage error exits 2")
finally:
    shutil.rmtree(base, ignore_errors=True)
# the failure message names the failing steps (owner 2026-11-25: "244/248 steps passed" alone did not say which tests broke on Windows)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import integrate as _I
_tmp = tempfile.mkdtemp()
try:
    _fake = os.path.join(_tmp, "fake_run_all.py")
    open(_fake, "w").write("print('ok    test_a.py')\nprint('FAIL  test_b.py')\nprint('FAIL  test_c.py')\nprint('STDERR: first stderr line')\nprint('STDERR: second stderr line')\nprint('ok    token_budget')\nprint('246/248 steps passed')\nraise SystemExit(1)\n")
    good, msg, detail = _I.run_tests("python %s" % _fake.replace("\\", "/"), _tmp, 60)
    ok(not good and "test_b.py" in msg and "test_c.py" in msg and "246/248" in msg, "failed steps are named in the message: %s" % msg)
    ok(" ".join(detail).startswith("first stderr line / second stderr line"), "first stderr lines are kept: %s" % detail)

    _hang = os.path.join(_tmp, "fake_hang.py")
    open(_hang, "w").write("import time\nprint('RUN  test_hang.py', flush=True)\ntime.sleep(5)\n")
    good, msg, detail = _I.run_tests("python %s" % _hang.replace("\\", "/"), _tmp, 1)
    ok(not good and "TIMEOUT test_hang.py after 1 s" in msg, "a hanging step is named in the timeout: %s" % msg)

    _runner = os.path.join(HERE, "run_all.py")
    os.makedirs(os.path.join(_tmp, "tests"), exist_ok=True)
    _copy = os.path.join(_tmp, "tests", "run_all.py")
    shutil.copy(_runner, _copy)
    open(os.path.join(_tmp, "tests", "test_hang.py"), "w").write("import time\ntime.sleep(5)\n")
    p = subprocess.run([sys.executable, _copy], cwd=_tmp, capture_output=True, text=True,
                       env=dict(os.environ, UEFN_TEST_TIMEOUT="1"), timeout=30)
    ok("TIMEOUT  test_hang.py after 1 s" in p.stdout and p.returncode == 1,
       "run_all reports a per-step timeout: %s" % p.stdout.strip()[:300])
finally:
    shutil.rmtree(_tmp, ignore_errors=True)
print("ALL PASS")
