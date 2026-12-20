#!/usr/bin/env python3
"""task_status.py refuses to run inside the kit repo, and does NOT refuse in a lab that only holds a kit copy.
The kit repo is recognised by project-template/, tools/pipeline_guardian.py AND publish.ps1 (T-833, fixed 2026-12-20).
Temp folders only."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "project-template", "Claude", "hooks", "task_status.py")
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make(with_publish):
    base = tempfile.mkdtemp(prefix="ts_guard_")
    os.makedirs(os.path.join(base, "project-template"))
    os.makedirs(os.path.join(base, "tools"))
    open(os.path.join(base, "tools", "pipeline_guardian.py"), "w").write("# x\n")
    if with_publish:
        open(os.path.join(base, "publish.ps1"), "w").write("# x\n")
    hooks = os.path.join(base, "Claude", "hooks")
    os.makedirs(hooks)
    shutil.copy(SRC, os.path.join(hooks, "task_status.py"))
    return base, os.path.join(hooks, "task_status.py")


def run(script):
    r = subprocess.run([sys.executable, script, "T-999", "To do"], capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout + r.stderr


base, script = make(True)
code, out = run(script)
check("kit repo: refused with exit 2", code == 2 and "is the kit repository" in out, "%s %s" % (code, out[:120]))

base, script = make(False)
code, out = run(script)
check("lab holding a kit copy: not refused", code != 3 and "kit repository" not in out, "%s %s" % (code, out[:120]))

sys.exit(1 if fails else 0)
