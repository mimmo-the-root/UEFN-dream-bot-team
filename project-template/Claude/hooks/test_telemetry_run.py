#!/usr/bin/env python3
"""Tests for telemetry_run.py (T-022). Run: python Claude/hooks/test_telemetry_run.py"""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telemetry_run as T

T0 = 1795000000.0
LEDGER = {"nvidia/x": {"provider": "nvidia", "model": "x", "hours": {str(int(T0 // 3600)): [10, 5, 7, 0]}},
          "gemini/y": {"provider": "gemini", "model": "y", "hours": {str(int(T0 // 3600)): [1, 1, 2, 0]}}}


class Tests(unittest.TestCase):
    def test_resolve_from_ledger(self):
        m, ms, src = T.resolve(T0, T0 + 60, LEDGER, {})
        self.assertEqual((m, src), ("nvidia/x", "router-log"))
        self.assertEqual(ms, ["nvidia/x", "gemini/y"])

    def test_unknown_when_nothing(self):
        m, ms, src = T.resolve(T0, T0 + 60, {}, {})
        self.assertEqual((m, ms, src), ("unknown", [], "none"))

    def test_append_only(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "runs.jsonl")
            with open(p, "w") as f:
                f.write('{"model":"unknown","old":1}\n')
            T.append_row(T.build_row("coder", "sonnet", T0, T0 + 60, "done", ledger=LEDGER, state={}), p)
            T.append_row(T.build_row("coder", "haiku", T0, T0 + 60, "done", ledger=LEDGER, state={}), p)
            lines = open(p).read().splitlines()
            self.assertEqual(len(lines), 3)
            self.assertEqual(json.loads(lines[0])["old"], 1)

    def test_row_never_alias_or_agent_as_model(self):
        r = T.build_row("coder", "sonnet", T0, T0 + 60, "done", ledger=LEDGER, state={})
        self.assertNotIn(r["model"], ("coder", "sonnet", "haiku", "opus", "general-purpose"))

    def test_new_rows_in_runs_jsonl_have_real_model(self):
        """Only rows written by the hook (src=telemetry_run); old rows are left as they are."""
        bad = []
        if os.path.exists(T.RUNS):
            for i, l in enumerate(open(T.RUNS, encoding="utf-8").read().splitlines(), 1):
                if not l.strip():
                    continue
                try:
                    r = json.loads(l)
                except ValueError:
                    continue   # old malformed row: left as it is
                if r.get("src") == T.SRC and r.get("model") in ("unknown", "", None):
                    bad.append(i)
        self.assertEqual(bad, [], "new rows with model unknown at lines %s" % bad)


if __name__ == "__main__":
    unittest.main()
