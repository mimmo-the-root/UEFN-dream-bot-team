#!/usr/bin/env python3
"""Tests for tools/orchestrate.py on a temp LAB with a fake roadmap and fake packages."""
import datetime, json, os, subprocess, sys, tempfile, time, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(ROOT, "tools", "orchestrate.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import orchestrate as O
HEAD = "| ID | Task | Status | Acceptance | Prio | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"


def row(n, status, rel="P0-R1", extra=""):
    return "| T-%03d | task %d %s | %s | acc | P1 | %s | feature | src |\n" % (n, n, extra, status, rel)


def make_lab(rows, later, inbox=(), running=(), done=(), parallel=None, queue_depth=None):
    lab = tempfile.mkdtemp()
    os.makedirs(os.path.join(lab, "docs"))
    if parallel is not None or queue_depth is not None:
        cfg = os.path.join(lab, "Claude", "config")
        os.makedirs(cfg)
        agents = {}
        if parallel is not None:
            agents["max_parallel"] = parallel
        if queue_depth is not None:
            agents["queue_depth"] = queue_depth
        with open(os.path.join(cfg, "kit-settings.json"), "w", newline="\n") as f:
            json.dump({"agents": agents}, f)
    with open(os.path.join(lab, "docs", "ROADMAP.md"), "w", newline="\n") as f:
        f.write(HEAD + "".join(rows))
    for sub, names in (("later", later), ("inbox", inbox), ("running", running), ("done", done)):
        os.makedirs(os.path.join(lab, "relay", sub))
        for n in names:
            if isinstance(n, tuple):
                name = n[0]
                after = n[1] if len(n) > 1 else ""
                owner = n[2] if len(n) > 2 else "no"
                extra = n[3] if len(n) > 3 else ""
            else:
                name, after, owner, extra = n, "", "no", ""
            if extra and ":" not in extra:   # a bare worker name
                extra = "worker: %s\n" % extra
            if "worker:" not in extra:
                extra = "worker: cod\n" + extra
            with open(os.path.join(lab, "relay", sub, name), "w", newline="\n") as f:
                f.write("id: x\n%sneeds_owner: %s\nafter: %s\n" % (extra, owner, after))
    os.makedirs(os.path.join(lab, "plan"))
    return lab


def run(lab, *extra):
    return subprocess.run([sys.executable, SCRIPT, "--lab", lab, "--repo", os.path.join(lab, "fake-repo"),
                           "--integrate-cmd", "", *extra], capture_output=True, text=True, cwd=ROOT)


def git(repo, *args):
    env = os.environ.copy()
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, env=env)


def init_repo(path):
    os.makedirs(path, exist_ok=True)
    git(path, "init")
    with open(os.path.join(path, "f.txt"), "w", newline="\n") as f:
        f.write("x\n")
    git(path, "add", "f.txt")
    git(path, "commit", "-m", "init")


def commit_at(repo, branch, msg, ts):
    env = os.environ.copy()
    stamp = str(int(ts)) + " +0000"
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
                "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
    subprocess.run(["git", "-C", repo, "checkout", "-B", branch], capture_output=True, text=True, env=env)
    fn = os.path.join(repo, "f.txt")
    with open(fn, "a", newline="\n") as f:
        f.write(msg + "\n")
    subprocess.run(["git", "-C", repo, "add", "f.txt"], capture_output=True, text=True, env=env)
    subprocess.run(["git", "-C", repo, "commit", "-m", msg], capture_output=True, text=True, env=env)


def ls(lab, sub):
    return sorted(os.listdir(os.path.join(lab, "relay", sub)))


def artifact(lab, number):
    outbox = os.path.join(lab, "relay", "outbox")
    os.makedirs(outbox, exist_ok=True)
    with open(os.path.join(outbox, "%03d.result.md" % number), "w", newline="\n") as f:
        f.write("result: ok\n")


def log_lines(lab):
    path = os.path.join(lab, "logs", "orchestrator.log")
    return open(path, encoding="utf-8").read().splitlines() if os.path.isfile(path) else []


def snap(lab):
    out = {}
    for d, _, fs in os.walk(lab):
        for f in fs:
            if f == "orchestrator.log":
                continue
            p = os.path.join(d, f)
            out[p] = open(p, "rb").read()
    return out


class T(unittest.TestCase):
    def test_refill_in_roadmap_order_and_depth(self):
        rows = [row(2, "To do"), row(1, "To do"), row(3, "To do"), row(4, "To do"), row(5, "To do", "P0-R2")]
        lab = make_lab(rows, ["100-t-001-a.md", "101-t-002-b.md", "102-t-003-c.md", "103-t-004-d.md", "104-t-005-e.md"])
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(ls(lab, "inbox"), ["100-t-001-a.md", "101-t-002-b.md", "102-t-003-c.md",
                                            "103-t-004-d.md", "104-t-005-e.md"])
        self.assertEqual(ls(lab, "later"), [])
        plan = O.plan_run(make_lab(rows, ["100-t-001-a.md", "101-t-002-b.md", "102-t-003-c.md",
                                          "103-t-004-d.md", "104-t-005-e.md"]))
        self.assertEqual([m[2] for m in plan["moves"] if m[1] == "inbox"],
                         ["101-t-002-b.md", "100-t-001-a.md", "102-t-003-c.md", "103-t-004-d.md", "104-t-005-e.md"])

    def test_order_follows_roadmap_not_filename(self):
        rows = [row(9, "To do"), row(1, "To do")]
        lab = make_lab(rows, ["100-t-001-a.md", "101-t-009-b.md"], inbox=["050-t-050-x.md", "051-t-051-y.md"])
        run(lab)
        self.assertEqual(ls(lab, "inbox"), ["050-t-050-x.md", "051-t-051-y.md",
                                            "100-t-001-a.md", "101-t-009-b.md"])

    def test_finished_moved_to_done(self):
        rows = [row(1, "Done"), row(2, "To do"), row(3, "To do")]
        lab = make_lab(rows, ["102-t-003-c.md"], inbox=["101-t-002-b.md"], running=["100-t-001-a.md"])
        run(lab)
        self.assertEqual(ls(lab, "done"), ["100-t-001-a.md"])
        self.assertEqual(ls(lab, "running"), [])
        self.assertEqual(ls(lab, "inbox"), ["101-t-002-b.md", "102-t-003-c.md"])

    def test_owner_and_frozen_never_moved(self):
        rows = [row(1, "To do", extra="[Owner]"), row(2, "To do"), row(3, "To do"), row(4, "To do"), row(5, "To do")]
        lab = make_lab(rows, ["100-t-001-a.md", ("101-t-002-b.md", "", "yes"), "102-t-003-FROZEN.md",
                              "103-t-004-LATER.md", "104-t-005-owner-stop.md"])
        run(lab)
        self.assertEqual(ls(lab, "inbox"), [])
        self.assertEqual(len(ls(lab, "later")), 5)

    def test_dependency_respected(self):
        rows = [row(1, "To do"), row(2, "To do")]
        lab = make_lab(rows, ["100-t-001-a.md", ("101-t-002-b.md", "100", "no")])
        run(lab)
        self.assertEqual(ls(lab, "inbox"), ["100-t-001-a.md"])
        self.assertEqual(ls(lab, "later"), ["101-t-002-b.md"])
        lab2 = make_lab(rows, [("101-t-002-b.md", "100", "no")], done=["100-t-001-a.md"])
        run(lab2)
        self.assertEqual(ls(lab2, "inbox"), [])  # a finished package alone is not the artifact
        artifact(lab2, 100)
        run(lab2)
        self.assertEqual(ls(lab2, "inbox"), ["101-t-002-b.md"])

    def test_active_release_in_progress_is_fed_first(self):
        rows = [row(1, "To do", "P0-R1"), row(2, "In progress", "P0-R2"), row(3, "To do", "P0-R2")]
        lab = make_lab(rows, ["100-t-001-a.md", "101-t-003-c.md"])
        plan = O.plan_run(lab)
        self.assertEqual([m[2] for m in plan["moves"] if m[1] == "inbox"],
                         ["101-t-003-c.md", "100-t-001-a.md"])
        run(lab)
        self.assertEqual(ls(lab, "inbox"), ["100-t-001-a.md", "101-t-003-c.md"])

    def test_release_ready_line(self):
        rows = [row(1, "Done", "P0-R1"), row(2, "Done", "P0-R1"), row(3, "To do", "P0-R2")]
        lab = make_lab(rows, [])
        run(lab)
        for p in ("STATUS.md", "FEEDBACK-FROM-COD.md"):
            self.assertIn("RELEASE P0-R1 READY", open(os.path.join(lab, "plan", p)).read())
        self.assertIn("release step:", open(os.path.join(lab, "plan", "STATUS.md")).read())
        run(lab)
        self.assertEqual(open(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")).read().count("READY"), 1)

    def test_idempotent(self):
        rows = [row(1, "Done"), row(2, "To do"), row(3, "To do")]
        lab = make_lab(rows, ["102-t-003-c.md"], inbox=["101-t-002-b.md"], running=["100-t-001-a.md"])
        run(lab)
        before = snap(lab)
        log1 = len(log_lines(lab))
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(snap(lab), before)
        self.assertEqual(len(log_lines(lab)), log1)  # an unchanged run writes no line

    def test_dry_run_changes_nothing(self):
        rows = [row(1, "To do")]
        lab = make_lab(rows, ["100-t-001-a.md"])
        before = snap(lab)
        r = run(lab, "--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertIn("would move", r.stdout)
        self.assertEqual(snap(lab), before)
        self.assertFalse(os.path.exists(os.path.join(lab, "logs")))

    def test_lock_and_bad_roadmap_exit_1(self):
        lab = make_lab([row(1, "To do")], ["100-t-001-a.md"])
        open(os.path.join(lab, "docs", "ROADMAP.md.lock"), "w").close()
        self.assertEqual(run(lab).returncode, 1)
        self.assertEqual(ls(lab, "later"), ["100-t-001-a.md"])
        lab2 = make_lab([], ["100-t-001-a.md"])
        with open(os.path.join(lab2, "docs", "ROADMAP.md"), "w") as f:
            f.write("| T-001 | broken |\n")
        self.assertEqual(run(lab2).returncode, 1)
        self.assertIn("unreadable", open(os.path.join(lab2, "logs", "orchestrator.log")).read())

    def test_integrate_result_logged(self):
        lab = make_lab([row(1, "To do")], [])
        fake = '"%s" -c "pass"' % sys.executable  # never the real integrator: it would run the whole suite
        r = subprocess.run([sys.executable, SCRIPT, "--lab", lab, "--integrate-cmd", fake], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0)
        self.assertIn("integrate: ok", r.stdout)

    def test_status_with_note_is_still_recognised(self):
        # Real roadmap rows carry a note after the status ("To do - planned ...", "Done - merged ...").
        rows = [row(1, "Done - merged abc123 gate PASS"), row(2, "To do - planned 2026-11-25; waits for R13")]
        lab = make_lab(rows, [("002-t-002-next.md", "001", "no")], inbox=["001-t-001-old.md"])
        artifact(lab, 1)
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("release=P0-R1", open(os.path.join(lab, "logs", "orchestrator.log")).read())
        self.assertEqual(ls(lab, "done"), ["001-t-001-old.md"])
        self.assertEqual(ls(lab, "inbox"), ["002-t-002-next.md"])  # dependency done: next package promoted

    def _heartbeat(self, lab, minutes):
        outbox = os.path.join(lab, "relay", "outbox")
        os.makedirs(outbox, exist_ok=True)
        stamp = datetime.datetime.fromtimestamp(time.time() - minutes * 60).strftime("%Y-%m-%d %H:%M")
        with open(os.path.join(outbox, "HEARTBEAT-opencode.md"), "w", newline="\n") as f:
            f.write("state: idle\nmcp: not needed\nlast_poll: %s\ncurrent: none\n" % stamp)

    def test_stale_opencode_heartbeat_writes_resume(self):
        lab = make_lab([row(1, "To do")], [], inbox=["338-t-209-next.md"])
        with open(os.path.join(lab, "relay", "inbox", "338-t-209-next.md"), "w", newline="\n") as f:
            f.write("id: 338\nworker: opencode\ndo: resume the cache work\n")
        self._heartbeat(lab, 50)
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr)
        resume = os.path.join(lab, "plan", "RESUME-opencode.md")
        self.assertTrue(os.path.isfile(resume))
        text = open(resume, encoding="utf-8").read()
        self.assertIn("338-t-209-next.md", text)
        self.assertIn("Claude/plan/HOT.md", text)
        self.assertIn("relay_plan.py --worker opencode", text)
        log = open(os.path.join(lab, "logs", "orchestrator.log"), encoding="utf-8").read()
        self.assertIn("opencode heartbeat stale 50 min", log)
        self.assertIn("opencode stale 50 min", open(os.path.join(lab, "plan", "STATUS.md"), encoding="utf-8").read())

    def test_fresh_opencode_heartbeat_writes_no_resume(self):
        lab = make_lab([row(1, "To do")], [], inbox=["338-t-209-next.md"])
        self._heartbeat(lab, 2)
        self.assertEqual(run(lab).returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(lab, "plan", "RESUME-opencode.md")))
        self.assertNotIn("stale", open(os.path.join(lab, "logs", "orchestrator.log"), encoding="utf-8").read())

    def test_eight_packages_fill_to_depth_and_one_log_line(self):
        rows = [row(n, "To do") for n in range(1, 9)]
        names = ["%03d-t-%03d-p%d.md" % (100 + n, n, n) for n in range(1, 9)]
        lab = make_lab(rows, names, parallel=5)
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(len(ls(lab, "inbox")), 8)
        self.assertEqual(len(ls(lab, "later")), 0)
        self.assertEqual(len(log_lines(lab)), 1)
        before = snap(lab)
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(snap(lab), before)
        self.assertEqual(len(log_lines(lab)), 1)

    def test_log_cap_and_no_repeated_line(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "orchestrator.log")
            with open(path, "w", newline="\n") as f:
                f.write("".join("2026-01-01 00:00:00 line %d\n" % i for i in range(O.LOG_CAP + 20)))
            O.append_log(path, "same", "2026-01-02 00:00:00")
            O.append_log(path, "same", "2026-01-03 00:00:00")
            lines = open(path, encoding="utf-8").read().splitlines()
            self.assertEqual(len(lines), O.LOG_CAP)
            self.assertEqual([line for line in lines if line.endswith(" same")], ["2026-01-02 00:00:00 same"])

    def test_carry_over_stale_cod_package_moves_release_and_leaves_out_of_time(self):
        rows = [row(1, "In progress", "P0-R1"), row(2, "To do", "P0-R1"), row(3, "To do", "P0-R2")]
        lab = make_lab(rows, ["103-t-003-next.md"],
                       running=[("100-t-001-stuck.md", "", "no", "cod"),
                                ("101-t-002-OUT-OF-TIME.md", "", "no", "cod")])
        repo = os.path.join(lab, "fake-repo")
        init_repo(repo)
        now_ts = 2_000_000
        old = now_ts - 3 * 3600
        for sub, name in (("running", "100-t-001-stuck.md"), ("running", "101-t-002-OUT-OF-TIME.md")):
            os.utime(os.path.join(lab, "relay", sub, name), (old, old))
        commit_at(repo, "r1/pkg-100", "old", old)
        commit_at(repo, "r1/pkg-101", "old", old)
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("100-t-001-stuck.md", ls(lab, "later"))
        self.assertNotIn("100-t-001-stuck.md", ls(lab, "running"))
        self.assertIn("101-t-002-OUT-OF-TIME.md", ls(lab, "running"))
        self.assertNotIn("101-t-002-OUT-OF-TIME.md", ls(lab, "later"))
        road = open(os.path.join(lab, "docs", "ROADMAP.md"), encoding="utf-8").read()
        t1 = [l for l in road.splitlines() if l.startswith("| T-001 |")][0]
        t2 = [l for l in road.splitlines() if l.startswith("| T-002 |")][0]
        self.assertIn("| P0-R2 |", t1)
        self.assertIn("carried over from P0-R1", t1)
        self.assertIn("| P0-R1 |", t2)
        self.assertNotIn("carried over from", t2)
        self.assertIn("101-t-002-OUT-OF-TIME.md", ls(lab, "running"))

    def _stale_running(self):
        rows = [row(1, "In progress", "P0-R1"), row(3, "To do", "P0-R2")]
        lab = make_lab(rows, [], running=[("100-t-001-stuck.md", "", "no", "cod")])
        repo = os.path.join(lab, "fake-repo")
        init_repo(repo)
        old = int(time.time()) - 3 * 3600
        os.utime(os.path.join(lab, "relay", "running", "100-t-001-stuck.md"), (old, old))   # `mv` keeps the old date of the file
        commit_at(repo, "r1/pkg-100", "old", old)
        os.makedirs(os.path.join(lab, "logs"), exist_ok=True)
        return lab

    def test_package_just_started_by_the_watchdog_is_not_carried_over(self):
        # 2026-11-25 16:36: the watchdog started 356, the orchestrator sent it back to later 12 seconds after (file date was old)
        lab = self._stale_running()
        open(os.path.join(lab, "logs", "watchdog-state.json"), "w").write(json.dumps({"last_start": time.time() - 60, "last_pkg": "100-t-001-stuck"}))
        self.assertEqual(run(lab).returncode, 0)
        self.assertIn("100-t-001-stuck.md", ls(lab, "running"))

    def test_package_with_recent_cod_activity_is_not_carried_over(self):
        lab = self._stale_running()
        open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w").write(json.dumps({"ts": int(time.time()) - 120, "event": "PostToolUse", "pkg": "100-t-001-stuck"}) + "\n")
        self.assertEqual(run(lab).returncode, 0)
        self.assertIn("100-t-001-stuck.md", ls(lab, "running"))


class IdleWorkerFeeding(unittest.TestCase):
    """Owner 2026-11-25: Cod sat idle because the queue limit was global and only the active release was fed."""
    COD = "worker: cod\nneeds_mcp: no\n"
    COD_MCP = "worker: cod\nneeds_mcp: yes\n"
    OC = "worker: opencode\nneeds_mcp: no\n"

    def rows(self):
        return [row(1, "To do", "P0-R1"), row(2, "To do", "P0-R1"), row(3, "To do", "P0-R1"), row(4, "In progress", "P0-R1"),
                row(10, "To do", "P0-R2"), row(11, "To do", "P0-R2"), row(12, "To do", "P0-R3")]

    def test_idle_worker_pulls_from_a_later_release_even_when_the_global_queue_is_full(self):
        lab = make_lab(self.rows(), later=[("010-t-010-x.md", "", "no", self.COD)],
                       inbox=[("001-t-001-x.md", "", "no", self.OC), ("002-t-002-x.md", "", "no", self.OC), ("003-t-003-x.md", "", "no", self.OC)],
                       running=[("004-t-004-x.md", "", "no", self.OC)], parallel=3)
        self.assertEqual(run(lab).returncode, 0)
        self.assertIn("010-t-010-x.md", ls(lab, "inbox"))

    def test_worker_below_depth_pulls_ahead_from_a_later_release(self):
        lab = make_lab(self.rows(), later=[("010-t-010-x.md", "", "no", self.COD)],
                       inbox=[("001-t-001-x.md", "", "no", self.COD)], parallel=3)
        run(lab)
        self.assertIn("010-t-010-x.md", ls(lab, "inbox"))

    def test_mcp_package_is_promoted_after_the_non_mcp_ones(self):
        lab = make_lab(self.rows(), later=[("010-t-010-x.md", "", "no", self.COD_MCP), ("011-t-011-x.md", "", "no", self.COD)], parallel=3)
        plan = O.plan_run(lab)
        self.assertEqual([m[2] for m in plan["moves"] if m[1] == "inbox"][:2],
                         ["011-t-011-x.md", "010-t-010-x.md"])
        run(lab)
        self.assertIn("011-t-011-x.md", ls(lab, "inbox"))
        self.assertIn("010-t-010-x.md", ls(lab, "inbox"))

    def test_package_name_without_a_slug_is_still_recognised(self):
        # 352-t-194.md (no words after the task number) was ignored for hours and OpenCode sat idle (owner 2026-11-25)
        lab = make_lab(self.rows(), later=[("010-t-010.md", "", "no", self.OC)], parallel=3)
        run(lab)
        self.assertIn("010-t-010.md", ls(lab, "inbox"))

    def test_mcp_package_goes_when_nothing_else_is_left(self):
        lab = make_lab(self.rows(), later=[("010-t-010-x.md", "", "no", self.COD_MCP)], parallel=3)
        plan = O.plan_run(lab)
        self.assertEqual([m[2] for m in plan["moves"] if m[1] == "inbox"], ["010-t-010-x.md"])
        run(lab)
        self.assertIn("010-t-010-x.md", ls(lab, "inbox"))


class QueueDepthTarget(unittest.TestCase):
    def counts(self, lab):
        out = {"cod": 0, "opencode": 0}
        for name in ls(lab, "inbox"):
            w = O.header(os.path.join(lab, "relay", "inbox", name), "worker").lower()
            if w in out:
                out[w] += 1
        return out

    def tasks(self, lab):
        return [O.tid(n) for n in ls(lab, "inbox")]

    def text(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_queue_two_refilled_to_ten_per_worker(self):
        rows = [row(n, "To do") for n in range(1, 21)]
        lab = make_lab(rows, [], inbox=[("001-t-001-a.md", "", "no", "cod"),
                                        ("002-t-002-b.md", "", "no", "opencode")])
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.counts(lab), {"cod": 10, "opencode": 10})
        self.assertEqual(len(self.tasks(lab)), 20)
        self.assertEqual(len(set(self.tasks(lab))), 20)
        log = self.text(os.path.join(lab, "logs", "orchestrator.log"))
        self.assertIn("refill", log)
        self.assertIn("target=10", log)
        self.assertIn("refill reason=below target", log)

    def test_queue_depth_config_key_overrides_default(self):
        rows = [row(n, "To do") for n in range(1, 13)]
        lab = make_lab(rows, [], inbox=[("001-t-001-a.md", "", "no", "cod"),
                                        ("002-t-002-b.md", "", "no", "opencode")], queue_depth=4)
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(self.counts(lab), {"cod": 4, "opencode": 4})

    def test_later_packages_are_promoted_before_new_ones(self):
        rows = [row(n, "To do") for n in range(1, 7)]
        lab = make_lab(rows, later=[("100-t-003-a.md", "", "no", "cod"),
                                    ("101-t-004-b.md", "", "no", "opencode")],
                       inbox=[("001-t-001-a.md", "", "no", "cod"),
                              ("002-t-002-b.md", "", "no", "opencode")])
        self.assertEqual(run(lab).returncode, 0)
        self.assertIn("100-t-003-a.md", ls(lab, "inbox"))
        self.assertIn("101-t-004-b.md", ls(lab, "inbox"))
        self.assertEqual(sorted(self.tasks(lab)), [1, 2, 3, 4, 5, 6])
        self.assertEqual(len(set(self.tasks(lab))), 6)

    def test_package_with_result_is_not_promoted_or_recreated(self):
        rows = [row(1, "To do"), row(2, "To do")]
        lab = make_lab(rows, later=[("100-t-001-a.md", "", "no", "cod"),
                                    ("101-t-002-b.md", "", "no", "opencode")])
        artifact(lab, 100)
        self.assertEqual(run(lab).returncode, 0)
        self.assertIn("100-t-001-a.md", ls(lab, "later"))
        self.assertNotIn("100-t-001-a.md", ls(lab, "inbox"))
        self.assertIn("101-t-002-b.md", ls(lab, "inbox"))
        self.assertNotIn(1, self.tasks(lab))
        self.assertIn("skip_result=1", self.text(os.path.join(lab, "logs", "orchestrator.log")))

    def test_no_candidates_writes_one_line_note(self):
        rows = [row(1, "To do"), row(2, "To do")]
        lab = make_lab(rows, [], inbox=[("001-t-001-a.md", "", "no", "cod"),
                                        ("002-t-002-b.md", "", "no", "opencode")])
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(self.counts(lab), {"cod": 1, "opencode": 1})
        note = os.path.join(lab, "plan", "QUEUE-EMPTY.md")
        self.assertTrue(os.path.isfile(note))
        lines = self.text(note).splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("cod", lines[0])
        self.assertIn("opencode", lines[0])
        self.assertIn("no candidates", lines[0])
        self.assertIn("queue empty", self.text(os.path.join(lab, "logs", "orchestrator.log")))


class QueueRefillFromRoadmap(unittest.TestCase):
    def rows_active(self):
        return [row(1, "In progress", "P0-R13"), row(2, "In progress", "P0-R14")]

    def generated(self, lab, exclude=()):
        return [n for n in ls(lab, "inbox") if n not in exclude]

    def test_generates_from_every_active_release(self):
        rows = self.rows_active() + [row(3, "To do", "P0-R13", "[Cod] tools/a.py"),
                                     row(4, "To do", "P0-R14", "[OpenCode] docs/b.md")]
        lab = make_lab(rows, [])
        r = run(lab, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("would create: relay/inbox/", r.stdout)
        self.assertIn("worker=cod task=T-003", r.stdout)
        self.assertIn("worker=opencode task=T-004", r.stdout)

    def test_fake_inbox_of_one_fills_the_free_slots(self):
        rows = self.rows_active() + [row(n, "To do", "P0-R13", "[Cod] tools/f%d.py" % n) for n in range(3, 10)]
        lab = make_lab(rows, [], inbox=["050-t-003-existing.md"], parallel=3)
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.generated(lab, ("050-t-003-existing.md",))), 2)
        self.assertIn("050-t-003-existing.md", ls(lab, "inbox"))

    def test_orphan_package_does_not_take_a_refill_slot(self):
        rows = self.rows_active() + [row(n, "To do", "P0-R13", "[Cod] tools/%d.py" % n) for n in range(3, 7)]
        lab = make_lab(rows, [], inbox=["050-t-999-orphan.md"], parallel=3)
        r = run(lab)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.generated(lab, ("050-t-999-orphan.md",))), 3)

    def test_claude_rows_become_cod_for_code_and_docs(self):
        rows = self.rows_active() + [row(3, "To do", "P0-R13", "[Claude] docs/guide.md"),
                                     row(4, "To do", "P0-R13", "[Claude] tools/guard.py"),
                                     row(5, "To do", "P0-R13", "[Claude] choose the vision"),
                                     row(6, "To do", "P0-R13", "[Claude] traceability from UEFN-SAMPLE docs/x.md")]
        lab = make_lab(rows, [])
        r = run(lab, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("worker=cod task=T-003", r.stdout)
        self.assertIn("worker=cod task=T-004", r.stdout)
        self.assertIn("worker=cod task=T-006", r.stdout)
        self.assertIn("skip: T-005", r.stdout)
        self.assertNotIn("skip: T-006", r.stdout)
        self.assertIn("Claude", r.stdout)

    def test_owner_and_uefn_rows_are_skipped_and_listed(self):
        rows = self.rows_active() + [row(3, "To do", "P0-R13", "[Owner] plan/ANSWERS.md"),
                                     row(4, "To do", "P0-R13", "[Cod] live check on UEFN with the editor open tools/x.py"),
                                     row(5, "To do", "P0-R13", "[Cod] tools/ok.py")]
        lab = make_lab(rows, [])
        before = snap(lab)
        r = run(lab, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("skip: T-003", r.stdout)
        self.assertIn("owner", r.stdout.lower())
        self.assertIn("skip: T-004", r.stdout)
        self.assertIn("UEFN", r.stdout)
        self.assertEqual(snap(lab), before)
        self.assertEqual(run(lab).returncode, 0)
        names = self.generated(lab)
        self.assertEqual(len(names), 1)
        self.assertIn("t-005", names[0])
        log = open(os.path.join(lab, "logs", "orchestrator.log"), encoding="utf-8").read()
        self.assertIn("skip: T-003", log)
        self.assertIn("skip: T-004", log)

    def test_generated_packages_validate_and_run_is_idempotent(self):
        rows = self.rows_active() + [row(n, "To do", "P0-R13", "[Cod] tools/g%d.py" % n) for n in range(3, 10)]
        lab = make_lab(rows, [])
        self.assertEqual(run(lab).returncode, 0)
        names = self.generated(lab)
        self.assertEqual(len(names), 5)
        for name in names:
            path = os.path.join(lab, "relay", "inbox", name)
            text = open(path, encoding="utf-8").read()
            self.assertIn("worker: cod", text)
            self.assertIn("executor: cod", text)
            self.assertIn("Acceptance command:", text)
            ok = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "pkg_validate.py"), path],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        before = snap(lab)
        log1 = len(log_lines(lab))
        self.assertEqual(run(lab).returncode, 0)
        self.assertEqual(snap(lab), before)
        self.assertEqual(len(log_lines(lab)), log1)


if __name__ == "__main__":
    unittest.main()
