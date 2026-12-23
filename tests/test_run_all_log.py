#!/usr/bin/env python3
"""A failed step is written in the test log with its name and the reason; no user folder or key reaches the log."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(tmp, "tests"))
shutil.copy(os.path.join(ROOT, "tests", "run_all.py"), os.path.join(tmp, "tests", "run_all.py"))
fake_key = "gsk_" + "A" * 24
with open(os.path.join(tmp, "tests", "test_boom.py"), "w", encoding="utf-8") as f:
    f.write("import os\nprint(os.path.expanduser('~'), %r)\nraise PermissionError('denied by the test')\n" % fake_key)
logs = os.path.join(tmp, "logs")
r = subprocess.run([sys.executable, os.path.join(tmp, "tests", "run_all.py")], capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, env=dict(os.environ, UEFN_TEST_LOG_DIR=logs), timeout=120)
assert r.returncode == 1, r.stdout
summary = open(os.path.join(logs, "last-failures.txt"), encoding="utf-8").read()
assert "test_boom.py: PermissionError: denied by the test" in summary, summary
full = "".join(open(os.path.join(logs, n), encoding="utf-8").read() for n in os.listdir(logs) if n.startswith("run-"))
assert "=== FAIL test_boom.py" in full and fake_key not in full, full
home = os.path.expanduser("~")
assert len(home) <= 3 or home not in full, "the user folder must be masked"
shutil.rmtree(tmp, ignore_errors=True)

# T-845: a passing step leaves no temp files and no run log; a failed one keeps both
tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(tmp, "tests"))
os.makedirs(os.path.join(tmp, "tools"))
shutil.copy(os.path.join(ROOT, "tests", "run_all.py"), os.path.join(tmp, "tests", "run_all.py"))
for name in ("privacy_scan.py", "validate_skills.py", "token_budget.py"):
    open(os.path.join(tmp, "tools", name), "w").close()
leave = ("import os, tempfile\nd = tempfile.mkdtemp()\nf = os.path.join(d, 'x.log')\nopen(f, 'w').write('x')\n"
         "os.chmod(f, 0o444)\nopen(os.path.join(os.path.dirname(__file__), '..', %r), 'w').write(d)\n")
with open(os.path.join(tmp, "tests", "test_good.py"), "w", encoding="utf-8") as f:
    f.write(leave % "good.txt")
logs = os.path.join(tmp, "logs")
env = dict(os.environ, UEFN_TEST_LOG_DIR=logs)


def run():
    return subprocess.run([sys.executable, os.path.join(tmp, "tests", "run_all.py")], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, env=env, timeout=120)


def left(name):
    return open(os.path.join(tmp, name)).read()


r = run()
assert r.returncode == 0, r.stdout
assert not os.path.exists(left("good.txt")), "temp files of a passed step must be removed"
assert not [n for n in os.listdir(logs) if n.startswith("run-")], "a green run keeps no run log"
assert "steps passed" in open(os.path.join(logs, "last-failures.txt"), encoding="utf-8").read()
with open(os.path.join(tmp, "tests", "test_bad.py"), "w", encoding="utf-8") as f:
    f.write(leave % "bad.txt" + "raise SystemExit(1)\n")
r = run()
assert r.returncode == 1, r.stdout
assert os.path.exists(left("bad.txt")), "temp files of a failed step must be kept"
assert not os.path.exists(left("good.txt")), "the passed step is still cleaned"
full = "".join(open(os.path.join(logs, n), encoding="utf-8").read() for n in os.listdir(logs) if n.startswith("run-"))
assert "temp files kept:" in full, full
shutil.rmtree(os.path.dirname(left("bad.txt")), onerror=lambda fn, p, e: (os.chmod(p, 0o700), fn(p)))
shutil.rmtree(tmp, ignore_errors=True)
print("test_run_all_log: ok")
