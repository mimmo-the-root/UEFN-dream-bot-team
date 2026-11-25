#!/usr/bin/env python3
"""Tests for the daily real-use log (T-153)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "realuse_log.py"
NUMBERS = {"blocked_windows_per_day": 1.0, "context_losses_per_package": "unknown",
           "paid_token_share": 0.0059, "first_pass_acceptance_free": "unknown",
           "weekly_pro_use": 0.0001, "owner_interventions_per_day": "unknown"}


def run(tmp, date, notes="note", robustness="rob.json"):
    cmd = [sys.executable, str(TOOL), "--date", date, "--notes", notes,
           "--robustness", str(Path(tmp) / robustness), "--log", str(Path(tmp) / "LOG.md")]
    return subprocess.run(cmd, capture_output=True, text=True)


class RealUseLog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "rob.json").write_text(json.dumps({"numbers": NUMBERS}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        text = (Path(self.tmp.name) / "LOG.md").read_text(encoding="utf-8")
        return [l for l in text.splitlines() if l.startswith("| 20")]

    def test_first_run_appends_one_row_with_the_six_numbers(self):
        r = run(self.tmp.name, "2026-11-25")
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows()
        self.assertEqual(len(rows), 1)
        self.assertIn("| 1.0 | unknown | unknown | 0.0059 | unknown | 0.0001 |", rows[0])

    def test_same_date_twice_does_not_duplicate(self):
        run(self.tmp.name, "2026-11-25")
        r = run(self.tmp.name, "2026-11-25", notes="other")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(self.rows()), 1)

    def test_other_date_adds_a_row(self):
        run(self.tmp.name, "2026-11-25")
        run(self.tmp.name, "2026-11-26")
        self.assertEqual(len(self.rows()), 2)

    def test_missing_source_writes_unknown_not_invented_numbers(self):
        r = run(self.tmp.name, "2026-11-25", robustness="absent.json")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(self.rows()[0].count("unknown"), 6)

    def test_bad_date_is_rejected(self):
        self.assertEqual(run(self.tmp.name, "25/11/2026").returncode, 2)


if __name__ == "__main__":
    unittest.main()
