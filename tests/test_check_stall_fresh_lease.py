#!/usr/bin/env python3
"""
Test: check_stall should NOT requeue a package in running/ with an old file mtime
but a fresh lease cursor (moved_at within STALL_MIN minutes).
"""
import os
import sys
import time
import json
import tempfile

# Add tools to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import pipeline_guardian as pg

FLAT_CYCLES = pg.FLAT_CYCLES

def test_check_stall_fresh_lease():
    """
    Test that fresh lease cursor prevents requeue even with old file mtime
    after FLAT_CYCLES cycles of flat progress.

    Reproduces the bug: after FLAT_CYCLES=3 cycles of flat progress,
    check_stall requeues running[0] even though its lease cursor is fresh.
    """
    # Create a temporary lab directory
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        running_dir = os.path.join(relay_dir, "running")
        lease_dir = os.path.join(relay_dir, "lease")
        os.makedirs(running_dir, exist_ok=True)
        os.makedirs(lease_dir, exist_ok=True)

        # Create a package file in running/ with OLD mtime (older than STALL_MIN=60min)
        pkg_name = "518-t-318-test-package.md"
        pkg_path = os.path.join(running_dir, pkg_name)
        with open(pkg_path, "w") as f:
            f.write("test package content")

        # Set mtime to 90 minutes ago (older than STALL_MIN=60)
        old_time = time.time() - (90 * 60)
        os.utime(pkg_path, (old_time, old_time))

        # Create a FRESH lease with cursor.moved_at = now (within STALL_MIN)
        # relay_lease.pkg_key() maps a package name to its numeric lease key.
        lease_key = pg.relay_lease.pkg_key(pkg_name)
        lease_path = os.path.join(lease_dir, lease_key + ".json")
        now = time.time()
        lease_data = {
            "cursor": {
                "calls": 5,
                "commit": "abc123",
                "moved_at": now  # Fresh lease - moved just now
            },
            "state": "claimed",
            "pkg": os.path.splitext(pkg_name)[0]
        }
        with open(lease_path, "w") as f:
            json.dump(lease_data, f)

        # Run check_stall FLAT_CYCLES times with identical inputs (flat progress)
        results = []  # empty results, nothing changes between cycles
        stall_result = None
        for cycle in range(FLAT_CYCLES):
            stall_result = pg.check_stall(lab, cycle=cycle + 1, results=results, now=now)

        # On cycle FLAT_CYCLES, the flat-metric rule fires.
        # Package should NOT be requeued because lease is fresh.
        assert stall_result is None or pkg_name not in stall_result.get("requeued", []), \
            f"Package should NOT be requeued because lease is fresh, but got: {stall_result}"

        # Verify package is still in running/ (not moved to inbox)
        assert os.path.exists(pkg_path), "Package should still be in running/"

        # Verify it was NOT moved to inbox
        inbox_path = os.path.join(relay_dir, "inbox", pkg_name)
        assert not os.path.exists(inbox_path), "Package should NOT be in inbox/"

        print("[OK] Test passed: Fresh lease cursor prevents requeue despite old file mtime")

def test_check_stall_stale_lease():
    """Test that stale lease cursor DOES requeue a package with old file mtime."""
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        running_dir = os.path.join(relay_dir, "running")
        lease_dir = os.path.join(relay_dir, "lease")
        os.makedirs(running_dir, exist_ok=True)
        os.makedirs(lease_dir, exist_ok=True)

        pkg_name = "519-t-319-test-package.md"
        pkg_path = os.path.join(running_dir, pkg_name)
        with open(pkg_path, "w") as f:
            f.write("test package content")

        # Set mtime to 90 minutes ago
        old_time = time.time() - (90 * 60)
        os.utime(pkg_path, (old_time, old_time))

        # Create a STALE lease with cursor.moved_at = 120 minutes ago (older than STALL_MIN)
        lease_key = pg.relay_lease.pkg_key(pkg_name)
        lease_path = os.path.join(lease_dir, lease_key + ".json")
        now = time.time()
        stale_time = now - (120 * 60)
        lease_data = {
            "cursor": {
                "calls": 5,
                "commit": "abc123",
                "moved_at": stale_time  # Stale lease - moved 120 min ago
            },
            "state": "claimed",
            "pkg": os.path.splitext(pkg_name)[0]
        }
        with open(lease_path, "w") as f:
            json.dump(lease_data, f)

        # Run check_stall
        results = []
        stall_result = pg.check_stall(lab, cycle=1, results=results, now=now)

        # Should requeue because lease is stale
        assert stall_result is not None, "Should have stall result"
        assert pkg_name in stall_result.get("requeued", []), \
            f"Package should be requeued because lease is stale, but got: {stall_result}"

        # Verify package was moved to inbox
        inbox_path = os.path.join(relay_dir, "inbox", pkg_name)
        assert os.path.exists(inbox_path), "Package should be in inbox/"

        # Verify it was removed from running
        assert not os.path.exists(pkg_path), "Package should be removed from running/"

        print("[OK] Test passed: Stale lease cursor allows requeue with old file mtime")

def test_check_stall_no_lease():
    """Test that no lease file = treat as stale (requeue based on file mtime)."""
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        running_dir = os.path.join(relay_dir, "running")
        os.makedirs(running_dir, exist_ok=True)

        pkg_name = "520-t-320-test-package.md"
        pkg_path = os.path.join(running_dir, pkg_name)
        with open(pkg_path, "w") as f:
            f.write("test package content")

        # Set mtime to 90 minutes ago
        old_time = time.time() - (90 * 60)
        os.utime(pkg_path, (old_time, old_time))

        # NO lease file

        # Run check_stall
        now = time.time()
        results = []
        stall_result = pg.check_stall(lab, cycle=1, results=results, now=now)

        # Should requeue because no lease (treated as stale)
        assert stall_result is not None, "Should have stall result"
        assert pkg_name in stall_result.get("requeued", []), \
            f"Package should be requeued because no lease, but got: {stall_result}"

        print("[OK] Test passed: No lease file treated as stale")

def test_check_stall_fresh_lease_with_cod_activity():
    """
    Test that check_stall does NOT requeue a package with an old file mtime
    but fresh cod-activity.jsonl rows (moved_at within STALL_MIN).
    """
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        running_dir = os.path.join(relay_dir, "running")
        lease_dir = os.path.join(relay_dir, "lease")
        logs_dir = os.path.join(lab, "logs")
        os.makedirs(running_dir, exist_ok=True)
        os.makedirs(lease_dir, exist_ok=True)
        os.makedirs(logs_dir, exist_ok=True)

        pkg_name = "559-t-616-test-package.md"
        pkg_path = os.path.join(running_dir, pkg_name)
        with open(pkg_path, "w") as f:
            f.write("test package content")

        # Set mtime to 90 minutes ago (older than STALL_MIN=60)
        old_time = time.time() - (90 * 60)
        os.utime(pkg_path, (old_time, old_time))

        # Create a FRESH lease with cursor.moved_at = now
        lease_key = pg.relay_lease.pkg_key(pkg_name)
        lease_path = os.path.join(lease_dir, lease_key + ".json")
        now = time.time()
        lease_data = {
            "cursor": {
                "calls": 10,
                "commit": "abc123",
                "moved_at": now
            },
            "state": "claimed",
            "pkg": os.path.splitext(pkg_name)[0]
        }
        with open(lease_path, "w") as f:
            json.dump(lease_data, f)

        # Write fresh cod-activity.jsonl row for this package (moved_at within STALL_MIN)
        act_path = os.path.join(logs_dir, "cod-activity.jsonl")
        act_row = {
            "ts": int(now),
            "event": "Commit",
            "worker": "cod",
            "pkg": pkg_name,
            "ok": True,
            "blocked": False,
            "reason": "test"
        }
        with open(act_path, "a") as f:
            f.write(json.dumps(act_row) + "\n")

        # Run check_stall FLAT_CYCLES times with identical inputs (flat progress)
        results = []
        stall_result = None
        for cycle in range(FLAT_CYCLES):
            stall_result = pg.check_stall(lab, cycle=cycle + 1, results=results, now=now)

        # Package should NOT be requeued because lease is fresh (existing behavior)
        assert stall_result is None or pkg_name not in stall_result.get("requeued", []), \
            f"Package should NOT be requeued because lease is fresh, but got: {stall_result}"

        # Verify package is still in running/
        assert os.path.exists(pkg_path), "Package should still be in running/"

        print("[OK] Test passed: Fresh lease cursor prevents requeue despite old file mtime")

def test_check_stall_stale_lease_with_cod_activity():
    """
    Test that check_stall DOES requeue a package with an old file mtime
    and stale lease cursor (moved_at older than STALL_MIN), even if
    there are fresh cod-activity.jsonl rows for OTHER packages.
    """
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        running_dir = os.path.join(relay_dir, "running")
        lease_dir = os.path.join(relay_dir, "lease")
        logs_dir = os.path.join(lab, "logs")
        os.makedirs(running_dir, exist_ok=True)
        os.makedirs(lease_dir, exist_ok=True)
        os.makedirs(logs_dir, exist_ok=True)

        pkg_name = "559-t-616-test-package.md"
        pkg_path = os.path.join(running_dir, pkg_name)
        with open(pkg_path, "w") as f:
            f.write("test package content")

        # Set mtime to 90 minutes ago
        old_time = time.time() - (90 * 60)
        os.utime(pkg_path, (old_time, old_time))

        # Create a STALE lease with cursor.moved_at = 120 minutes ago
        lease_key = pg.relay_lease.pkg_key(pkg_name)
        lease_path = os.path.join(lease_dir, lease_key + ".json")
        now = time.time()
        stale_time = now - (120 * 60)
        lease_data = {
            "cursor": {
                "calls": 10,
                "commit": "abc123",
                "moved_at": stale_time
            },
            "state": "claimed",
            "pkg": os.path.splitext(pkg_name)[0]
        }
        with open(lease_path, "w") as f:
            json.dump(lease_data, f)

        # Write FRESH cod-activity.jsonl rows for OTHER packages
        act_path = os.path.join(logs_dir, "cod-activity.jsonl")
        other_pkg = "560-t-617-other-package.md"
        for i in range(3):
            act_row = {
                "ts": int(now - i * 30),
                "event": "Commit",
                "worker": "cod",
                "pkg": other_pkg,
                "ok": True,
                "blocked": False,
                "reason": "test"
            }
            with open(act_path, "a") as f:
                f.write(json.dumps(act_row) + "\n")

        # Run check_stall
        results = []
        stall_result = pg.check_stall(lab, cycle=1, results=results, now=now)

        # Should requeue because lease is stale (existing behavior)
        assert stall_result is not None, "Should have stall result"
        assert pkg_name in stall_result.get("requeued", []), \
            f"Package should be requeued because lease is stale, but got: {stall_result}"

        # Verify package was moved to inbox
        inbox_path = os.path.join(relay_dir, "inbox", pkg_name)
        assert os.path.exists(inbox_path), "Package should be in inbox/"

        print("[OK] Test passed: Stale lease cursor allows requeue despite fresh cod-activity for other packages")

def test_check_stall_flat_metric_running_empty_inbox_not_empty():
    """
    Test that check_stall DOES stop the guardian and requeue when:
    - running/ is empty
    - inbox/ is not empty
    - progress_fingerprint is flat for FLAT_CYCLES cycles
    This is the existing behavior that should be preserved.
    """
    with tempfile.TemporaryDirectory() as lab:
        relay_dir = os.path.join(lab, "relay")
        done_dir = os.path.join(relay_dir, "done")
        inbox_dir = os.path.join(relay_dir, "inbox")
        logs_dir = os.path.join(lab, "logs")
        plan_dir = os.path.join(lab, "plan")
        os.makedirs(done_dir, exist_ok=True)
        os.makedirs(inbox_dir, exist_ok=True)
        os.makedirs(logs_dir, exist_ok=True)
        os.makedirs(plan_dir, exist_ok=True)

        # Create a feedback line with COMMITTED (to make fingerprint stable)
        fb_path = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
        with open(fb_path, "w") as f:
            f.write("Some feedback\nCOMMITTED: test commit\nMore feedback\n")

        # Create two packages in inbox (not in running)
        pkg1 = "560-t-617-package1.md"
        pkg2 = "561-t-618-package2.md"
        with open(os.path.join(inbox_dir, pkg1), "w") as f:
            f.write("package 1")
        with open(os.path.join(inbox_dir, pkg2), "w") as f:
            f.write("package 2")

        # running/ is empty, done/ is empty, fingerprint is flat (0 done, 0 results, last line stable)
        # Run check_stall 4 times with the same fingerprint (simulating FLAT_CYCLES=3)
        results = []
        now = time.time()
        for cycle in range(4):
            stall_result = pg.check_stall(lab, cycle=cycle+1, results=results, now=now)
            # After 3 cycles of flat progress with empty running, the guardian
            # stops and notes the first inbox package (existing behavior).
            # After a stall, the flat counter resets, so cycle 4 returns None.
            if cycle < 2 or cycle == 3:
                assert stall_result is None, f"Should not stop on cycle {cycle+1}"
            else:
                assert stall_result is not None, f"Should stop on cycle {cycle+1} after 3 flat cycles"
                assert "560-t-617-package1.md" in stall_result.get("noted", []), \
                    f"First inbox package should be noted in stall result, got: {stall_result}"

        print("[OK] Test passed: Flat metric with empty running does not stop guardian (existing behavior)")

if __name__ == "__main__":
    test_check_stall_fresh_lease()
    test_check_stall_stale_lease()
    test_check_stall_no_lease()
    test_check_stall_fresh_lease_with_cod_activity()
    test_check_stall_stale_lease_with_cod_activity()
    test_check_stall_flat_metric_running_empty_inbox_not_empty()
    print("\nAll tests passed!")
