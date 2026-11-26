"""The suite runner kills a hung test file, names it, and leaves no child behind."""
import os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, "run_all.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="\n") as f:
        f.write(t)


base = tempfile.mkdtemp(prefix="test-run-all-kill-")
try:
    os.makedirs(os.path.join(base, "tests"), exist_ok=True)
    os.makedirs(os.path.join(base, "tools"), exist_ok=True)
    shutil.copy(RUNNER, os.path.join(base, "tests", "run_all.py"))
    marker = os.path.join(base, "grandchild.txt")
    child = "import time\ntime.sleep(4)\nopen(%r, 'w').write('x')\n" % marker
    write(os.path.join(base, "tests", "test_hang.py"),
          ("import subprocess, sys, time\n"
           "subprocess.Popen([sys.executable, '-c', %r])\n"
           "print('RUN  test_hang.py', flush=True)\n"
           "time.sleep(30)\n") % child)
    for name in ("privacy_scan.py", "validate_skills.py", "token_budget.py"):
        write(os.path.join(base, "tools", name), "pass\n")

    t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(base, "tests", "run_all.py")], cwd=base,
                       capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL,
                       env=dict(os.environ, UEFN_TEST_TIMEOUT="2"))
    elapsed = time.time() - t0
    ok("FAIL  test_hang.py after 2 s (TIMEOUT)" in p.stdout, "hung test named as FAIL")
    ok("TIMEOUT  test_hang.py after 2 s" in p.stdout, "hung test keeps the timeout line")
    ok(p.returncode == 1 and elapsed < 15, "runner exits promptly (%d/%d steps, %.1f s)" % (
        p.stdout.count("ok    "), p.stdout.count("RUN  "), elapsed))
    time.sleep(3)
    ok(not os.path.exists(marker), "child process tree killed")
finally:
    shutil.rmtree(base, ignore_errors=True)
print("all ok")
