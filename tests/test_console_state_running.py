#!/usr/bin/env python3
"""T-603 (4): the console counted 114 tasks 'running' while relay/running held 2 packages (126 lease files, ~100 expired).

Measured root cause: the console's "in progress" number is read from ROADMAP.md status text (104 rows of the live
project still say "In progress - 80% - merged ...; suite running"), not from the relay. Lease files were never counted
by the console, but the rule is pinned here anyway: "running" = a package present in relay/running with a valid
(not expired) lease; lease files without a package, expired leases, and stale ROADMAP text never count.
"""
import json
import os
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


def mklab():
    root = tempfile.mkdtemp(prefix="cs-run-")
    claude = os.path.join(root, "Claude")
    for sub in ("relay/inbox", "relay/running", "relay/done", "relay/outbox", "relay/lease", "docs", "logs"):
        os.makedirs(os.path.join(claude, sub))
    return claude


def pkg(claude, state, name, worker="cod"):
    with open(os.path.join(claude, "relay", state, name), "w", newline="\n") as f:
        f.write("id: pkg-%s\nworker: %s\ndo: job\n" % (name[:3], worker))


def lease(claude, num, worker="cod", moved_ago=60, state="running"):
    d = {"worker": worker, "state": state, "claimed_at": NOW - moved_ago - 5, "lease_until": NOW - moved_ago + 600,
         "cursor": {"calls": 3, "commit": "", "moved_at": NOW - moved_ago}, "pkg": num}
    with open(os.path.join(claude, "relay", "lease", "%s.json" % num), "w", newline="\n") as f:
        json.dump(d, f)


c = mklab()
# 2 packages in running/: 663 has a live lease, 664 an expired one (cursor moved 3 h ago)
pkg(c, "running", "663-t-603-cod.md")
pkg(c, "running", "664-t-604-cod.md")
lease(c, "663", moved_ago=60)
lease(c, "664", moved_ago=3 * 3600)
# 100 stale lease files with NO package anywhere (the owner's ~100 expired leases)
for i in range(100, 200):
    lease(c, "%03d" % i, moved_ago=5 * 86400)
# 3 leases that belong to packages already in done/ and one in inbox
for i in (300, 301, 302):
    pkg(c, "done", "%d-t-%d-cod.md" % (i, i))
    lease(c, str(i), moved_ago=60)           # a leftover LIVE-looking lease of a finished package must not count as running
pkg(c, "inbox", "310-t-310-cod.md")
lease(c, "310", moved_ago=60)                # lease on a package that is only queued: still not running
pkg(c, "inbox", "311-t-311-opencode.md", worker="opencode")
n = cs.relay_counts(c, now=NOW)
check("running = 1 (only 663: present + valid lease)", n["running"] == 1, n)
check("expired-lease package is reported apart, not as running", n["stale_running"] == 1 and "664-t-604-cod" in n["stale_running_ids"][0], n)
check("inbox counts package files only (310, 311)", n["inbox"] == 2, n)
check("done counts package files only (300-302)", n["done"] == 3, n)
check("126-style lease pile is reported as expired leases, never as tasks", n["leases_total"] == 106 and n["leases_expired"] == 101, n)
check("per worker", n["by_worker"]["cod"]["running"] == 1 and n["by_worker"]["opencode"]["running"] == 0, n)

# a package in running/ with NO lease file at all is not running either (nobody owns it)
pkg(c, "running", "665-t-605-cod.md")
n = cs.relay_counts(c, now=NOW)
check("running package without a lease: not running, stale", n["running"] == 1 and n["stale_running"] == 2, n)

# worker TTL: opencode 20 min, cod 10 min
pkg(c, "running", "666-t-606-opencode.md", worker="opencode")
lease(c, "666", worker="opencode", moved_ago=15 * 60)
n = cs.relay_counts(c, now=NOW)
check("opencode lease moved 15 min ago is still valid (TTL 20)", n["running"] == 2 and n["by_worker"]["opencode"]["running"] == 1, n)
lease(c, "666", worker="opencode", moved_ago=25 * 60)
n = cs.relay_counts(c, now=NOW)
check("opencode lease moved 25 min ago is expired", n["running"] == 1, n)

# the console's own badge: the Architecture 'relay' node says 1 running, not 2 / not 104
roadmap = "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
for i in range(104):
    roadmap += "| T-%03d | feat | In progress - 80%% - merged abc; suite running | ok | P1 | R1 | k | s |\n" % (100 + i)
with open(os.path.join(c, "docs", "ROADMAP.md"), "w", newline="\n") as f:
    f.write(roadmap)
badges = ad.node_badges(c, {"hooks": [], "commands": [], "agents": [], "skills": [], "providers": [], "toolsets": [], "brain": {"agents": [], "skills": [], "status": ""}}, [], NOW)
check("relay badge counts only valid-lease running", "· 1 running" in badges["relay"]["badge"], badges["relay"])
check("plan badge never shows 104 stale rows as running (T-877: they are started, not running)", badges["plan"]["badge"].startswith("104 in progress (104 started, not running)"), badges["plan"])
import queue_depth as qd
q = qd.payload(c, now=NOW)["workers"]
check("Cod/OpenCode cards: running counts valid leases only (cod 663 yes; 664, 665 expired/none)", q["cod"]["running"] == 1 and q["cod"]["stale_running"] == 2, q["cod"])
print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
