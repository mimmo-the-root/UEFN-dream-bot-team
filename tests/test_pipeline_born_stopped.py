#!/usr/bin/env python3
"""T-711: the session-start hook leaves the automatic pipeline STOPPED. No guardian alive -> Claude/STOP is written and nothing starts;
a guardian alive -> nothing changes; Claude/relay/STOP is never touched; Start on the console removes STOP. Temp dirs only."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(root, "project-template", "Claude", "hooks")
HOOK = os.path.join(HOOKS, "ensure-pipeline.ps1")
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def project():
    proj = tempfile.mkdtemp(prefix="t711_")
    os.makedirs(os.path.join(proj, "Claude", "logs"))
    os.makedirs(os.path.join(proj, "Claude", "relay"))
    return proj


def run_hook(proj):
    return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", HOOK, "-ProjectDir", proj],
                          capture_output=True, text=True, timeout=120)


def log(proj):
    p = os.path.join(proj, "Claude", "logs", "console-start.log")
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""


if os.name != "nt" or not shutil.which("powershell"):
    print("skip  Windows PowerShell only")
    sys.exit(0)

# 1. no guardian -> stopped
p1 = project()
r = run_hook(p1)
check("no guardian: hook exits 0", r.returncode == 0, r.stderr)
check("no guardian: Claude/STOP is written", os.path.isfile(os.path.join(p1, "Claude", "STOP")))
check("no guardian: nothing was launched, the log says stopped", "left stopped" in log(p1) and "guardian started" not in log(p1), log(p1))
check("no guardian: relay/STOP is untouched (absent)", not os.path.exists(os.path.join(p1, "Claude", "relay", "STOP")))

# 2. a second session starts: STOP stays, still no launch
r = run_hook(p1)
check("second session: STOP stays and exit 0", r.returncode == 0 and os.path.isfile(os.path.join(p1, "Claude", "STOP")))

# 3. guardian alive -> untouched (a fake process whose command line looks like the guardian of this project)
p2 = project()
fake = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "pipeline_guardian.py", "supervise", p2])
try:
    time.sleep(1.5)
    r = run_hook(p2)
    check("guardian alive: hook exits 0", r.returncode == 0, r.stderr)
    check("guardian alive: no STOP is created", not os.path.exists(os.path.join(p2, "Claude", "STOP")))
    check("guardian alive: the log says 1 running", "1 running" in log(p2), log(p2))
finally:
    fake.kill()

# 4. a pre-existing relay/STOP stays exactly as it is
p3 = project()
open(os.path.join(p3, "Claude", "relay", "STOP"), "w").write("keep")
run_hook(p3)
check("relay/STOP keeps its content", open(os.path.join(p3, "Claude", "relay", "STOP")).read() == "keep")

# 5. Start on the console removes STOP
import importlib.util
spec = importlib.util.spec_from_file_location("acs", os.path.join(HOOKS, "agent-console-server.py"))
acs = importlib.util.module_from_spec(spec)
sys.path.insert(0, HOOKS)
spec.loader.exec_module(acs)
launched = []
code, body = acs.pipeline_control("start", lab=os.path.join(p1, "Claude"), who="test", launcher=lambda cmd, lab: launched.append(cmd))
check("Start removes Claude/STOP", not os.path.exists(os.path.join(p1, "Claude", "STOP")), str(body))
check("Start answers ok", code == 200 and body.get("ok") is True, str((code, body)))

for d in (p1, p2, p3):
    shutil.rmtree(d, ignore_errors=True)
print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
