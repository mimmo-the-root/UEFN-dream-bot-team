#!/usr/bin/env python3
"""T-848: the kit cleans itself. Temp folders only."""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path[:0] = [os.path.join(ROOT, "tools"), HOOKS]
import relay_lease  # noqa: E402

DEAD = lambda pid: False
LIVE = lambda pid: True


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="selfclean-")
        self.lab = os.path.join(self.tmp, "Claude")
        os.makedirs(os.path.join(self.lab, "docs"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, rel, text="", age=0):
        p = os.path.join(self.lab, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        if age:
            os.utime(p, (time.time() - age, time.time() - age))
        return p

    def has(self, rel):
        return os.path.exists(os.path.join(self.lab, *rel.split("/")))


class Locks(Base):
    def test_old_empty_lock_is_retired(self):
        p = self.put("docs/ROADMAP.md.lock", age=120)
        self.assertTrue(relay_lease.retire_dead_lock(p))
        self.assertFalse(os.path.exists(p))

    def test_fresh_empty_lock_is_kept(self):
        self.assertFalse(relay_lease.retire_dead_lock(self.put("docs/ROADMAP.md.lock")))

    def test_dead_pid_retired_live_pid_and_manual_kept(self):
        p = self.put("logs/a.lock", json.dumps({"pid": 4242}))
        self.assertFalse(relay_lease.retire_dead_lock(p, alive=LIVE))
        self.assertTrue(relay_lease.retire_dead_lock(p, alive=DEAD))
        m = self.put("logs/b.lock", json.dumps({"manual": True}), age=9999)
        self.assertFalse(relay_lease.retire_dead_lock(m, alive=DEAD))


ROAD = """| ID | Feature | Status | Notes |
|---|---|---|---|
| T-001 | a | Done - ok | x |
| T-002 | b | Out of scope | x |
| T-003 | c | To do | x |
"""


class After(Base):
    def test_closed_task_satisfies_after(self):
        self.put("docs/ROADMAP.md", ROAD)
        self.put("relay/inbox/101-t-001-a.md", "title: a\n")
        self.put("relay/archive/x/102-t-002-b.md", "title: b\n")
        self.put("relay/inbox/103-t-003-c.md", "title: c\n")
        self.put("relay/inbox/104-t-001-mixed.md", "title: T-001 and T-003 gate\n")
        self.put("relay/inbox/200-t-003-d.md", "after: 101, 102\n")
        self.assertEqual(relay_lease.satisfied_after(self.lab), {"101", "102"})
        self.assertEqual(relay_lease.unmet_after(self.lab, "200-t-003-d.md"), [])
        import relay_plan
        p = relay_plan.plan(os.path.join(self.lab, "relay"), self.tmp, "cod")
        self.assertFalse([w for w in p["waiting"] if w.startswith("200-") and "after" in w], p["waiting"])


class SelfClean(Base):
    def lease(self, num, state="running", pid=0, age=99999):
        t = time.time() - age
        lease = dict(worker="cod", pid=pid, state=state, claimed_at=t, cursor=dict(calls=3, moved_at=t))
        self.put("relay/lease/%s.json" % num, json.dumps(lease))

    def clean(self, tags, **kw):
        import cleanup
        real_out = cleanup.out
        cleanup.out = lambda repo, *a: tags if a[0] == "tag" else ""
        try:
            return cleanup.self_clean(self.lab, self.tmp, **kw)
        finally:
            cleanup.out = real_out

    def test_after_a_long_pause(self):
        import cleanup
        rows = ["| T-004 | d | In progress - 10% | x |", "| T-005 | e | In progress - 90% | x |",
                "| T-006 | f | In progress - 10% | x |"]
        self.put("docs/ROADMAP.md", ROAD + "\n".join(rows) + "\n")
        self.put("relay/inbox/101-t-001-a.md", "title: a\n")
        self.put("relay/inbox/102-t-002-b.md", "title: b\n")
        self.put("relay/running/104-t-004-d.md", "title: d\n")
        self.put("relay/outbox/105-t-005-e.result.md", "done, waits for the gate\n")
        self.put("relay/running/106-t-006-f.md", "title: f\n")
        self.lease("104")
        self.lease("106", age=5)
        self.lease("090")
        self.put("relay/STOP", "owner 1.0.0")
        self.put("relay/STOP-cod", "wait for publish v1.0.0")
        self.put("STOP", "")
        self.put("docs/ROADMAP.md.lock", age=120)
        self.put("logs/editor.lock", "{}", age=120)   # a timed lock of a live session stays
        dry = self.clean("v1.0.0", apply=False)
        self.assertTrue(self.has("relay/inbox/101-t-001-a.md") and self.has("docs/ROADMAP.md.lock"))
        res = self.clean("v1.0.0", apply=True)
        self.assertEqual(res["errors"], [])
        self.assertEqual(dry["packages"], res["packages"])
        self.assertTrue(self.has("relay/done/101-t-001-a.md"))
        self.assertFalse(self.has("relay/inbox/102-t-002-b.md"))
        self.assertEqual(res["leases"], ["090.json"])
        self.assertEqual(res["locks"], ["ROADMAP.md.lock"])
        self.assertEqual(res["brakes"], ["STOP-cod"])
        self.assertTrue(self.has("relay/STOP") and self.has("STOP"))
        self.assertTrue(self.has("relay/inbox/104-t-004-d.md"))
        self.assertTrue(self.has("relay/running/106-t-006-f.md"))
        cells = relay_lease.task_cells(self.lab)
        self.assertTrue(cells["T-004"].startswith("To do"), cells)
        self.assertTrue(cells["T-005"].startswith("In progress"), cells)
        self.assertTrue(cells["T-006"].startswith("In progress"), cells)
        self.assertFalse(cleanup.self_clean_due(self.lab))
        self.assertTrue(cleanup.self_clean_due(self.lab, now=time.time() + 90000))

    def test_brake_of_an_unpublished_version_stays(self):
        self.put("relay/STOP-cod", "wait for v9.9.9")
        self.assertEqual(self.clean("v1.0.0", apply=True)["brakes"], [])


class Guardian(Base):
    def test_cycle_errors_never_stop_it_and_dead_locks_go(self):
        import pipeline_guardian as pg
        self.put("docs/ROADMAP.md.lock", age=120)
        real = pg.check_stall, pg.run_cycle
        pg.check_stall = lambda *a, **k: 1 / 0
        pg.run_cycle = lambda *a, **k: []
        try:
            self.assertEqual(pg.supervise(self.lab, sleep=lambda s: None, max_cycles=3), "rounds")
        finally:
            pg.check_stall, pg.run_cycle = real
        self.assertFalse(self.has("docs/ROADMAP.md.lock"))
        self.assertTrue(self.has("logs/self-clean.json"))

    def test_hot_update_relaunches(self):
        import pipeline_guardian as pg
        real = pg.supervise, pg.subprocess.Popen
        started = []
        pg.supervise = lambda lab, interval: "hot-update"
        pg.subprocess.Popen = lambda cmd, **kw: started.append(cmd)
        try:
            pg.main(["supervise", "--lab", self.lab])
        finally:
            pg.supervise, pg.subprocess.Popen = real
        self.assertEqual(started[0][2:], ["supervise", "--lab", self.lab])


class KitStart(Base):
    @unittest.skipUnless(os.name == "nt", "PowerShell session start is Windows only")
    def test_session_start_cleans_and_still_leaves_the_pipeline_stopped(self):
        import subprocess
        self.put("docs/ROADMAP.md.lock", age=120)
        env = dict(os.environ, KIT_CLEANUP=os.path.join(ROOT, "tools", "cleanup.py"),
                   KIT_ROTATE=os.path.join(ROOT, "tools", "debug_log_rotate.py"))
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(HOOKS, "ensure-pipeline.ps1"), "-ProjectDir", self.tmp], env=env, timeout=120, check=True)
        self.assertTrue(self.has("logs/archive/rotation-state.json"))   # T-844: a missed day is rotated at kit start
        self.assertFalse(self.has("docs/ROADMAP.md.lock"))
        self.assertTrue(self.has("logs/self-clean.json"))


class OldCopy(Base):
    def test_project_layout_with_an_old_kit_copy(self):
        import subprocess
        for rel, src in (("tools/cleanup.py", os.path.join(ROOT, "tools", "cleanup.py")),
                         ("hooks/relay_lease.py", os.path.join(HOOKS, "relay_lease.py")),
                         ("hooks/relay_after.py", os.path.join(HOOKS, "relay_after.py"))):
            with open(src, encoding="utf-8") as f:
                self.put(rel, f.read())
        self.put("project-template/Claude/hooks/relay_lease.py", "# old copy\n")
        p = subprocess.run([sys.executable, os.path.join(self.lab, "tools", "cleanup.py"), "--self-clean", "--lab", self.lab,
                            "--json"], capture_output=True, text=True, timeout=120)
        self.assertEqual(json.loads(p.stdout)["errors"], [], p.stderr)


if __name__ == "__main__":
    unittest.main()
