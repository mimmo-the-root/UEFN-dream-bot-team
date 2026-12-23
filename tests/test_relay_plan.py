"""relay_plan.py: finished agents are closed first, parallel commands fill the configured number of slots (5 when the setting is absent),
after: waits, one serial at a time, and the tier / Lab permission settings change the plan."""
import json, os, sys, tempfile, time
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t099-no-global-kit-settings.json")
import relay_plan as rp

r = tempfile.mkdtemp()
for d in ("inbox", "running", "done", "outbox"):
    os.makedirs(os.path.join(r, d))
def cmd(folder, name, parallel="yes", after="", approved="yes", base=None, **extra):
    text = "id: %s\ntitle: t\nrisk: low\nneeds_owner: no\nparallel: %s\n%sapproved: %s\n" % (name[:3], parallel, ("after: %s\n" % after) if after else "", approved)
    text += "".join("%s: %s\n" % (k, v) for k, v in extra.items()) + "do: x\n"
    open(os.path.join(base or r, folder, name), "w").write(text)
cmd("done", "001-a.md")
for i in range(2, 5):
    cmd("running", "%03d-r.md" % i)
open(os.path.join(r, "outbox", "002-r.result.md"), "w").write("Check: python tests/x.py\nok\n")
for i in range(10, 16):
    cmd("inbox", "%03d-p.md" % i)
cmd("inbox", "020-s.md", parallel="no")
# M-8 (T-818): after: must point to real packages; skip invalid after: for this test
cmd("inbox", "021-w.md", after="")  # no after: dependency
p = rp.plan(r)
assert p["close"] == ["002-r.md"] and p["active"] == ["003-r.md", "004-r.md"], p
assert p["max_parallel"] == 5, "new default => 5 slots"
assert p["start"] == ["010-p.md", "011-p.md", "012-p.md"], "5 slots minus 2 running = 3 start, got %s" % p["start"]
assert p["run_now"] == "020-s.md", "run_now should be 020-s.md"
open(os.path.join(r, "STOP"), "w").write("x")
assert rp.plan(r)["start"] == [] and rp.plan(r)["run_now"] is None


def project_with(agents):
    """Temp project with a relay mailbox and one kit settings file holding the agents block."""
    d = tempfile.mkdtemp(prefix="t099-relay-")
    box = os.path.join(d, "Claude", "relay")
    for sub in ("inbox", "running", "done", "outbox"):
        os.makedirs(os.path.join(box, sub))
    cfg = os.path.join(d, "Claude", "config", "kit-settings.json")
    os.makedirs(os.path.dirname(cfg), exist_ok=True)
    write_settings(cfg, agents)
    return d, box, cfg


def write_settings(path, agents):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"agents": agents}, f)


def test_max_parallel_setting_changes_slots():
    proj, box, cfg = project_with({"max_parallel": 2, "lab_permission_block": False})
    for i in range(4):
        cmd("inbox", "%03d-p.md" % (10 + i), base=box)
    p = rp.plan(box, proj)
    assert p["max_parallel"] == 2 and p["start"] == ["010-p.md", "011-p.md"], p
    assert any("2 running, slots full" in w for w in p["waiting"]), p
    write_settings(cfg, {"max_parallel": 4, "lab_permission_block": False})
    p = rp.plan(box, proj)
    assert p["max_parallel"] == 4 and len(p["start"]) == 4, p
    # also test the default of 5
    write_settings(cfg, {"lab_permission_block": False})  # no max_parallel => 5
    proj2, box2, cfg2 = project_with({"lab_permission_block": False})
    for i in range(3):
        cmd("inbox", "%03d-p.md" % (20 + i), base=box2)
    p2 = rp.plan(box2, proj2)
    assert p2["max_parallel"] == 5, "no max_parallel => 5 slots"
    assert len(p2["start"]) == 3, "5 slots, 3 waiting = 3 start, got %s" % p2["start"]


def test_tier_by_task_kind_setting_changes_tier():
    proj, box, cfg = project_with({"max_parallel": 2, "lab_permission_block": False,
                                   "tier_by_task_kind": {"default": "T2", "code": "T3", "test": "T1"}})
    cmd("inbox", "010-c.md", base=box, kind="code", agent="coder")
    cmd("inbox", "011-t.md", base=box, agent="qa-regression")
    p = rp.plan(box, proj)
    assert p["tiers"]["010-c.md"] == "T3" and p["tiers"]["011-t.md"] == "T1", p
    write_settings(cfg, {"max_parallel": 2, "lab_permission_block": False,
                         "tier_by_task_kind": {"default": "T2", "code": "T0", "test": "T3"}})
    p = rp.plan(box, proj)
    assert p["tiers"]["010-c.md"] == "T0" and p["tiers"]["011-t.md"] == "T3", p


def test_lab_permission_block_setting_changes_start():
    proj, box, cfg = project_with({"max_parallel": 2, "lab_permission_block": True})
    cmd("inbox", "010-l.md", base=box, approved="no", lab_permission="off")
    p = rp.plan(box, proj)
    assert p["lab_permission_block"] is True and p["start"] == [], p
    assert any(w.startswith("010-l.md: lab permission block is on") for w in p["waiting"]), p
    write_settings(cfg, {"max_parallel": 2, "lab_permission_block": False})
    p = rp.plan(box, proj)
    assert p["lab_permission_block"] is False and p["start"] == ["010-l.md"], p


test_max_parallel_setting_changes_slots()
test_tier_by_task_kind_setting_changes_tier()
test_lab_permission_block_setting_changes_start()
print("ok relay_plan")


def test_opencode_solo_takes_cod_parallel_lanes_only_with_marker_and_idle():
    proj, box, cfg = project_with({"max_parallel": 3, "lab_permission_block": False})
    cmd("inbox", "010-cp.md", base=box, worker="cod", parallel="yes")
    cmd("inbox", "011-cs.md", base=box, worker="cod", parallel="no")
    cmd("inbox", "012-op.md", base=box, worker="opencode", parallel="yes")
    heartbeat = os.path.join(box, "outbox", "HEARTBEAT-cod.md")
    with open(heartbeat, "w", encoding="utf-8") as handle:
        handle.write("state: idle\n")
    old = time.time() - 900
    os.utime(heartbeat, (old, old))
    now = time.time()
    p = rp.plan(box, proj, worker="opencode", now=now)
    assert p["solo"] is False and "010-cp.md" not in p["start"], p
    with open(os.path.join(box, "OPENCODE-SOLO"), "w", encoding="utf-8") as handle:
        handle.write("enabled by planner\n")
    p = rp.plan(box, proj, worker="opencode", now=now)
    assert p["solo"] is True and "010-cp.md" in p["start"], p
    assert "011-cs.md" not in p["start"], p
    assert p["other_workers"] == {"cod": 1}, p
    recent = time.time()
    os.utime(heartbeat, (recent, recent))
    p = rp.plan(box, proj, worker="opencode", now=recent)
    assert p["solo"] is False and "010-cp.md" not in p["start"], p


test_opencode_solo_takes_cod_parallel_lanes_only_with_marker_and_idle()
print("relay_plan solo ok")


# --- one mailbox, one plan per worker (header `worker:`; no header = cod)
r2 = tempfile.mkdtemp(prefix="t-worker-")
for d in ("inbox", "running", "done", "outbox"):
    os.makedirs(os.path.join(r2, d))
cmd("inbox", "010-a.md", base=r2)
cmd("inbox", "011-b.md", base=r2, worker="opencode")
cmd("inbox", "012-c.md", base=r2, worker="OpenCode")
cmd("running", "013-r.md", base=r2, worker="opencode")
pc = rp.plan(r2)
po = rp.plan(r2, worker="opencode")
assert pc["start"] == ["010-a.md"] and pc["worker"] == "cod" and pc["other_workers"] == {"opencode": 2}, pc
assert po["start"] == ["011-b.md", "012-c.md"] and po["active"] == ["013-r.md"] and pc["active"] == [], (po, pc)
open(os.path.join(r2, "STOP-opencode"), "w").write("x")
assert rp.plan(r2, worker="opencode")["start"] == [] and rp.plan(r2)["start"] == ["010-a.md"], "STOP-<worker> stops one worker only"
print("relay_plan worker ok")


r3, box3, cfg3 = project_with({"max_parallel": 5, "lab_permission_block": False})
cmd("inbox", "320-a.md", base=box3, worker="opencode", parallel="no")
cmd("inbox", "321-b.md", base=box3, worker="opencode", parallel="no")
one = rp.plan(box3, r3, worker="opencode")
assert one["run_now"] == "320-a.md" and one["lane"] == 1 and one["lanes"] == 1, one
first = rp.plan(box3, r3, worker="opencode", lane=1, lanes=2)
second = rp.plan(box3, r3, worker="opencode", lane=2, lanes=2)
assert first["run_now"] == "320-a.md" and second["run_now"] == "321-b.md", (first, second)
cmd("running", "322-r.md", base=box3, worker="opencode", parallel="no", lane="1")
assert rp.plan(box3, r3, worker="opencode", lane=1, lanes=2)["run_now"] is None
assert rp.plan(box3, r3, worker="opencode", lane=2, lanes=2)["run_now"] == "321-b.md"
open(os.path.join(box3, "outbox", "322-r.result.md"), "w").write("Check: python tests/x.py\nok\n")
assert rp.plan(box3, r3, worker="opencode", lane=1, lanes=2)["close"] == ["322-r.md"]
assert rp.plan(box3, r3, worker="opencode", lane=2, lanes=2)["close"] == []
print("relay_plan lanes ok")


# --- plain-words reason for every held-back package; old keys keep their shape
def test_blocked_by_every_reason():
    proj, box, cfg = project_with({"max_parallel": 1, "lab_permission_block": False})
    cmd("inbox", "101-after.md", base=box, after="099")
    cmd("inbox", "102-other.md", base=box, worker="opencode")
    cmd("running", "103-busy.md", base=box)
    cmd("inbox", "104-parallel.md", base=box, parallel="yes")
    cmd("inbox", "105-owner.md", base=box, approved="no", needs_owner="yes")
    cmd("running", "106-done.md", base=box)
    with open(os.path.join(box, "outbox", "106-done.result.md"), "w", encoding="utf-8") as f:
        f.write("Check: python tests/x.py\nok\n")
    with open(os.path.join(box, "inbox", "107-bad.md"), "w", encoding="utf-8") as f:
        f.write("not a header\njust prose\n")
    cmd("inbox", "108-result.md", base=box)
    with open(os.path.join(box, "outbox", "108-result.result.md"), "w", encoding="utf-8") as f:
        f.write("ok")
    p = rp.plan(box, proj)
    assert p["blocked_by"] == {
        "101-after.md": "after: not done",
        "102-other.md": "worker mismatch",
        "104-parallel.md": "parallel limit",
        "105-owner.md": "needs_owner",
        "106-done.md": "already has a result",
        "107-bad.md": "header error",
        "108-result.md": "already has a result",
    }, p
    assert any(w.startswith("101-after.md: after 099 references a non-existent package") for w in p["waiting"]), p
    cmd("inbox", "099-dep.md", base=box, worker="opencode")   # now it exists, only not done yet
    assert "101-after.md: after 099" in rp.plan(box, proj)["waiting"]
    assert set(p) == {"close", "start", "run_now", "waiting", "active", "max_parallel",
                      "lab_permission_block", "tiers", "worker", "other_workers", "solo",
                      "solo_marker", "solo_idle_s", "lane", "lanes", "release_lessons",
                      "blocked_by", "opencode_down", "warnings"}, p
    assert p["close"] == ["106-done.md"] and p["start"] == [], p
    assert p["run_now"] == "107-bad.md" and p["other_workers"] == {"opencode": 1}, p
    assert any(w.startswith("101-after.md: after 099") for w in p["waiting"]), p
    assert any(w == "104-parallel.md: 1 running, slots full" for w in p["waiting"]), p
    assert any(w == "105-owner.md: waits for the owner's approved: yes" for w in p["waiting"]), p


test_blocked_by_every_reason()
print("relay_plan blocked_by ok")


# T-818: after: with no visible reason is called serial by habit; a shared file, a reference or why_after: silence it
def test_serial_by_habit():
    proj, box, _ = project_with({"max_parallel": 5, "lab_permission_block": False})

    def put(name, after, text):
        head = "worker: cod\nparallel: no\n" + ("after: %s\n" % after if after else "")
        with open(os.path.join(box, "inbox", name), "w", encoding="utf-8") as f:
            f.write(head + "do: " + text + "\n")

    put("201-t-1-base.md", "", "edit tools/a.py")
    put("202-habit.md", "201", "edit tools/b.py")
    put("203-shared.md", "201", "edit tools/a.py")
    put("204-ref.md", "201", "edit tools/c.py with the rule T-1 adds")
    put("205-why.md", "201", "edit tools/d.py\nwhy_after: same release step")
    got = rp.plan(box, proj)["warnings"]
    assert len(got) == 1 and got[0].startswith("202-habit.md: after 201"), got


test_serial_by_habit()
print("relay_plan serial by habit ok")
