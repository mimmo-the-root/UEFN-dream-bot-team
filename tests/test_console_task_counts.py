#!/usr/bin/env python3
"""T-877: the Architecture page said "0 in progress" while the tasks page said "9 running". Both now use console_state.task_counts.

The test builds one project state and compares what each page shows: the Architecture badges, and the line the tasks page
builds (its own JavaScript, run with node) from the answer of /task-counts.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import console_state as cs
import architecture_data as ad

NOW = 1796430000.0
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(name):
    with open(os.path.join(HOOKS, name), encoding="utf-8") as f:
        return f.read()


c = os.path.join(tempfile.mkdtemp(prefix="cs-counts-"), "Claude")
for sub in ("relay/inbox", "relay/running", "relay/done", "relay/lease", "docs", "logs"):
    os.makedirs(os.path.join(c, sub))
rows = [("T-101", "In progress - 10% - started", "R1"),    # live package, task number in the file name
        ("T-102", "In progress - 50%", "R1"),              # live package, task number only in the title
        ("T-103", "In progress - 80%", "R1"),              # nothing running
        ("T-104", "In progress - 80%", "R1"),              # package in running/ with no lease
        ("T-105", "In progress", "Later"),                 # backlog: not counted by either page
        ("T-106", "To do", "R1")]
write(os.path.join(c, "docs", "ROADMAP.md"), "| ID | Feature | Status | Release |\n|---|---|---|---|\n"
      + "".join("| %s | feat | %s | %s |\n" % r for r in rows))
write(os.path.join(c, "relay", "running", "201-t-101-a.md"), "id: pkg-201\ntitle: job\n")
write(os.path.join(c, "relay", "running", "202-b.md"), "id: pkg-202\ntitle: T-102 job\n")
write(os.path.join(c, "relay", "running", "203-t-104-c.md"), "id: pkg-203\ntitle: job\n")
write(os.path.join(c, "relay", "inbox", "204-t-106-d.md"), "id: pkg-204\n")
for num in ("201", "202"):
    write(os.path.join(c, "relay", "lease", num + ".json"), json.dumps(
        {"worker": "cod", "state": "running", "claimed_at": NOW - 60, "lease_until": NOW + 600, "cursor": {"moved_at": NOW - 30}, "pkg": num}))

tc = cs.task_counts(c, now=NOW)
check("shared numbers", (tc["running"], tc["queued"], tc["stale"], tc["in_progress"], tc["started_not_running"]) == (2, 1, 1, 4, 2), tc)
check("a marked row with no running package is started but not running", tc["started_not_running_ids"] == ["T-103", "T-104"], tc)

reg = {"hooks": [], "commands": [], "agents": [], "skills": [], "providers": [], "toolsets": [], "brain": {"agents": [], "skills": [], "status": ""}}
badges = ad.node_badges(c, reg, [], NOW)
arch = {"queued": r"(\d+) queued", "running": r"(\d+) running(?!\))", "stale": r"(\d+) stale"}
arch = {k: int(re.search(v, badges["relay"]["badge"]).group(1)) for k, v in arch.items()}
m = re.match(r"(\d+) in progress \((\d+) started, not running\)", badges["plan"]["badge"])
if m:
    arch.update(in_progress=int(m.group(1)), started_not_running=int(m.group(2)))

page = read("agent-console-docs.html")
server = read("agent-console-server.py")
check("tasks page reads /task-counts", 'fetch("/task-counts"' in page)
check("server answers /task-counts with the shared function", '== "/task-counts"' in server and "console_state.task_counts(" in server)
check("tasks page shows a not-running row as started, not running", 'label: "Started, not running"' in page)

node = shutil.which("node")
if not node:
    print("SKIP page line comparison: node not found")
else:
    js = page.split("/* taskCounts:start */")[1].split("/* taskCounts:end */")[0]
    line = subprocess.run([node, "-e", js + "\nprocess.stdout.write(taskCountsLine(%s))" % json.dumps(tc)],
                          capture_output=True, text=True, encoding="utf-8", timeout=30).stdout
    shown = {"running": r"(\d+) running ·", "queued": r"(\d+) queued", "stale": r"(\d+) stale",
             "in_progress": r"(\d+) in progress", "started_not_running": r"(\d+) started but not running"}
    shown = {k: int(re.search(v, line).group(1)) for k, v in shown.items() if re.search(v, line)}
    check("the Architecture page and the tasks page show the same numbers", shown == arch and len(shown) == 5, (arch, shown, line))
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script[^>]*>", page, re.S | re.I)
    bad = []
    for i, src in enumerate(scripts):
        p = os.path.join(os.path.dirname(c), "s%d.js" % i)
        write(p, src)
        r = subprocess.run([node, "--check", p], capture_output=True, text=True, timeout=30)
        if r.returncode:
            bad.append(r.stderr[-400:])
    check("the tasks page scripts still parse", scripts and not bad, bad)

print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
