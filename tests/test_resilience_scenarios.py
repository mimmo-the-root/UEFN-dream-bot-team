#!/usr/bin/env python3
"""Five T-154 failure scenarios: each degrades locally and writes one cause line."""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import resilience as R

T0 = 1795000000.0


class Tests(unittest.TestCase):
    def assert_case(self, result, log, cause):
        self.assertTrue(result["degraded"])
        self.assertNotIn("caught ", result["reason"])
        self.assertIn(cause, result["reason"])
        lines = Path(log).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn(result["scenario"], lines[0])
        self.assertIn(cause, lines[0])

    def test_provider_answers_429(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "resilience.log")
            now = time.time()
            result = R.provider_429(["pa", "pb"], 429, "5", lambda: now, log)
            self.assert_case(result, log, "rate_limit")
            self.assertEqual(result["pause_s"], 5)
            self.assertEqual(result["fallback"], "pb")

    def test_empty_usage_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = os.path.join(tmp, "usage-72h.json")
            Path(ledger).write_text("", encoding="utf-8", newline="\n")
            log = os.path.join(tmp, "resilience.log")
            result = R.empty_usage_file(ledger, T0, T0 + 60, log)
            self.assert_case(result, log, "unknown/none")
            self.assertEqual((result["model"], result["source"]), ("unknown", "none"))

    def test_missing_hook_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "resilience.log")
            component = {"name": "custom", "cmd": [sys.executable, os.path.join(tmp, "not_installed.py")]}
            result = R.missing_hook(component, os.path.join(tmp, "lab"), log)
            self.assert_case(result, log, "missing script")
            self.assertEqual(result["fallback"], "skip this component and continue")

    def test_task_sha_not_reachable(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            for args in (["init", "-q"], ["config", "user.email", "test.invalid"],
                         ["config", "user.name", "test"]):
                subprocess.run(["git", "-C", str(repo)] + args, check=True, capture_output=True, text=True)
            (repo / "note.txt").write_text("one", encoding="utf-8", newline="\n")
            subprocess.run(["git", "-C", str(repo), "add", "note.txt"], check=True, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "init"], check=True, capture_output=True, text=True)
            branch = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
                                    check=True, capture_output=True, text=True).stdout.strip()
            log = os.path.join(tmp, "resilience.log")
            result = R.unreachable_sha(str(repo), branch, "T-999",
                                       "deadbeefdeadbeefdeadbeefdeadbeefdeadbeef", log)
            self.assert_case(result, log, "not reachable")
            self.assertEqual(result["fails"], 1)

    def test_dead_free_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            usage = {"models": {
                "dead/m1": {"provider": "dead", "model": "m1", "requests": 10, "errors": 10,
                            "rate_limited": 10, "server_errors": 0, "input": 0, "output": 0},
                "alive/m1": {"provider": "alive", "model": "m1", "requests": 10, "errors": 0,
                             "input": 100, "output": 100}}}
            log = os.path.join(tmp, "resilience.log")
            result = R.dead_free_provider(usage, "dead", ["dead", "alive"], log)
            self.assert_case(result, log, "0% success")
            self.assertEqual(result["fallback"], "alive")
            self.assertEqual(result["chain"], ["alive"])


if __name__ == "__main__":
    unittest.main()
