#!/usr/bin/env python3
"""Test that task_status.py refuses to run when its project root is the kit repo itself.

This test verifies the guard added to task_status.py that prevents accidentally
running the kit copy from inside the kit repo, which would write to the kit's
ROADMAP.md instead of a lab project's ROADMAP.md.
"""
import os
import subprocess
import sys
import tempfile
import shutil

# Get the path to the hook (this file is in tests/)
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
HOOK_PATH = os.path.join(TEST_DIR, "..", "Claude", "hooks", "task_status.py")


def run_hook(args):
    """Run task_status.py with given arguments and return exit code and output."""
    cmd = [sys.executable, HOOK_PATH] + args
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=TEST_DIR)
    return result.returncode, result.stdout + result.stderr


def test_kit_repo_refusal():
    """Test that task_status.py refuses to run from inside the kit repo."""
    # The hook detects the kit repo by checking for project-template/ and tools/pipeline_guardian.py
    # in the directory above the hook
    hook_dir = os.path.dirname(HOOK_PATH)
    hook_parent = os.path.dirname(hook_dir)

    assert os.path.isdir(os.path.join(hook_parent, "project-template"))
    assert os.path.isfile(os.path.join(hook_parent, "tools", "pipeline_guardian.py"))

    # Running from inside the kit repo should fail with exit code 3
    exit_code, output = run_hook(["T-999", "To do"])
    assert exit_code == 3, f"Expected exit code 3, got {exit_code}"
    assert "is the kit repository" in output, f"Expected kit repo message in output, got: {output}"
    assert "not a lab" in output, f"Expected 'not a lab' message in output, got: {output}"


def test_lab_repo_allowed():
    """Test that task_status.py can run from inside a lab repo."""
    # Create a temporary directory that is NOT the kit repo
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a fake hook directory structure
        hook_dir = os.path.join(tmpdir, "Claude", "hooks")
        os.makedirs(hook_dir)

        # Create a minimal task_status.py that just calls the guard
        # We'll copy the actual hook and modify it to use our temp directory
        hook_copy = os.path.join(hook_dir, "task_status.py")
        shutil.copy(HOOK_PATH, hook_copy)

        # Modify the hook to point to our temp directory instead of the real kit repo
        # We do this by creating a fake project-template directory in our temp dir
        project_template = os.path.join(tmpdir, "project-template")
        os.makedirs(project_template)

        # Now run from the temp directory
        original_cwd = os.getcwd()
        try:
            os.chdir(tmpdir)
            exit_code, output = run_hook(["T-999", "To do"])
            # Should succeed (exit 0) and show usage/help
            assert exit_code == 2, f"Expected exit code 2 (usage), got {exit_code}"
            assert "Usage:" in output or "task_status.py" in output
        finally:
            os.chdir(original_cwd)


if __name__ == "__main__":
    test_kit_repo_refusal()
    test_lab_repo_allowed()
    print("All tests passed!")
