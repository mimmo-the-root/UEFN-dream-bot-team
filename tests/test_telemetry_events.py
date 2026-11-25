#!/usr/bin/env python3
"""Tests for the T-149 event schema, append-only log and robustness_report counts."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "project-template" / "Claude" / "hooks"))
import robustness_report as R
import telemetry_run as T

TS = "2026-11-25T02:30:00Z"
COUNTS = {"owner_intervention": 1, "blocked_window": 1, "context_loss": 1}


class Tests(unittest.TestCase):
    def test_schema_is_pinned(self):
        self.assertEqual(T.EVENT_TYPES, ("owner_intervention", "blocked_window", "context_loss"))
        row = T.event_row("owner_intervention", "owner answered in ANSWERS.md", "owner", TS)
        self.assertEqual(list(row), ["ts", "event", "detail", "who"])
        self.assertEqual(row, {"ts": TS, "event": "owner_intervention",
                               "detail": "owner answered in ANSWERS.md", "who": "owner"})
        self.assertLessEqual(len(row["detail"]), 120)

    def test_unknown_event_is_rejected(self):
        with self.assertRaises(ValueError):
            T.event_row("owner_answer", "wrong name", "cod", TS)
        self.assertEqual(T.main(["event", "--kind", "owner_answer", "--out", os.devnull]), 2)

    def test_append_only_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "events.jsonl")
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write('{"event":"queue_empty","old":1}\n')
            for kind in T.EVENT_TYPES:
                T.append_event(T.event_row(kind, "simulated", "cod", TS), path)
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
            self.assertEqual(len(lines), 4)
            self.assertEqual(json.loads(lines[0])["old"], 1)
            self.assertEqual(T.event_counts(path), COUNTS)

    def test_simulated_run_writes_three_events_and_report_counts_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            events = os.path.join(tmp, "events.jsonl")
            details = {"owner_intervention": "owner answer in ANSWERS.md",
                       "blocked_window": "manual console restart",
                       "context_loss": "session compacted"}
            for kind, detail in details.items():
                rc = T.main(["event", "--kind", kind, "--detail", detail, "--who", "cod",
                             "--at", TS, "--out", events])
                self.assertEqual(rc, 0)
            out = os.path.join(tmp, "robustness-events.json")
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                rc = R.main(["--events", events, "--out", out])
            self.assertEqual(rc, 0)
            with open(out, encoding="utf-8") as handle:
                saved = json.load(handle)
            self.assertEqual(saved["events"], COUNTS)
            self.assertEqual(saved["total"], 3)
            self.assertIn("owner_intervention", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
