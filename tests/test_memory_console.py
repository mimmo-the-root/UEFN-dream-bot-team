#!/usr/bin/env python3
"""T-1046, T-1047: the console waits for what it starts; guardian and watchdog logs keep a limit and are read from the tail;
the console page's list has a limit at every add. Temp folders only."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pipeline_guardian as pg  # noqa: E402
import watchdog as wd  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


spec = importlib.util.spec_from_file_location("acs", os.path.join(HOOKS, "agent-console-server.py"))
acs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acs)
p = acs._spawn([sys.executable, "-c", "pass"], stdout=subprocess.DEVNULL)
end = time.time() + 20
while p.returncode is None and time.time() < end:
    time.sleep(0.1)
check("console: a started process is waited for", p.returncode == 0, p.returncode)
src = open(os.path.join(HOOKS, "agent-console-server.py"), encoding="utf-8").read()
check("console: no process is started outside the waiting helper", src.count("subprocess.Popen(") == 1, src.count("subprocess.Popen("))

base = tempfile.mkdtemp(prefix="t1047-")
for _ in range(3):
    pg.append_log(base, "x" * 600000)
    pg.append_reclaim_log(base, "y" * 600000)
sizes = [os.path.getsize(pg.log_path(base)), os.path.getsize(pg.reclaim_log_path(base))]
check("guardian: its logs stay under the limit", max(sizes) <= 1300000, sizes)
log = os.path.join(base, "w.log")
for i in range(30000):
    pass
open(log, "w").write("".join("line %06d %s\n" % (i, "z" * 80) for i in range(30000)))
wd.append(log, "last")
check("watchdog: its log is trimmed to the newest half", os.path.getsize(log) <= 600000 and open(log).read().endswith("last\n"), os.path.getsize(log))
big = os.path.join(base, "a.jsonl")
open(big, "w").write("".join('{"n": %d, "p": "%s"}\n' % (i, "q" * 200) for i in range(20000)))
rows = wd.read_activity(big)
check("watchdog: the activity log is read from its tail", len(rows) == 2000 and rows[-1]["n"] == 19999, len(rows))
page = open(os.path.join(HOOKS, "agent-console.html"), encoding="utf-8").read()
check("console page: every add to the live list is followed by the limit",
      page.count("terminalEl.appendChild(") == page.count("terminalEl.children.length > 300"),
      (page.count("terminalEl.appendChild("), page.count("terminalEl.children.length > 300")))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
