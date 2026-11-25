#!/usr/bin/env python3
"""pkg-304 / T-238: a package enters running/ only if relay_plan would start it; a wake that starts nothing says why;
a guardian cycle can integrate a branch. Temp dirs and temp repos only."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import watchdog as W  # noqa: E402
import relay_lease as rl  # noqa: E402
import pipeline_guardian as G  # noqa: E402

fails = []
PY = sys.executable.replace("\\", "/")


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "relay/later", "logs", "plan", "docs"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, extra="", worker="cod"):
    with open(os.path.join(lab, "relay", folder, name), "w", newline="\n") as f:
        f.write("id: x\nworker: %s\ntitle: t\nrisk: low\n%sdo: do it\n" % (worker, extra))


def where(lab, name):
    return [d for d in ("inbox", "running", "done", "later") if os.path.isfile(os.path.join(lab, "relay", d, name))]


NOW = time.time()
MARK = "import sys;open(sys.argv[1],'w').write('ran')"

# 1. unmet after: is never claimed (the 302 case)
lab = mklab()
marker = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "302-b.md", "after: 300\n")
action, cod = W.run(lab, run_cmd='%s -c "%s" %s' % (PY, MARK, marker.replace("\\", "/")), now=NOW)
check("unmet after: stays in inbox", where(lab, "302-b.md") == ["inbox"], action)
check("unmet after: the log says why", "relay_plan starts nothing" in action and "after 300" in action, action)
prob = open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), encoding="utf-8").read()
check("unmet after: one PROBLEMS line with the reason", prob.count("302") == 1 and "after 300" in prob, prob)
W.run(lab, run_cmd='%s -c "%s" %s' % (PY, MARK, marker.replace("\\", "/")), now=NOW + 60)
check("unmet after: no second PROBLEMS line within 30 min", open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), encoding="utf-8").read().count("302") == 1)
time.sleep(0.3)
check("unmet after: the run command never started", not os.path.exists(marker))

# 1b. once the dependency is done the package is claimed
pkg(lab, "done", "300-a.md")
W.run(lab, run_cmd='%s -c "%s" %s' % (PY, MARK, marker.replace("\\", "/")), now=NOW + 4000)
check("after: met -> claimed", where(lab, "302-b.md") == ["running"])

# 1c. a startable package behind a blocked one is claimed (the blocked one does not hold the queue)
lab = mklab()
pkg(lab, "inbox", "310-blocked.md", "after: 999\n")
pkg(lab, "inbox", "311-free.md")
W.run(lab, run_cmd='%s -c pass' % PY, now=NOW)
check("free package claimed past a blocked one", where(lab, "311-free.md") == ["running"] and where(lab, "310-blocked.md") == ["inbox"])

# 2. OpenCode wake with nothing startable says why and does not wake
lab = mklab()
pkg(lab, "inbox", "320-oc.md", "after: 300\n", worker="opencode")
oc_marker = os.path.join(lab, "oc.txt")
st = {}
out = W.wake_opencode(lab, NOW, st, '%s -c "%s" %s' % (PY, MARK, oc_marker.replace("\\", "/")), 10, False)
check("wake with start=[] logs the reason", "relay_plan starts nothing" in out and "after 300" in out, out)
time.sleep(0.3)
check("wake with start=[] starts nothing", not os.path.exists(oc_marker))
check("wake with start=[] writes one PROBLEMS line", open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), encoding="utf-8").read().count("opencode") == 1)

# 3. an ownerless package whose after: is unmet goes back to later/, not inbox/
lab = mklab()
pkg(lab, "running", "330-a.md", "after: 300\n")
pkg(lab, "running", "331-b.md")
seen = {}
rl.requeue_orphans(lab, NOW, seen)
out = rl.requeue_orphans(lab, NOW + 700, seen)
check("orphan with unmet after: -> later/", where(lab, "330-a.md") == ["later"], str(out))
check("orphan without after: -> inbox/", where(lab, "331-b.md") == ["inbox"], str(out))
pkg(lab, "running", "332-c.md", "after: 331\n")
rl.claim(lab, "332-c.md", "cod", pid=1, now=NOW - 5000)
rl.expire_leases(lab, NOW)
check("dead lease with unmet after: -> later/", where(lab, "332-c.md") == ["later"])

# 4. a guardian cycle integrates one fake r1 branch in a temp repo
base = tempfile.mkdtemp(prefix="claim-plan-")
repo = os.path.join(base, "repo")
os.makedirs(repo)


def git(*a):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True)
    assert p.returncode == 0, (a, p.stderr)


subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
open(os.path.join(repo, "a.txt"), "w", newline="\n").write("a\n")
git("add", "-A")
git("commit", "-q", "-m", "init")
git("checkout", "-q", "-B", "r1/pkg-777", "main")
open(os.path.join(repo, "new.txt"), "w", newline="\n").write("n\n")
git("add", "-A")
git("commit", "-q", "-m", "T-777: new package")
git("checkout", "-q", "main")
lab = mklab()
open(os.path.join(lab, "docs", "ROADMAP.md"), "w", newline="\n").write(
    "| ID | Task | Status | Acceptance | Prio | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
    "| T-777 | task | In progress | acc | P1 | P0-R1 | feature | src |\n")
integ = '%s %s/tools/integrate.py --repo %s --target main --lab %s --test-cmd "%s -c pass" --json' % (PY, ROOT.replace("\\", "/"), repo.replace("\\", "/"), lab.replace("\\", "/"), PY)
comp = {"name": "orchestrate", "cmd": [sys.executable, os.path.join(ROOT, "tools", "orchestrate.py"), "--lab", lab, "--repo", repo, "--target", "main", "--integrate-cmd", integ]}
res = G.run_cycle(lab, 1, [comp], logger=lambda m: None)
check("guardian cycle ran the orchestrator", res and res[0]["result"] == "ok", str(res))
tree = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", "main"], capture_output=True, text=True).stdout
check("guardian cycle integrated the fake branch into main", "new.txt" in tree, tree)

print("test_claim_follows_plan: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
