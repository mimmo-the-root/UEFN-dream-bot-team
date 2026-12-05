#!/usr/bin/env python3
"""T-603 (2): progress % per task from ROADMAP/relay state (done/total) and a log of who (planner / Cod / OpenCode / owner) touched what and when."""
import json
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import console_state as cs

NOW = 1796430000
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


def mklab():
    claude = os.path.join(tempfile.mkdtemp(prefix="cs-prog-"), "Claude")
    for sub in ("relay/inbox", "relay/running", "relay/done", "relay/outbox", "relay/lease", "docs", "logs"):
        os.makedirs(os.path.join(claude, sub))
    return claude


def put(claude, rel, text, age=0):
    p = os.path.join(claude, *rel.split("/"))
    with open(p, "w", newline="\n") as f:
        f.write(text)
    os.utime(p, (NOW - age, NOW - age))
    return p


c = mklab()
put(c, "docs/ROADMAP.md",
    "# Roadmap\n\n| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
    "| T-601 | merge baseline | Done - 100% - sha abc | ok | P1 | R16 | k | s |\n"
    "| T-602 | clean up | To do | ok | P1 | R16 | k | s |\n"
    "| T-603 | console | In progress - 80% - merged abc; suite running | ok | P1 | R16 | k | s |\n"
    "| T-604 | split in packages | In progress | ok | P1 | R16 | k | s |\n"
    "| T-605 | blocked one | Blocked - waits | ok | P1 | R16 | k | s |\n"
    "| T-606 | later one | Later | ok | P1 | R16 | k | s |\n")
# T-604 has 4 packages: 2 done, 1 running (valid lease), 1 queued -> 2/4 = 50%
put(c, "relay/done/700-t-604-a-cod.md", "id: pkg-700\nworker: cod\n", age=500)
put(c, "relay/done/701-t-604-b-opencode.md", "id: pkg-701\nworker: opencode\n", age=400)
put(c, "relay/running/702-t-604-c-cod.md", "id: pkg-702\nworker: cod\n", age=300)
json.dump({"worker": "cod", "state": "running", "claimed_at": NOW - 60, "cursor": {"calls": 2, "commit": "", "moved_at": NOW - 60}},
          open(os.path.join(c, "relay", "lease", "702.json"), "w"))
put(c, "relay/inbox/703-t-604-d-cod.md", "id: pkg-703\nworker: cod\n", age=200)
put(c, "logs/task-status.log", "2026-12-04 20:50:20 T-603 -> In progress 80% - merged abc; suite running\n2026-12-04 20:51:00 T-601 -> Done 100% - sha abc\n")

p = cs.task_progress(c, now=NOW)
t = {x["id"]: x for x in p["tasks"]}
check("Done row = 100%", t["T-601"]["pct"] == 100 and t["T-601"]["state"] == "done", t["T-601"])
check("To do row with no packages = 0%", t["T-602"]["pct"] == 0 and t["T-602"]["state"] == "todo", t["T-602"])
check("packages decide the %: 2 done of 4 = 50", t["T-604"]["pct"] == 50 and (t["T-604"]["done"], t["T-604"]["total"]) == (2, 4) and t["T-604"]["source"] == "relay", t["T-604"])
check("a package running with a valid lease is counted as running, not done", t["T-604"]["running"] == 1, t["T-604"])
check("no packages: the % written in the roadmap status text is used and labeled as such", t["T-603"]["pct"] == 80 and t["T-603"]["source"] == "status-text", t["T-603"])
check("blocked and later are named, 0%", t["T-605"]["state"] == "blocked" and t["T-606"]["state"] == "later" and t["T-605"]["pct"] == 0, (t["T-605"], t["T-606"]))
check("overall = done tasks / total tasks (1/6), not the average of guesses", (p["done"], p["total"]) == (1, 6) and p["pct"] == 17, p)
check("the console version of the numbers has no None / NaN", "None" not in json.dumps(p["summary"]) and "NaN" not in json.dumps(p), p["summary"])

# an empty / missing roadmap does not crash and does not show 100%
e = cs.task_progress(os.path.join(tempfile.mkdtemp(prefix="cs-prog-none-"), "Claude"), now=NOW)
check("missing ROADMAP: zero tasks, pct 0, no crash", (e["total"], e["done"], e["pct"]) == (0, 0, 0), e)

# ---- the touch log: who touched what and when
log = cs.touch_log(c, now=NOW, limit=50)
who = {(r["who"], r["ref"]) for r in log}
check("planner wrote the queued package", ("planner", "703-t-604-d-cod") in who, sorted(who))
check("Cod has the running one", ("Cod", "702-t-604-c-cod") in who, sorted(who))
check("OpenCode closed its package", ("OpenCode", "701-t-604-b-opencode") in who, sorted(who))
check("roadmap status flips come from task-status.log: Done = planner", any(r["who"] == "planner" and r["ref"] == "T-601" for r in log), log)
check("newest first and every row has when + what", all(r["ts"] and r["what"] for r in log) and [r["ts"] for r in log] == sorted((r["ts"] for r in log), reverse=True), log)

# the owner's own touches are written, not guessed
cs.log_touch(c, "owner", "approved the release gate", "R16", ts=NOW - 10)
cs.log_touch(c, "somebody else", "x", "y", ts=NOW - 5)     # unknown author is refused (kept out of the log), never invented as owner
log = cs.touch_log(c, now=NOW, limit=50)
check("owner touch is in the log with the owner's words", any(r["who"] == "owner" and r["ref"] == "R16" and "approved" in r["what"] for r in log), log)
check("unknown author is refused", not any(r["ref"] == "y" for r in log), log)
check("log file is plain jsonl in logs/", os.path.isfile(os.path.join(c, "logs", "touch-log.jsonl")))
check("limit is honoured", len(cs.touch_log(c, now=NOW, limit=3)) == 3)

print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
