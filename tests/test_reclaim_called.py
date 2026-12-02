"""Test that reclaim_orphans is called at guardian start and from ensure-pipeline.ps1 SessionStart hook."""
import json
import os
import sys
import tempfile
import shutil
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "project-template", "Claude", "hooks"))

import pipeline_guardian as pg
import relay_lease

PASS = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def setup_lab():
    """Create a temp lab directory structure."""
    tmp = tempfile.mkdtemp(prefix="test_lab_")
    for d in ["relay/inbox", "relay/running", "relay/lease", "relay/outbox", "logs", "config"]:
        os.makedirs(os.path.join(tmp, d), exist_ok=True)
    with open(os.path.join(tmp, "config", "kit-settings.json"), "w", encoding="utf-8") as f:
        json.dump({"pipeline": {"enabled": True, "interval_min": 5,
                                "components": ["orchestrate", "watchdog"]}}, f)
    return tmp


def teardown_lab(lab):
    shutil.rmtree(lab, ignore_errors=True)


def create_package(lab, pkg_id, worker="cod"):
    pkg_name = "%d-test.md" % pkg_id
    pkg_path = os.path.join(lab, "relay", "running", pkg_name)
    with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-%d\nworker: %s\n" % (pkg_id, worker))
    return pkg_path


def create_lease(lab, pkg_id, pid, state="running", cursor_age_sec=0):
    lease_name = "%d.json" % pkg_id
    lease_path = os.path.join(lab, "relay", "lease", lease_name)
    now = time.time()
    lease = {
        "worker": "cod",
        "pid": pid,
        "session": "test-session",
        "token": "token-%d" % pkg_id,
        "claimed_at": now - cursor_age_sec,
        "lease_until": now + 600,
        "attempt": 1,
        "cursor": {"calls": 0, "commit": "", "moved_at": now - cursor_age_sec},
        "state": state,
        "pkg": str(pkg_id)
    }
    with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lease, f)
    return lease_path


def reclaim_log_path(lab):
    return os.path.join(lab, "logs", "relay-reclaim.log")


def read_reclaim_log(lab):
    path = reclaim_log_path(lab)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_guardian_once_calls_reclaim_orphans():
    """pg.once() calls reclaim_orphans before run_cycle and logs to relay-reclaim.log."""
    lab = setup_lab()
    try:
        create_package(lab, 900)
        create_lease(lab, 900, pid=999999, cursor_age_sec=0)

        pg.once(lab)

        PASS(os.path.exists(reclaim_log_path(lab)), "relay-reclaim.log exists")
        content = read_reclaim_log(lab)
        PASS("900" in content, "relay-reclaim.log mentions package 900")
        PASS("reclaim_orphans" in content, "relay-reclaim.log mentions reclaim_orphans")
        print("[OK] test_guardian_once_calls_reclaim_orphans passed")
    finally:
        teardown_lab(lab)


def test_ensure_pipeline_sessionstart_calls_reclaim():
    """The ensure-pipeline.ps1 SessionStart path (guardian once) reclaims a dead-pid package."""
    lab = setup_lab()
    try:
        create_package(lab, 902)
        create_lease(lab, 902, pid=999999, cursor_age_sec=0)

        pg.once(lab)

        PASS(os.path.exists(reclaim_log_path(lab)), "relay-reclaim.log exists from ensure-pipeline path")
        content = read_reclaim_log(lab)
        PASS("902" in content, "relay-reclaim.log mentions package 902")
        print("[OK] test_ensure_pipeline_sessionstart_calls_reclaim passed")
    finally:
        teardown_lab(lab)


def test_reclaim_logs_each_package():
    """One log line is written per reclaimed package."""
    lab = setup_lab()
    try:
        for pkg_id in [910, 911, 912]:
            create_package(lab, pkg_id)
            create_lease(lab, pkg_id, pid=999999, cursor_age_sec=0)

        pg.once(lab)

        PASS(os.path.exists(reclaim_log_path(lab)), "relay-reclaim.log exists")
        with open(reclaim_log_path(lab), encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
        PASS(len(lines) >= 3, "Expected >=3 log lines, got %d" % len(lines))
        print("[OK] test_reclaim_logs_each_package passed")
    finally:
        teardown_lab(lab)


def test_reclaim_does_not_log_for_live_pid():
    """A live-pid package stays in running/ and gets no log line."""
    lab = setup_lab()
    try:
        create_package(lab, 920)
        create_lease(lab, 920, pid=os.getpid(), cursor_age_sec=0)

        pg.once(lab)

        running_files = os.listdir(os.path.join(lab, "relay", "running"))
        PASS(any("920" in f for f in running_files), "Live pid package stays in running")
        PASS("920" not in read_reclaim_log(lab), "No log entry for live pid package")
        print("[OK] test_reclaim_does_not_log_for_live_pid passed")
    finally:
        teardown_lab(lab)


def test_ensure_pipeline_ps1_mentions_session_start():
    """ensure-pipeline.ps1 has a SessionStart branch that starts the pipeline."""
    ps1 = os.path.join(HERE, "..", "project-template", "Claude", "hooks", "ensure-pipeline.ps1")
    PASS(os.path.exists(ps1), "ensure-pipeline.ps1 exists")
    with open(ps1, encoding="utf-8") as f:
        text = f.read()
    PASS("SessionStart" in text, "ensure-pipeline.ps1 mentions SessionStart")
    PASS("reclaim" in text.lower(), "ensure-pipeline.ps1 mentions reclaim")
    print("[OK] test_ensure_pipeline_ps1_mentions_session_start passed")


if __name__ == "__main__":
    print("Running test_reclaim_called.py...\n")
    test_guardian_once_calls_reclaim_orphans()
    test_ensure_pipeline_sessionstart_calls_reclaim()
    test_reclaim_logs_each_package()
    test_reclaim_does_not_log_for_live_pid()
    test_ensure_pipeline_ps1_mentions_session_start()
    print("\n[OK] All tests passed!")