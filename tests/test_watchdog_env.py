"""T-616: Test that run tokens actually reach child processes (REAL start path)."""
import os
import sys
import json
import time
import tempfile
import subprocess
from pathlib import Path

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "tools"))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))


def setup_lab(tmpdir):
    """Create minimal lab structure."""
    lab = Path(tmpdir)
    (lab / "relay" / "inbox").mkdir(parents=True, exist_ok=True)
    (lab / "relay" / "lease").mkdir(parents=True, exist_ok=True)
    (lab / "relay" / "done").mkdir(parents=True, exist_ok=True)
    (lab / "relay" / "running").mkdir(parents=True, exist_ok=True)
    (lab / "logs").mkdir(parents=True, exist_ok=True)
    return lab


def write_stub_cmd(marker_file):
    """Create a stub Python command that writes UEFN_RUN_TOKEN and UEFN_PACKAGE_ID to a file."""
    # Use Python's repr() to safely quote the marker path
    marker_repr = repr(str(marker_file))
    stub_code = f'''import os, json
marker = {marker_repr}
data = {{
    "UEFN_RUN_TOKEN": os.environ.get("UEFN_RUN_TOKEN", ""),
    "UEFN_PACKAGE_ID": os.environ.get("UEFN_PACKAGE_ID", ""),
    "COD_PACKAGE_ID": os.environ.get("COD_PACKAGE_ID", ""),
    "CLAUDE_PACKAGE_ID": os.environ.get("CLAUDE_PACKAGE_ID", ""),
    "CLAUDE_SESSION_ID": os.environ.get("CLAUDE_SESSION_ID", ""),
}}
with open(marker, "w") as f:
    json.dump(data, f)
'''
    # Write stub to a temp file instead of inline to avoid quoting hell
    stub_file = marker_file.parent / "stub.py"
    stub_file.write_text(stub_code)
    return f'"{sys.executable}" "{stub_file}"'


def test_start_run_passes_token_to_child():
    """start_run with env= parameter uses it (direct call, not full run() path)."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        lab = setup_lab(tmpdir)
        marker = lab / "child_env.json"
        pkg_path = lab / "relay" / "inbox" / "test-t-616.md"
        pkg_path.write_text("id: pkg-test\ndo: test token reaches child\n")

        import watchdog as wd

        test_env = os.environ.copy()
        test_env["UEFN_RUN_TOKEN"] = "direct-token-xyz"
        test_env["UEFN_PACKAGE_ID"] = "pkg-test"
        test_env["COD_PACKAGE_ID"] = "pkg-test"
        test_env["CLAUDE_PACKAGE_ID"] = "pkg-test"

        run_cmd = write_stub_cmd(marker)
        pid = wd.start_run(run_cmd, str(pkg_path), str(lab), env=test_env)

        assert isinstance(pid, str), "start_run must return the package id string"
        assert pid == "test-t-616"

        for _ in range(50):
            if marker.exists():
                break
            time.sleep(0.1)

        assert marker.exists()
        child_env = json.loads(marker.read_text())
        assert child_env["UEFN_RUN_TOKEN"] == "direct-token-xyz"
        assert child_env["UEFN_PACKAGE_ID"] == "pkg-test"
        assert child_env["COD_PACKAGE_ID"] == "pkg-test"
        assert child_env["CLAUDE_PACKAGE_ID"] == "pkg-test"
        print("test_start_run_passes_token_to_child: ok")


def test_real_wake_opencode_passes_token_to_child():
    """REAL start: wake_opencode claims the lease FIRST, then the child gets that exact token."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        lab = setup_lab(tmpdir)

        # Write an opencode package (the worker comes from the header, not the filename)
        pkg_path = lab / "relay" / "inbox" / "616-t-616-oc-token.md"
        pkg_path.write_text("id: pkg-oc\nworker: opencode\ndo: test opencode token\n")

        marker = lab / "oc_child_env.json"
        run_cmd = write_stub_cmd(marker)

        import watchdog as wd
        import relay_lease as rl

        now = time.time()

        # Run the REAL wake_opencode path
        wd.wake_opencode(
            str(lab),
            now=now,
            st={},
            oc_cmd=run_cmd,
            idle_min=0,
            dry_run=False,
        )

        # Wait for the child to write its marker (max 10s - spawn can be slow)
        for _ in range(100):
            if marker.exists():
                break
            time.sleep(0.1)

        assert marker.exists(), "OpenCode child process did not write the marker file"

        child_env = json.loads(marker.read_text())

        # Read the lease file that wake_opencode claimed
        # relay_lease.pkg_key() extracts the numeric prefix from the filename
        lease_key = rl.pkg_key("616-t-616-oc-token.md")  # -> "616"
        lease_file = lab / "relay" / "lease" / f"{lease_key}.json"
        assert lease_file.exists(), f"Lease file not found: {lease_file}"
        lease = json.loads(lease_file.read_text())

        # The child MUST have received the EXACT token from the lease
        assert child_env["UEFN_RUN_TOKEN"] == lease["token"], (
            f"OpenCode child token mismatch: got {child_env['UEFN_RUN_TOKEN']!r}, "
            f"expected {lease['token']!r} from lease"
        )
        assert child_env["UEFN_PACKAGE_ID"] == "616-t-616-oc-token"
        assert child_env["COD_PACKAGE_ID"] == "616-t-616-oc-token"
        assert child_env["CLAUDE_PACKAGE_ID"] == "616-t-616-oc-token"

        print("test_real_wake_opencode_passes_token_to_child: ok")


def test_start_run_direct_with_env():
    """start_run with explicit env= parameter uses it."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        lab = setup_lab(tmpdir)
        marker = lab / "direct_env.json"
        pkg_path = lab / "test-direct.md"
        pkg_path.write_text("id: pkg-direct\ndo: direct test\n")

        import watchdog as wd

        test_env = os.environ.copy()
        test_env["UEFN_RUN_TOKEN"] = "direct-token-xyz"
        test_env["UEFN_PACKAGE_ID"] = "pkg-direct"
        test_env["COD_PACKAGE_ID"] = "pkg-direct"
        test_env["CLAUDE_PACKAGE_ID"] = "pkg-direct"

        run_cmd = write_stub_cmd(marker)
        pid = wd.start_run(run_cmd, str(pkg_path), str(lab), env=test_env)

        assert isinstance(pid, str), "start_run must return the package id string"
        assert pid == "test-direct"

        for _ in range(50):
            if marker.exists():
                break
            time.sleep(0.1)

        assert marker.exists()
        child_env = json.loads(marker.read_text())
        assert child_env["UEFN_RUN_TOKEN"] == "direct-token-xyz"
        assert child_env["UEFN_PACKAGE_ID"] == "pkg-direct"
        print("test_start_run_direct_with_env: ok")


if __name__ == "__main__":
    test_start_run_passes_token_to_child()
    test_real_wake_opencode_passes_token_to_child()
    test_start_run_direct_with_env()
    print("All tests passed")