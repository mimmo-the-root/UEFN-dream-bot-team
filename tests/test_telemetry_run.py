#!/usr/bin/env python3
"""Tests for the kit copy of telemetry_run.py (T-022/T-130), run from the kit root."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "project-template" / "Claude" / "hooks"))
import telemetry_run as T

T0 = 1795000000.0
LEDGER = {"nvidia/x": {"provider": "nvidia", "model": "x", "hours": {str(int(T0 // 3600)): [10, 5, 7, 0]}},
          "gemini/y": {"provider": "gemini", "model": "y", "hours": {str(int(T0 // 3600)): [1, 1, 2, 0]}}}


class Tests(unittest.TestCase):
    def test_resolve_from_ledger(self):
        model, models, source = T.resolve(T0, T0 + 60, LEDGER, {})
        self.assertEqual((model, source), ("nvidia/x", "router-log"))
        self.assertEqual(models, ["nvidia/x", "gemini/y"])

    def test_unknown_when_nothing(self):
        self.assertEqual(T.resolve(T0, T0 + 60, {}, {}), ("unknown", [], "none"))

    def test_append_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "runs.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"model":"unknown","old":1}\n')
            T.append_row(T.build_row("coder", "sonnet", T0, T0 + 60, "done", ledger=LEDGER, state={}), path)
            T.append_row(T.build_row("coder", "haiku", T0, T0 + 60, "done", ledger=LEDGER, state={}), path)
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
            self.assertEqual(len(lines), 3)
            self.assertEqual(json.loads(lines[0])["old"], 1)

    def test_row_never_alias_or_agent_as_model(self):
        row = T.build_row("coder", "sonnet", T0, T0 + 60, "done", ledger=LEDGER, state={})
        self.assertNotIn(row["model"], ("coder", "sonnet", "haiku", "opus", "general-purpose"))

    def test_new_rows_in_runs_jsonl_have_real_model(self):
        bad = []
        if os.path.exists(T.RUNS):
            with open(T.RUNS, encoding="utf-8") as handle:
                rows = handle.read().splitlines()
            for number, line in enumerate(rows, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if row.get("src") == T.SRC and row.get("model") in ("unknown", "", None):
                    bad.append(number)
        self.assertEqual(bad, [], "new rows with model unknown at lines %s" % bad)


if __name__ == "__main__":
    unittest.main()
