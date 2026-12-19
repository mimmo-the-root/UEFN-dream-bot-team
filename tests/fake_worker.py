"""Helper for tests that need the worker program to exist (T-796 follow-up). Not a test.

A runner (GitHub Actions) has neither Claude Code nor OpenCode. The watchdog then says "cod: not installed" and holds the package
before the budget part these tests look at. A test that is about the budget or the decision line calls `with_cod()` so that the
watchdog finds a fake `claude` that never runs (the tests always pass their own --run-cmd / --free-cmd), and `lab_worker(lab)` to
force pipeline.worker=cod in its temp lab. Production code is not touched.
"""
import json
import os
import tempfile


def bin_dir(*names):
    d = tempfile.mkdtemp(prefix="fake-worker-bin-")
    for n in names:
        p = os.path.join(d, n + (".cmd" if os.name == "nt" else ""))
        with open(p, "w", newline="\n") as f:
            f.write("@echo off\r\nexit /b 0\r\n" if os.name == "nt" else "#!/bin/sh\nexit 0\n")
        os.chmod(p, 0o755)
    return d


def with_cod(env=None):
    """Put a fake claude first on PATH. env=None: this process (os.environ); else that dict is changed and returned."""
    target = os.environ if env is None else env
    target["PATH"] = bin_dir("claude") + os.pathsep + target.get("PATH", "")
    return target


def lab_worker(lab, value="cod"):
    """Force pipeline.worker in the temp lab's project settings (the project is the folder that holds the lab)."""
    d = os.path.join(lab, "config")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "kit-settings.json"), "w") as f:
        json.dump({"pipeline": {"worker": value}}, f)
