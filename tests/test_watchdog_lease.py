#!/usr/bin/env python3
"""Integration tests for pkg-300 / T-234: the watchdog, the orchestrator and the hook use relay_lease. Temp dirs only."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import relay_lease as rl  # noqa: E402
import watchdog as W  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "relay/lease", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, worker="cod", parallel=False):
    # T-696: relay_plan (pkg-494) starts a second package next to a running one only when both say `parallel: yes`.
    with open(os.path.join(lab, "relay", folder, name), "w", newline="\n") as f:
        f.write("id: x\nworker: %s\ntitle: t\ndo: do the thing\nrisk: low\n%s" % (worker, "parallel: yes\n" if parallel else ""))


def where(lab, name):
    return [d for d in ("inbox", "running", "done", "abandoned") if os.path.isfile(os.path.join(lab, "relay", d, name))]


NOW = time.time()
PY = sys.executable.replace("\\", "/")

# 1. watchdog dry run: a lease with a frozen cursor is reported exactly once
lab = mklab()
pkg(lab, "running", "340-a.md")
rl.claim(lab, "340-a.md", "cod", pid=1, now=NOW - 1500)   # 25 min ago, cursor never moved
r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "watchdog.py"), "--lab", lab, "--dry-run", "--run-cmd", PY + " -c pass"],
                   capture_output=True, text=True, timeout=30)
check("dry run: exit 0", r.returncode == 0, r.stderr)
text = open(os.path.join(lab, "logs", "watchdog.log"), encoding="utf-8").read()
check("dry run: frozen lease reported exactly once", text.count("would requeue 340-a") == 1, text)
check("dry run: nothing moved", where(lab, "340-a.md") == ["running"])

# 2. a live lease is left alone, a frozen one is requeued once by run()
lab = mklab()
pkg(lab, "running", "341-live.md", parallel=True)
pkg(lab, "running", "342-frozen.md", parallel=True)
rl.claim(lab, "341-live.md", "cod", pid=1, now=NOW - 120)
rl.claim(lab, "342-frozen.md", "cod", pid=1, now=NOW - 1500)
action, cod = W.run(lab, run_cmd=PY + " -c pass", now=NOW)
check("run: live lease stays in running", where(lab, "341-live.md") == ["running"], action)
check("run: frozen lease is requeued", "requeued 342-frozen" in action, action)
# T-214: the requeued package has a free slot, so it is started again in the same cycle (new lease, attempt 2)
check("run: requeued package restarted with attempt 2", rl.read_lease(lab, "342-frozen.md").get("attempt") == 2, str(rl.read_lease(lab, "342-frozen.md")))

# 3. the 2026-11-25 16:36 case: started by the watchdog, the lease is alive, so a requeue pass does not touch it
lab = mklab()
pkg(lab, "inbox", "343-a.md")
fake = "%s -c pass" % PY
W.run(lab, run_cmd=fake, now=NOW)
check("start: lease written at claim", os.path.isfile(os.path.join(lab, "relay", "lease", "343.json")))
check("start: package moved to running", where(lab, "343-a.md") == ["running"])
action, _ = W.run(lab, run_cmd=fake, now=NOW + 9)
check("9 s later: package still in running", where(lab, "343-a.md") == ["running"], action)

# 4. the hook renews only the Cod package whose run token it carries
lab = mklab()
pkg(lab, "running", "344-a.md")
pkg(lab, "running", "345-oc.md", worker="opencode")
lease = rl.claim(lab, "344-a.md", "cod", pid=1, now=NOW, session="s344", token="tok344")
env = dict(os.environ, UEFN_LAB=lab, UEFN_COD_SAY="0", UEFN_PACKAGE_ID="344-a", COD_PACKAGE_ID="344-a",
           UEFN_RUN_TOKEN="tok344", CLAUDE_SESSION_ID="s344", UEFN_WORKER="cod")
payload = json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_response": {}})
for _ in range(2):
    subprocess.run([sys.executable, os.path.join(HOOKS, "cod_activity.py")], input=payload, text=True, env=env, timeout=30)
ls = rl.read_lease(lab, "344-a.md")
check("hook: lease cursor advanced twice", ls.get("cursor", {}).get("calls") == 2, str(ls))
check("hook: OpenCode package not touched", rl.read_lease(lab, "345-oc.md") == {})
other = dict(env, UEFN_RUN_TOKEN="someone-else", CLAUDE_SESSION_ID="other-chat")
subprocess.run([sys.executable, os.path.join(HOOKS, "cod_activity.py")], input=payload, text=True, env=other, timeout=30)
check("hook: another session cannot renew the lease", rl.read_lease(lab, "344-a.md")["cursor"]["calls"] == 2)
stop = json.dumps({"hook_event_name": "Stop"})
subprocess.run([sys.executable, os.path.join(HOOKS, "cod_activity.py")], input=stop, text=True, env=env, timeout=30)
check("hook: a Stop event is not progress", rl.read_lease(lab, "344-a.md")["cursor"]["calls"] == 2)

# 5. C2/T-287: a package with no lease has no owner, whatever worker wrote it
lab = mklab()
pkg(lab, "running", "346-oc.md", worker="opencode")
seen = {}
rl.requeue_orphans(lab, NOW, seen)
out = rl.requeue_orphans(lab, NOW + 5000, seen)
check("orphan: OpenCode package is requeued too", len(out) == 1 and where(lab, "346-oc.md") == ["inbox"], str(out))

# 6. the lab-wide lock: a second cycle (another live pid) does nothing
lab = mklab()
pkg(lab, "inbox", "347-a.md")
holder = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"])
try:
    with open(rl.cycle_lock_path(lab), "w") as f:
        json.dump({"pid": holder.pid, "ts": time.time()}, f)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "watchdog.py"), "--lab", lab, "--run-cmd", PY + " -c pass"],
                       capture_output=True, text=True, timeout=30, env={k: v for k, v in os.environ.items() if k != "UEFN_CYCLE_LOCK_PID"})
    check("lock: second watchdog cycle refused", "lock" in r.stdout and where(lab, "347-a.md") == ["inbox"], r.stdout + r.stderr)
    env2 = dict(os.environ, UEFN_CYCLE_LOCK_PID=str(holder.pid))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "watchdog.py"), "--lab", lab, "--run-cmd", PY + " -c pass"],
                       capture_output=True, text=True, timeout=30, env=env2)
    check("lock: a child of the holder (guardian) runs", where(lab, "347-a.md") == ["running"], r.stdout + r.stderr)
    check("lock: child does not delete the holder's lock", os.path.isfile(rl.cycle_lock_path(lab)))
finally:
    holder.kill()

# 7. orchestrator: a live lease is never carried to later
import orchestrate as O  # noqa: E402
lab = mklab()
os.makedirs(os.path.join(lab, "docs"))
pkg(lab, "running", "100-t-001-stuck.md")
old = NOW - 3 * 3600
os.utime(os.path.join(lab, "relay", "running", "100-t-001-stuck.md"), (old, old))
rl.claim(lab, "100-t-001-stuck.md", "cod", pid=1, now=NOW - 60)
rows = [{"id": 1, "text": "| T-001 | task | In progress | acc | P1 | P0-R1 | feature | src |", "status": "In progress", "release": "P0-R1", "status_cell": "In progress"}]
moves, problems = O.carry_over_stale(lab, os.path.join(lab, "no-repo"), rows, ["P0-R1", "P0-R2"], NOW, None, True)
check("orchestrate: live lease is not carried over", moves == [], str(moves))
rl.claim(lab, "100-t-001-stuck.md", "cod", pid=1, now=NOW - 3 * 3600)
moves, problems = O.carry_over_stale(lab, os.path.join(lab, "no-repo"), rows, ["P0-R1", "P0-R2"], NOW, None, True)
check("orchestrate: a dead lease falls back to the old 2 h rule", len(moves) == 1, str((moves, problems)))

# 8. C2: an OpenCode tool call renews the wake lease and names its worker in the activity row
lab = mklab()
pkg(lab, "running", "348-oc.md", worker="opencode")
pkg(lab, "running", "349-cod.md")   # T-696: the Cod package an OpenCode call must NOT renew (pkg-505: a worker renews only its OWN packages)
env = dict(os.environ, UEFN_LAB=lab, UEFN_COD_SAY="0", UEFN_WORKER="opencode")
payload = json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_response": {}})
for _ in range(2):
    subprocess.run([sys.executable, os.path.join(HOOKS, "cod_activity.py")], input=payload, text=True, env=env, timeout=30)
wake = rl.read_lease(lab, "oc-wake")
check("C2 hook: oc-wake cursor advanced twice", wake.get("cursor", {}).get("calls") == 2, str(wake))
rowpath = os.path.join(lab, "logs", "cod-activity.jsonl")
row = json.loads(open(rowpath, encoding="utf-8").read().splitlines()[-1])
check("C2 hook: activity row names the worker", row.get("worker") == "opencode", str(row))
check("C2 hook: OpenCode call does not renew Cod packages", rl.read_lease(lab, "349-cod.md") == {}, str(rl.read_lease(lab, "349-cod.md")))
check("C2 hook: OpenCode call renews its own package", rl.read_lease(lab, "348-oc.md").get("worker") == "opencode", str(rl.read_lease(lab, "348-oc.md")))

# 9. C2: wake freshness comes from the lease cursor, not the heartbeat file
lab = mklab()
pkg(lab, "inbox", "349-oc.md", worker="opencode")
hb = os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")
with open(hb, "w", newline="\n") as f:
    f.write("state: idle\nlast_poll: now\n")
W.save_oc_registry(lab, {}, {"worker": "opencode", "pid": os.getpid(), "cursor": {"moved_at": NOW - 60}})
r = W.wake_opencode(lab, NOW, {}, PY + " -c pass", 5, True)
check("C2 wake: a moving cursor keeps the live wake", r == "", r)
W.save_oc_registry(lab, {}, {"worker": "opencode", "pid": os.getpid(), "cursor": {"moved_at": NOW - 1500}})
r = W.wake_opencode(lab, NOW, {}, PY + " -c pass", 5, True)
check("C2 wake: a frozen cursor is replaced", "would replace frozen" in r, r)
lab3 = mklab()
pkg(lab3, "inbox", "350-oc.md", worker="opencode")
hb3 = os.path.join(lab3, "relay", "outbox", "HEARTBEAT-opencode.md")
with open(hb3, "w", newline="\n") as f:
    f.write("state: idle\nlast_poll: now\n")
r = W.wake_opencode(lab3, NOW, {}, PY + " -c pass", 5, True)
check("C2 wake: a fresh heartbeat alone never blocks a wake", "would wake" in r, r)

print("test_watchdog_lease: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
