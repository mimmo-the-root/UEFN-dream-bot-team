#!/usr/bin/env python3
"""T-603: the console server serves the new numbers (/console-state, /uefn-mcp-map numbers, /architecture baseline) and the pages show them."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
SERVER = os.path.join(HOOKS, "agent-console-server.py")
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


root = tempfile.mkdtemp(prefix="cs-wire-")
lab = os.path.join(root, "Claude")
for sub in ("relay/inbox", "relay/running", "relay/done", "relay/outbox", "relay/lease", "logs", "docs", "plan/telemetry/mcp-battery-2026-12-04"):
    os.makedirs(os.path.join(lab, *sub.split("/")))
now = time.time()
open(os.path.join(lab, "plan", "RELEASE-BUILD.json"), "w").write(json.dumps({"base": "1.124.60", "build": 9, "tip": "4c45ebf"}))
open(os.path.join(lab, "relay", "running", "663-t-603-cod.md"), "w").write("id: pkg-663\nworker: cod\n")
open(os.path.join(lab, "relay", "running", "664-t-604-cod.md"), "w").write("id: pkg-664\nworker: cod\n")
json.dump({"worker": "cod", "state": "running", "claimed_at": now - 9, "cursor": {"calls": 1, "commit": "", "moved_at": now - 9}}, open(os.path.join(lab, "relay", "lease", "663.json"), "w"))
json.dump({"worker": "cod", "state": "running", "claimed_at": now - 99999, "cursor": {"calls": 1, "commit": "", "moved_at": now - 99999}}, open(os.path.join(lab, "relay", "lease", "664.json"), "w"))
open(os.path.join(lab, "docs", "ROADMAP.md"), "w").write("| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n| T-603 | c | In progress - 80% - x | a | P1 | R | k | s |\n")

sys.path.insert(0, HOOKS)
import console_state as cs
import architecture_data as ad
p = ad.payload(lab, since=3600, now=int(now), map_path=os.path.join(HOOKS, "architecture.json"))
check("architecture payload carries the baseline text", p["baseline"]["text"] == "1.124.60 build 9 · tip 4c45ebf", p.get("baseline"))
check("architecture payload carries the progress summary", p["progress"]["total"] == 1 and "tasks done" in p["progress"]["summary"], p.get("progress"))

sock = socket.socket()
sock.bind(("127.0.0.1", 0))
port = sock.getsockname()[1]
sock.close()
env = dict(os.environ, UEFN_FAB_LAB=root, UEFN_KIT_NO_CONSOLE="1", KIT_GLOBAL_SETTINGS=os.path.join(root, "global.json"))
server = subprocess.Popen([sys.executable, SERVER, str(port)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
base = "http://127.0.0.1:%d" % port
try:
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/session", timeout=1).close()
            break
        except Exception:
            time.sleep(0.2)
    else:
        raise AssertionError("server did not start")
    st = json.loads(urllib.request.urlopen(base + "/console-state", timeout=10).read().decode("utf-8"))
    check("/console-state answers ok", st.get("ok") is True, st)
    check("/console-state: baseline", st["baseline"]["text"] == "1.124.60 build 9 · tip 4c45ebf", st.get("baseline"))
    check("/console-state: running = 1 (663), the expired 664 is stale", st["relay"]["running"] == 1 and st["relay"]["stale_running"] == 1, st["relay"])
    check("/console-state: progress and touch log are there", st["progress"]["total"] == 1 and isinstance(st["touch_log"], list) and st["touch_log"], st["progress"])
    check("/console-state: mcp says no live call, never zeros", st["mcp"]["proven"] is None and "no live call recorded" in st["mcp"]["text"], st["mcp"])
    # (the server reads the kit's own folder for /architecture, so the badge is checked on the same payload function in-process)
    check("architecture relay badge: 1 running, 1 stale", "1 running" in p["nodes"]["relay"]["badge"] and "1 stale" in p["nodes"]["relay"]["badge"], p["nodes"]["relay"])
    flow = urllib.request.urlopen(base + "/flow", timeout=10).read().decode("utf-8")
    check("the Flow page shows Baseline and Tasks done", '"Baseline"' in flow and "P.baseline" in flow and "Tasks done" in flow)
    skills = urllib.request.urlopen(base + "/skills", timeout=10).read().decode("utf-8")
    check("the Skills page counts the tools from one source only", "m.numbers.text" not in skills and "tool_states" in skills)
finally:
    server.terminate()
    try:
        server.wait(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()
print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
