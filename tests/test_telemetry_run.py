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

    def test_worker_rows_for_cod_opencode_and_background_agent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "runs.jsonl")
            first = T.record_worker_run("cod", "341-t-204-cod", T0, T0 + 60, agent="coder",
                                        ledger=LEDGER, state={}, path=path)
            second = T.record_worker_run("opencode", "341-t-204-opencode", T0, T0 + 60, agent="coder",
                                         ledger=LEDGER, state={}, path=path)
            again = T.record_worker_run("opencode", "341-t-204-opencode", T0, T0 + 60, agent="coder",
                                        ledger=LEDGER, state={}, path=path)
            rows, bad = T.read_rows(path)
            self.assertIsNone(again)
            self.assertEqual(bad, 0)
            self.assertEqual([r["worker"] for r in rows], ["cod", "opencode"])
            self.assertEqual([r["agent"] for r in rows], ["coder", "coder"])
            self.assertTrue(all(r["cmd"] and r["model"] == "nvidia/x" for r in rows))
            self.assertIsNotNone(first)
            self.assertIsNotNone(second)

    def test_corrupt_runs_lines_are_ignored_and_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "runs.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"src":"telemetry_run","old":1}\nnot json\n[]\n{"src":"telemetry_run","old":2}\n')
            rows, bad = T.read_rows(path)
            self.assertEqual(len(rows), 2)
            self.assertEqual(bad, 2)
            self.assertEqual(T.repair_runs(path), 2)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(len(f.read().splitlines()), 2)
            with open(path + ".corrupt", encoding="utf-8") as f:
                self.assertEqual(len(f.read().splitlines()), 2)
            T.append_row(T.build_row("coder", "sonnet", T0, T0 + 60, "done", ledger=LEDGER, state={}), path)
            self.assertEqual(len(T.read_rows(path)[0]), 3)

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


class AddPlaceholderTests(unittest.TestCase):
    """T-835: the old SubagentStop hook passes {{start_time}} / {{end_time}} that Claude Code never replaces."""

    def _add(self, *args):
        import contextlib, io
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "runs.jsonl")
            old = T.RUNS
            T.RUNS = path
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = T.main(["add", "--agent", "coder", "--alias", "sonnet"] + list(args))
            finally:
                T.RUNS = old
            rows = [json.loads(l) for l in open(path, encoding="utf-8").read().splitlines()] if os.path.exists(path) else []
        return rc, rows

    def test_placeholders_use_the_current_time(self):
        rc, rows = self._add("--start", "{{start_time}}", "--end", "{{end_time}}")
        self.assertEqual(rc, 0)
        self.assertEqual(len(rows), 1)

    def test_garbage_dates_use_the_current_time(self):
        rc, rows = self._add("--start", "not a date", "--end", "")
        self.assertEqual(rc, 0)
        self.assertEqual(len(rows), 1)

    def test_valid_iso_dates_are_kept(self):
        rc, rows = self._add("--start", "2026-12-20T10:00:00Z", "--end", "2026-12-20T10:05:00Z")
        self.assertEqual(rc, 0)
        self.assertEqual(rows[0]["ts_start"], "2026-12-20T10:00:00Z")


if __name__ == "__main__":
    unittest.main()
