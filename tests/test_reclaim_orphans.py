#!/usr/bin/env python3
"""test_reclaim_orphans.py - tests for reclaim_orphans() in relay_lease.py (pkg-526 / T-326-cod-step-2)."""
import json
import os
import shutil
import sys
import tempfile
import time

# Add the lab hooks directory to the path so we can import relay_lease
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "project-template", "Claude", "hooks"))
from relay_lease import reclaim_orphans, pid_alive, pkg_key


def setup_lab():
    """Create a temporary lab directory structure."""
    lab = tempfile.mkdtemp(prefix="test_relay_lease_")
    relay_dir = os.path.join(lab, "relay")
    lease_dir = os.path.join(relay_dir, "lease")
    running_dir = os.path.join(relay_dir, "running")
    outbox_dir = os.path.join(relay_dir, "outbox")
    plan_dir = os.path.join(lab, "plan")

    os.makedirs(lease_dir, exist_ok=True)
    os.makedirs(running_dir, exist_ok=True)
    os.makedirs(outbox_dir, exist_ok=True)
    os.makedirs(plan_dir, exist_ok=True)

    return lab


def teardown_lab(lab):
    """Remove the temporary lab directory."""
    shutil.rmtree(lab, ignore_errors=True)


def test_dead_pid_goes_to_inbox_without_attempt_count():
    """A lease with dead pid, no result, goes to inbox without counting attempt."""
    lab = setup_lab()
    try:
        # Create a running package
        pkg_name = "300-test-dead-pid.md"
        pkg_path = os.path.join(lab, "relay", "running", pkg_name)
        with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("worker: cod\n")

        # Create a lease with dead pid
        lease_name = "300.json"
        lease_path = os.path.join(lab, "relay", "lease", lease_name)
        dead_pid = 99999  # Definitely dead
        lease = {
            "worker": "cod",
            "pid": dead_pid,
            "session": "test-session",
            "token": "dead-token",
            "claimed_at": time.time(),
            "lease_until": time.time() + 600,
            "attempt": 1,
            "cursor": {"calls": 0, "commit": "", "moved_at": time.time()},
            "state": "running",
            "pkg": "300"
        }
        with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lease, f)

        # Call reclaim_orphans with count_attempt=False
        result = reclaim_orphans(lab, reason="test", count_attempt=False, now=time.time())

        # Verify the package is in inbox
        inbox_path = os.path.join(lab, "relay", "inbox", pkg_name)
        assert os.path.exists(inbox_path), f"Package should be in inbox, but not found at {inbox_path}"

        # Verify the lease still has attempt=1 (not incremented)
        with open(lease_path, encoding="utf-8") as f:
            updated_lease = json.load(f)
        assert updated_lease["attempt"] == 1, f"Attempt should remain 1, got {updated_lease['attempt']}"

        # Verify result mentions requeue without counting attempt
        assert any("attempt 1 kept" in r for r in result), f"Expected 'attempt 1 kept' in result, got {result}"

        print("[OK] test_dead_pid_goes_to_inbox_without_attempt_count passed")

    finally:
        teardown_lab(lab)


def test_live_pid_is_never_touched():
    """A lease with live pid is never reclaimed."""
    lab = setup_lab()
    try:
        # Create a running package
        pkg_name = "301-test-live-pid.md"
        pkg_path = os.path.join(lab, "relay", "running", pkg_name)
        with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("worker: cod\n")

        # Create a lease with current pid (live)
        lease_name = "301.json"
        lease_path = os.path.join(lab, "relay", "lease", lease_name)
        current_pid = os.getpid()
        lease = {
            "worker": "cod",
            "pid": current_pid,
            "session": "test-session",
            "token": "live-token",
            "claimed_at": time.time(),
            "lease_until": time.time() + 600,
            "attempt": 1,
            "cursor": {"calls": 0, "commit": "", "moved_at": time.time()},
            "state": "running",
            "pkg": "301"
        }
        with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lease, f)

        # Call reclaim_orphans
        result = reclaim_orphans(lab, reason="test", count_attempt=False, now=time.time())

        # Verify the package is still in running
        assert os.path.exists(pkg_path), f"Package should remain in running, but not found at {pkg_path}"

        # Verify the lease was not modified
        with open(lease_path, encoding="utf-8") as f:
            updated_lease = json.load(f)
        assert updated_lease["pid"] == current_pid, f"Live pid should never be touched, got {updated_lease['pid']}"

        # Verify result mentions nothing was done
        assert any("never touched" in r.lower() or "live" in r.lower() for r in result), \
            f"Expected mention of live pid in result, got {result}"

        print("[OK] test_live_pid_is_never_touched passed")

    finally:
        teardown_lab(lab)


def test_lease_without_file_is_deleted():
    """A lease whose package file is not in running/ is listed in PROBLEMS-FROM-COD.md then deleted."""
    lab = setup_lab()
    try:
        # Create a lease but no package file
        lease_name = "302.json"
        lease_path = os.path.join(lab, "relay", "lease", lease_name)
        lease = {
            "worker": "cod",
            "pid": 99998,  # Dead pid
            "session": "test-session",
            "token": "orphan-token",
            "claimed_at": time.time(),
            "lease_until": time.time() + 600,
            "attempt": 1,
            "cursor": {"calls": 0, "commit": "", "moved_at": time.time()},
            "state": "running",
            "pkg": "302"
        }
        with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lease, f)

        # Call reclaim_orphans
        result = reclaim_orphans(lab, reason="test", count_attempt=False, now=time.time())

        # Verify the lease was deleted
        assert not os.path.exists(lease_path), f"Lease should be deleted, but still exists at {lease_path}"

        # Verify result mentions deleted lease
        assert any("deleted lease 302" in r for r in result), f"Expected 'deleted lease 302' in result, got {result}"

        # Verify PROBLEMS-FROM-COD.md has an entry
        prob_path = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
        assert os.path.exists(prob_path), f"PROBLEMS-FROM-COD.md should exist at {prob_path}"

        with open(prob_path, encoding="utf-8") as f:
            prob_content = f.read()

        assert "package 302" in prob_content, f"PROBLEMS-FROM-COD.md should mention package 302, got: {prob_content}"
        assert "relay/lease/302.json" in prob_content, f"PROBLEMS-FROM-COD.md should mention lease file, got: {prob_content}"

        print("[OK] test_lease_without_file_is_deleted passed")

    finally:
        teardown_lab(lab)


def test_finished_package_with_result_is_skipped():
    """A package with a result file in outbox is never reclaimed."""
    lab = setup_lab()
    try:
        # Create a running package
        pkg_name = "303-test-result.md"
        pkg_path = os.path.join(lab, "relay", "running", pkg_name)
        with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("worker: cod\n")

        # Create a lease with dead pid
        lease_name = "303.json"
        lease_path = os.path.join(lab, "relay", "lease", lease_name)
        dead_pid = 99997
        lease = {
            "worker": "cod",
            "pid": dead_pid,
            "session": "test-session",
            "token": "result-token",
            "claimed_at": time.time(),
            "lease_until": time.time() + 600,
            "attempt": 1,
            "cursor": {"calls": 0, "commit": "", "moved_at": time.time()},
            "state": "running",
            "pkg": "303"
        }
        with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lease, f)

        # Create a result file
        result_name = "303.result.md"
        result_path = os.path.join(lab, "relay", "outbox", result_name)
        with open(result_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Result\n\nDone.\n")

        # Call reclaim_orphans
        result = reclaim_orphans(lab, reason="test", count_attempt=False, now=time.time())

        # Verify the package is still in running
        assert os.path.exists(pkg_path), f"Package should remain in running despite result, got: {result}"

        # Verify the lease was not modified
        with open(lease_path, encoding="utf-8") as f:
            updated_lease = json.load(f)
        assert updated_lease["pid"] == dead_pid, f"Lease should not be modified when result exists, got: {result}"

        # Verify result mentions nothing was done
        assert any("skipped" in r.lower() for r in result), \
            f"Expected mention of skipped package in result, got: {result}"

        print("[OK] test_finished_package_with_result_is_skipped passed")

    finally:
        teardown_lab(lab)


def test_cursor_older_than_grace_is_requeued():
    """A lease with no pid but cursor older than grace period is requeued."""
    lab = setup_lab()
    try:
        # Create a running package
        pkg_name = "304-test-cursor-old.md"
        pkg_path = os.path.join(lab, "relay", "running", pkg_name)
        with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("worker: opencode\n")

        # Create a lease with no pid but very old cursor
        lease_name = "304.json"
        lease_path = os.path.join(lab, "relay", "lease", lease_name)
        old_time = time.time() - (21 * 60)  # 21 minutes ago (older than 20 min grace for opencode)
        lease = {
            "worker": "opencode",
            "pid": None,
            "session": "test-session",
            "token": "old-cursor-token",
            "claimed_at": old_time,
            "lease_until": old_time + 600,
            "attempt": 1,
            "cursor": {"calls": 0, "commit": "", "moved_at": old_time},
            "state": "running",
            "pkg": "304"
        }
        with open(lease_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lease, f)

        # Call reclaim_orphans
        result = reclaim_orphans(lab, reason="test", count_attempt=False, now=time.time())

        # Verify the package is in inbox
        inbox_path = os.path.join(lab, "relay", "inbox", pkg_name)
        assert os.path.exists(inbox_path), f"Package should be in inbox, got: {result}"

        # Verify the lease was not deleted
        assert os.path.exists(lease_path), f"Lease should still exist, got: {result}"

        print("[OK] test_cursor_older_than_grace_is_requeued passed")

    finally:
        teardown_lab(lab)


if __name__ == "__main__":
    print("Running test_reclaim_orphans.py...\n")

    test_dead_pid_goes_to_inbox_without_attempt_count()
    test_live_pid_is_never_touched()
    test_lease_without_file_is_deleted()
    test_finished_package_with_result_is_skipped()
    test_cursor_older_than_grace_is_requeued()

    print("\n[OK] All tests passed!")
