#!/usr/bin/env python3
"""Tests for relay_lease.py (pkg-300 / T-234): lab-wide cycle lock, lease claim/renew/expiry, abandoned/ and the owner alert.
Temp dirs only."""
import json
import os
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import relay_lease as rl  # noqa: E402

os.environ.pop("UEFN_CYCLE_LOCK_PID", None)  # the lock test owns this variable; a guardian may have set it in the shell

NOW = 1_800_000_000.0
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make_lab():
    lab = tempfile.mkdtemp(prefix="lease_")
    for d in ("inbox", "running", "done", "outbox", "lease"):
        os.makedirs(os.path.join(lab, "relay", d))
    os.makedirs(os.path.join(lab, "logs"))
    os.makedirs(os.path.join(lab, "plan"))
    return lab


def put(lab, folder, name, worker=None):
    p = os.path.join(lab, "relay", folder, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-x\n" + ("worker: %s\n" % worker if worker else "") + "do: x\n")
    return p


def exists(lab, folder, name):
    return os.path.isfile(os.path.join(lab, "relay", folder, name))


# 1. lab-wide cycle lock
lab = make_lab()
check("lock: first acquire wins", rl.acquire_cycle_lock(lab, pid=os.getpid()) is True)
check("lock: second acquire from another live pid refused", rl.acquire_cycle_lock(lab, pid=os.getpid() + 1, alive=lambda p: True) is False)
check("lock: same pid is re-entrant", rl.acquire_cycle_lock(lab, pid=os.getpid()) is True)
os.environ["UEFN_CYCLE_LOCK_PID"] = str(os.getpid())
check("lock: child of the holder passes", rl.acquire_cycle_lock(lab, pid=99999991, alive=lambda p: True) is True)
del os.environ["UEFN_CYCLE_LOCK_PID"]
rl.release_cycle_lock(lab, pid=os.getpid())
check("lock: released", not os.path.exists(rl.cycle_lock_path(lab)))
with open(rl.cycle_lock_path(lab), "w") as f:
    json.dump({"pid": 424242, "ts": NOW}, f)
check("lock: dead pid is reclaimed", rl.acquire_cycle_lock(lab, pid=os.getpid(), alive=lambda p: False) is True)

# 2. claim writes a lease with every field
lab = make_lab()
put(lab, "running", "300-a.md")
ls = rl.claim(lab, "300-a.md", "cod", pid=4242, session="s1", now=NOW)
disk = rl.read_lease(lab, "300-a.md")
for k in ("worker", "pid", "session", "token", "claimed_at", "lease_until", "attempt", "cursor"):
    check("claim: field %s" % k, k in disk)
check("claim: attempt 1", disk["attempt"] == 1)
check("claim: lease_until = claimed + 10 min for cod", abs(disk["lease_until"] - (NOW + 600)) < 1)
check("claim: opencode limit is 20 min", rl.limit_min("opencode") == 20)
check("claim: lease file path is relay/lease/300.json", os.path.isfile(os.path.join(lab, "relay", "lease", "300.json")))

# 3. renew: cursor moves -> alive; frozen cursor -> expires
rl.renew(lab, "300-a.md", now=NOW + 300)
check("renew: alive 5 min after claim", rl.is_alive(rl.read_lease(lab, "300-a.md"), NOW + 300 + 590))
check("renew: dead 11 min after the last cursor move", not rl.is_alive(rl.read_lease(lab, "300-a.md"), NOW + 300 + 601))
before = rl.read_lease(lab, "300-a.md")["cursor"]["calls"]
rl.renew(lab, "300-a.md", now=NOW + 400, moved=False)
d = rl.read_lease(lab, "300-a.md")
check("renew: an event that does not move the cursor does not extend the lease", d["cursor"]["calls"] == before and abs(d["lease_until"] - (NOW + 300 + 600)) < 1)
rl.renew(lab, "300-a.md", commit="abc1234", now=NOW + 500, moved=False)
check("renew: a new commit moves the cursor", rl.read_lease(lab, "300-a.md")["cursor"]["commit"] == "abc1234" and rl.is_alive(rl.read_lease(lab, "300-a.md"), NOW + 500 + 590))

# 4. renew adopts a package that has no lease (a worker moved it by hand)
put(lab, "running", "301-b.md")
rl.renew_running(lab, "cod", now=NOW)
check("renew_running: adopts a package without lease", os.path.isfile(os.path.join(lab, "relay", "lease", "301.json")))
put(lab, "running", "302-c.md", worker="opencode")
rl.renew_running(lab, "cod", now=NOW)
check("renew_running: does not touch another worker's package", not os.path.isfile(os.path.join(lab, "relay", "lease", "302.json")))

# 5. expiry: frozen cursor is requeued exactly once (dry run, then real, then again)
lab = make_lab()
put(lab, "running", "310-a.md")
rl.claim(lab, "310-a.md", "cod", pid=1, now=NOW)
out = rl.expire_leases(lab, NOW + 700, dry_run=True)
check("expire dry run: one action", len(out) == 1 and "310" in out[0], str(out))
check("expire dry run: nothing moved", exists(lab, "running", "310-a.md"))
out = rl.expire_leases(lab, NOW + 700)
check("expire: requeued to inbox", exists(lab, "inbox", "310-a.md") and not exists(lab, "running", "310-a.md"))
check("expire: exactly one action", len(out) == 1, str(out))
out2 = rl.expire_leases(lab, NOW + 800)
check("expire: second pass does nothing", out2 == [], str(out2))
check("expire: attempt count kept after requeue", rl.read_lease(lab, "310-a.md").get("attempt") == 1 and rl.read_lease(lab, "310-a.md").get("state") == "requeued")
shutil_ok = True
os.replace(os.path.join(lab, "relay", "inbox", "310-a.md"), os.path.join(lab, "relay", "running", "310-a.md"))
ls2 = rl.claim(lab, "310-a.md", "cod", pid=1, now=NOW + 900)
check("claim after requeue: attempt 2", ls2["attempt"] == 2)

# 6. a live lease is never touched; a finished package (result file) is not requeued
lab = make_lab()
put(lab, "running", "311-a.md")
rl.claim(lab, "311-a.md", "cod", pid=1, now=NOW)
check("live lease untouched", rl.expire_leases(lab, NOW + 300) == [] and exists(lab, "running", "311-a.md"))
put(lab, "running", "312-a.md")
rl.claim(lab, "312-a.md", "cod", pid=1, now=NOW)
with open(os.path.join(lab, "relay", "outbox", "312-a.result.md"), "w") as f:
    f.write("Status: Done\n")
out = rl.expire_leases(lab, NOW + 5000)
check("expired lease with a result is not requeued", exists(lab, "running", "312-a.md") and not any("312" in x for x in out), str(out))

# 7. third expiry -> abandoned/ + ONE owner line, with the last tool errors
lab = make_lab()
with open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w") as f:
    for i in range(3):
        f.write(json.dumps({"ts": NOW + i, "event": "PostToolUseFailure", "tool": "Bash", "ok": False, "reason": "boom %d" % i, "pkg": "320-a"}) + "\n")
put(lab, "running", "320-a.md")
for attempt in (1, 2, 3):
    rl.claim(lab, "320-a.md", "cod", pid=1, now=NOW + attempt * 10000)
    rl.expire_leases(lab, NOW + attempt * 10000 + 700)
    if attempt < 3:
        os.replace(os.path.join(lab, "relay", "inbox", "320-a.md"), os.path.join(lab, "relay", "running", "320-a.md"))
check("abandoned: package parked in relay/abandoned", exists(lab, "abandoned", "320-a.md") and not exists(lab, "inbox", "320-a.md"))
reason = os.path.join(lab, "relay", "abandoned", "320-a.reason.md")
check("abandoned: reason file lists the last tool errors", os.path.isfile(reason) and "boom 2" in open(reason, encoding="utf-8").read())
prob = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
lines = [ln for ln in open(prob, encoding="utf-8").read().splitlines() if "320" in ln] if os.path.isfile(prob) else []
check("abandoned: exactly one owner line", len(lines) == 1, str(lines))
rl.expire_leases(lab, NOW + 99999)
lines = [ln for ln in open(prob, encoding="utf-8").read().splitlines() if "320" in ln]
check("abandoned: no second owner line", len(lines) == 1)

# 8. no lease + running + seen longer than the limit = no owner = requeue
lab = make_lab()
put(lab, "running", "330-a.md")
seen = {}
check("orphan: first sight only records it", rl.requeue_orphans(lab, NOW, seen) == [] and exists(lab, "running", "330-a.md"))
check("orphan: still young", rl.requeue_orphans(lab, NOW + 300, seen) == [])
out = rl.requeue_orphans(lab, NOW + 700, seen)
check("orphan: requeued after the limit", len(out) == 1 and exists(lab, "inbox", "330-a.md"), str(out))

print("test_relay_lease: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
