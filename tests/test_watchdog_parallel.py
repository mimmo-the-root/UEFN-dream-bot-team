#!/usr/bin/env python3
"""pkg-391 / T-214: the watchdog starts the next Cod package by ready packages and free slots, not after 60 quiet minutes."""
import json
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import watchdog as W  # noqa: E402

PY = sys.executable.replace("\\", "/")
NOW = time.time()
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "relay/later", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, extra=""):
    with open(os.path.join(lab, "relay", folder, name), "w", newline="\n") as f:
        f.write("id: x\nworker: cod\ntitle: t\nrisk: low\nparallel: yes\n%sdo: job %s\n" % (extra, name))


def activity(lab, blocked=False, ago=30):
    row = {"time": "", "ts": int(NOW - ago), "event": "PostToolUse", "tool": "Bash", "ok": not blocked, "blocked": blocked, "reason": "", "pkg": "400-a"}
    with open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w", newline="\n") as f:
        f.write(json.dumps(row) + "\n")


def started(lab):
    return sorted(os.listdir(os.path.join(lab, "relay", "running")))


def cycle(lab, marker):
    cmd = '%s -c "import sys;open(sys.argv[1],\'a\').write(sys.argv[2])" %s {id}' % (PY, marker.replace("\\", "/"))
    return W.run(lab, run_cmd=cmd, now=NOW)


# 1. one package running with fresh activity + two ready in inbox -> a second run starts (one per cycle)
lab = mklab()
m = os.path.join(lab, "m.txt")
pkg(lab, "running", "400-a.md")
pkg(lab, "inbox", "401-b.md")
pkg(lab, "inbox", "402-c.md")
activity(lab, ago=30)
action, cod = cycle(lab, m)
check("1 running + fresh activity + 2 ready: second run starts", "401-b.md" in started(lab) and "started 401-b" in action, action)
check("one start per cycle", "402-c.md" not in started(lab), str(started(lab)))
check("log line states the reason", "free slot, 2 running of 5" in action, action)

# 2. five running -> none
lab = mklab()
for i in range(5):
    pkg(lab, "running", "41%d-r.md" % i)
pkg(lab, "inbox", "420-x.md")
activity(lab, ago=30)
action, cod = cycle(lab, os.path.join(lab, "m.txt"))
check("5 running: nothing starts", "420-x.md" not in started(lab), action)

# 3. a recent classifier block -> none
lab = mklab()
pkg(lab, "running", "430-a.md")
pkg(lab, "inbox", "431-b.md")
activity(lab, blocked=True, ago=60)
action, cod = cycle(lab, os.path.join(lab, "m.txt"))
check("recent block: nothing starts", "431-b.md" not in started(lab) and cod == "blocked", "%s %s" % (action, cod))

# 4. after: unmet -> none
lab = mklab()
pkg(lab, "running", "440-a.md")
pkg(lab, "inbox", "441-b.md", "after: 999\n")
activity(lab, ago=30)
action, cod = cycle(lab, os.path.join(lab, "m.txt"))
check("after: unmet: nothing starts", "441-b.md" not in started(lab), action)

# 5. nothing running and recent activity = an interactive session is working: no run is started behind it
lab = mklab()
pkg(lab, "inbox", "450-a.md")
activity(lab, ago=30)
action, cod = cycle(lab, os.path.join(lab, "m.txt"))
check("no package running + recent activity: still busy (interactive session)", "450-a.md" not in started(lab) and cod == "busy", "%s %s" % (action, cod))

# 6. the SLOW line stays for a quiet package but does not gate the start
lab = mklab()
pkg(lab, "running", "460-a.md")
pkg(lab, "inbox", "461-b.md")
activity(lab, ago=4 * 3600)
os.utime(os.path.join(lab, "logs", "cod-activity.jsonl"), (NOW - 4 * 3600, NOW - 4 * 3600))
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    p = os.path.join(lab, "logs", n)
    open(p, "w").write("{}")
    os.utime(p, (NOW - 4 * 3600, NOW - 4 * 3600))
action, cod = cycle(lab, os.path.join(lab, "m.txt"))
check("quiet package: SLOW line kept and next one starts", "SLOW 460-a" in action and "461-b.md" in started(lab), action)

print("test_watchdog_parallel: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
