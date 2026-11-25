#!/usr/bin/env python3
"""Tests for data/robustness-targets.json (T-150)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ROOT / "data" / "robustness-targets.json"
TOOL = ROOT / "tools" / "robustness_report.py"
EXPECTED = {
    "blocked_windows_per_day": ("max", 1),
    "context_losses_per_package": ("max", 0),
    "paid_token_share": ("max", 0.2),
    "first_pass_acceptance_free": ("min", 0.8),
    "weekly_pro_use": ("max", 0.5),
    "owner_interventions_per_day": ("max", 2),
}


def validate(data):
    """Small schema: schema==1, date string, exactly six targets with op and numeric value."""
    assert data.get("schema") == 1
    assert len(str(data.get("set", ""))) == 10
    targets = data.get("targets")
    assert isinstance(targets, dict) and set(targets) == set(EXPECTED)
    for key, item in targets.items():
        assert item.get("op") in ("max", "min"), key
        value = item.get("value")
        assert isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0, key


class TargetsTest(unittest.TestCase):
    def test_file_validates_and_has_six_numbers(self):
        data = json.loads(TARGETS.read_text(encoding="utf-8"))
        validate(data)
        for key, (op, value) in EXPECTED.items():
            self.assertEqual((data["targets"][key]["op"], data["targets"][key]["value"]), (op, value))

    def test_schema_rejects_bad_file(self):
        with self.assertRaises(AssertionError):
            validate({"schema": 1, "set": "2026-11-25", "targets": {"x": {"op": "max", "value": 1}}})

    def test_decisions_has_dated_line(self):
        text = (ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertTrue(any(l.startswith("- 20") and "robustness-targets.json" in l for l in text.splitlines()))

    def test_report_reads_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "r.json")
            proc = subprocess.run([sys.executable, str(TOOL), "--lab", tmp, "--usage", os.path.join(tmp, "u.json"),
                                   "--targets", str(TARGETS), "--out", out],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.load(open(out, encoding="utf-8"))
            self.assertEqual(set(payload["targets"]), set(EXPECTED))
            self.assertEqual(payload["targets"]["paid_token_share"]["value"], 0.2)


if __name__ == "__main__":
    unittest.main()
