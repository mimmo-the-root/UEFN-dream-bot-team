#!/usr/bin/env python3
"""Tests for console_token_check.py"""
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import console_token_check


class TestConsoleTokenCheck(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.logs_dir = os.path.join(self.tmpdir, "Claude", "logs")
        os.makedirs(self.logs_dir)
        self.project_dir = self.tmpdir

    def write_console_tokens(self, data):
        path = os.path.join(self.logs_dir, "agent-console-tokens.json")
        with open(path, "w") as f:
            json.dump(data, f)

    def test_console_file_not_found(self):
        result = console_token_check.check(self.project_dir)
        self.assertFalse(result["ok"])
        self.assertIn("not found", result["reason"])

    def test_router_unreachable(self):
        self.write_console_tokens({
            "input": 1000, "output": 500, "cache_read": 100, "cache_creation": 50,
            "total": 1650
        })
        with patch("console_token_check.read_router_state", return_value=None):
            result = console_token_check.check(self.project_dir)
            self.assertFalse(result["ok"])
            self.assertIn("fetch router", result["reason"])

    def test_match_within_tolerance(self):
        self.write_console_tokens({
            "input": 1000, "output": 500, "cache_read": 100, "cache_creation": 50,
            "total": 1650
        })
        # Router combines cache_read+cache_creation into input
        router_state = {
            "models": [
                {"input": 1150, "output": 500},  # 1000 + 100 + 50 = 1150
            ]
        }
        with patch("console_token_check.read_router_state", return_value=router_state):
            result = console_token_check.check(self.project_dir)
            self.assertTrue(result["ok"])
            self.assertEqual(result["diff"]["input"], 0)
            self.assertEqual(result["diff"]["output"], 0)

    def test_mismatch_over_tolerance(self):
        self.write_console_tokens({
            "input": 1000, "output": 500, "cache_read": 100, "cache_creation": 50,
            "total": 1650
        })
        router_state = {
            "models": [
                {"input": 1000, "output": 500},  # Missing cache_read+cache_creation
            ]
        }
        with patch("console_token_check.read_router_state", return_value=router_state):
            result = console_token_check.check(self.project_dir)
            self.assertFalse(result["ok"])
            self.assertEqual(result["diff"]["input"], 150)

    def test_multiple_models_summed(self):
        self.write_console_tokens({
            "input": 2000, "output": 1000, "cache_read": 200, "cache_creation": 100,
            "total": 3300
        })
        router_state = {
            "models": [
                {"input": 1200, "output": 600},
                {"input": 1100, "output": 400},  # 2000+200+100 = 2300 total input
            ]
        }
        with patch("console_token_check.read_router_state", return_value=router_state):
            result = console_token_check.check(self.project_dir)
            # 1200+1100 = 2300, expected = 2000+200+100 = 2300
            self.assertTrue(result["ok"])
            self.assertEqual(result["router"]["total_input"], 2300)
            self.assertEqual(result["expected_router"]["input"], 2300)


if __name__ == "__main__":
    unittest.main()
