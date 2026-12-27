#!/usr/bin/env python3
"""T-891: task lists show the tasks in the pipeline on top (running first, then queued); the others follow."""
import os, re, shutil, subprocess, sys, tempfile

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks", "agent-console-docs.html")
page = open(PAGE, encoding="utf-8").read()
fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)

# every task list sort (the ones that use rmRank) puts the pipeline first
sorts = [l for l in page.splitlines() if ".sort(" in l and "rmRank(" in l]
check("the five task lists sort by pipeRank before anything else (%d found)" % len(sorts),
      len(sorts) == 5 and all(-1 < l.find("pipeRank(") < l.find("rmRank(") for l in sorts))

node = shutil.which("node")
if not node:
    print("SKIP: node not installed")
    sys.exit(1 if fails else 0)
JS = r"""
const statusBucket = s => /^done/i.test(s) ? "done" : /^in progress/i.test(s) ? "active" : /^blocked/i.test(s) ? "blocked" : "todo";
const notRunning = id => id === "T-6";
const FIX = {sw: {"T-3": {running: false}, "T-4": {running: true}, "T-5": {running: false}, "T-6": {running: false}, "T-7": {running: false}}};
""" + "\n".join(re.search(r"^function %s\(t\)\{.*$" % n, page, re.M).group(0) for n in ("rmRank", "pipeRank")) + r"""
const rows = [["T-1", "In progress"], ["T-2", "To do"], ["T-3", "To do"], ["T-4", "To do"], ["T-5", "In progress - 10%"], ["T-6", "In progress"], ["T-7", "Done"]].map(x => ({id: x[0], status: x[1]}));
rows.sort((a, b) => pipeRank(a) - pipeRank(b) || rmRank(a) - rmRank(b));
process.stdout.write(rows.map(r => r.id).join(" "));
"""
with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "t.js")
    with open(src, "w", encoding="utf-8") as f:
        f.write(JS)
    out = subprocess.run([node, src], capture_output=True, text=True, check=True).stdout
# T-5 in progress and T-4 running, then queued (T-6 started but not running, T-3), then the rest; a done task stays last
check("running, queued, others: " + out, out == "T-5 T-4 T-6 T-3 T-1 T-2 T-7")
sys.exit(1 if fails else 0)
