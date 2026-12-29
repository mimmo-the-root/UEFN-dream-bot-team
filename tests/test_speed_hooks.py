#!/usr/bin/env python3
"""T-1038, T-1039: the playtest check runs in the background and only for a real stop call; the session start hook only hands
its work over. Temp projects and a stand-in `claude`; no real agent, server or browser is started."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
SLEEP = 4
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make():
    project = tempfile.mkdtemp(prefix="t1038-")
    hooks = os.path.join(project, "Claude", "hooks")
    os.makedirs(hooks)
    os.makedirs(os.path.join(project, "Claude", "logs"))
    return project, hooks


if os.name != "nt":
    print("ok    skipped (PowerShell hooks)")
    sys.exit(0)

# playtest check
project, hooks = make()
shutil.copy(os.path.join(HOOKS, "after-playtest.ps1"), hooks)
bin_dir = tempfile.mkdtemp(prefix="t1038-bin-")
marker = os.path.join(project, "claude-calls.txt")
open(os.path.join(bin_dir, "claude.cmd"), "w").write('@echo off\r\necho call>>"%s"\r\nping -n %d 127.0.0.1 >nul\r\n' % (marker, SLEEP + 1))
env = dict(os.environ, CLAUDE_PROJECT_DIR=project, PATH=bin_dir + os.pathsep + os.environ["PATH"])


def playtest(payload):
    start = time.time()
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(hooks, "after-playtest.ps1")],
                   input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=120)
    return time.time() - start


def calls():
    return len(open(marker).read().split()) if os.path.isfile(marker) else 0


playtest({"tool_name": "mcp__unreal-mcp__ObjectToolset_GetProperties", "tool_input": {"path": "x"},
          "tool_response": {"text": "the log says StopGame and stop_session"}})
time.sleep(2)
check("words that are only in a tool result start nothing", calls() == 0, calls())
for label, payload in (("direct tool", {"tool_name": "mcp__unreal-mcp__ValkyrieFortniteToolset_SessionToolset_StopSession", "tool_input": {}}),
                       ("call_tool", {"tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"toolset_name": "SessionToolset", "tool_name": "StopGame"}})):
    if os.path.isfile(marker):
        os.remove(marker)
    took = playtest(payload)
    check("%s: the hook returns at once (%.1f s; before: %d s and more)" % (label, took, 3 * SLEEP), took < SLEEP + 2, took)
    end = time.time() + 60
    while calls() < 3 and time.time() < end:
        time.sleep(0.5)
    check("%s: the three agents run in the background" % label, calls() == 3, calls())
    time.sleep(SLEEP + 1)

# session start: the hook only hands the work to the hidden worker
ps1 = open(os.path.join(HOOKS, "session-start-reminder.ps1"), encoding="utf-8-sig").read()
project, hooks = make()
shutil.copy(os.path.join(HOOKS, "session-start-reminder.ps1"), hooks)
open(os.path.join(hooks, "agent-console.html"), "w").write("<html></html>")
# a stand-in worker step: the real console code is replaced by a slow marker
head, rest = ps1.split("# T-1039 worker begin", 1)
_work, tail = rest.split("# T-1039 worker end", 1)
done = os.path.join(project, "worker-done.txt")
open(os.path.join(hooks, "session-start-reminder.ps1"), "w", encoding="utf-8-sig").write(
    head + "Start-Sleep -Seconds %d\n    Set-Content -LiteralPath '%s' -Value ok" % (SLEEP * 2, done) + tail)
env = dict(os.environ, CLAUDE_PROJECT_DIR=project)
env.pop("UEFN_KIT_HEADLESS", None)
env.pop("CLAUDE_CODE_ENTRYPOINT", None)
start = time.time()
out = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(hooks, "session-start-reminder.ps1")],
                     capture_output=True, text=True, env=env, timeout=60).stdout
took = time.time() - start
check("session start: the hook ends in %.1f s, long before the slow work (%d s)" % (took, SLEEP * 2), took < SLEEP * 2 - 1, took)
check("session start: it still tells the session about the console", "Agent Console" in out, out[:200])
end = time.time() + 40
while not os.path.isfile(done) and time.time() < end:
    time.sleep(0.5)
check("session start: the hidden worker does the console work", os.path.isfile(done))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
