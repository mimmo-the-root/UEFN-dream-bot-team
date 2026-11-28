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
import shutil

# Add tools to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import pipeline_guardian as pg

def test_check_stall_fresh_lease():
    """Test that fresh lease cursor prevents requeue even with old file mtime."""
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
        
        # Run check_stall
        results = []  # empty results
        stall_result = pg.check_stall(lab, cycle=1, results=results, now=now)
        
        # Should NOT requeue because lease is fresh
        assert stall_result is None or (stall_result.get("requeued") == [] and pkg_name not in stall_result.get("requeued", [])), \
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

if __name__ == "__main__":
    test_check_stall_fresh_lease()
    test_check_stall_stale_lease()
    test_check_stall_no_lease()
    print("\nAll tests passed!")
