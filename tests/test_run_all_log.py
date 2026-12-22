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
print("test_run_all_log: ok")
