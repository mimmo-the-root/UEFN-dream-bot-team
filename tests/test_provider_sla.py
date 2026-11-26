#!/usr/bin/env python3
"""T-199: provider SLA table and automatic benching. Fake data and temp dirs only."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import provider_sla as sla

USAGE = {"models": {
    "good/a": {"provider": "good", "model": "a", "input": 900, "output": 100, "requests": 100, "errors": 10, "latency_ms_total": 100 * 800},
    "bad/x": {"provider": "bad", "model": "x", "input": 5, "output": 5, "requests": 40, "errors": 39},
    "bad/y": {"provider": "bad", "model": "y", "input": 5, "output": 5, "requests": 10, "errors": 5},
    "tiny/z": {"provider": "tiny", "model": "z", "requests": 3, "errors": 3},
    "claude-plan/opus": {"provider": "claude-plan", "model": "opus", "requests": 50, "errors": 40}}}


class T(unittest.TestCase):
    def test_table_lists_both_with_rate(self):
        rows = {r["provider"]: r for r in sla.table(USAGE)}
        self.assertAlmostEqual(rows["good"]["error_rate"], 0.10)
        self.assertEqual(rows["good"]["mean_latency_ms"], 800.0)
        self.assertEqual(rows["good"]["tokens"], 1000)
        self.assertAlmostEqual(rows["bad"]["error_rate"], 44 / 50)
        self.assertIsNone(rows["bad"]["mean_latency_ms"])
        self.assertEqual({m["model"] for m in rows["bad"]["models"]}, {"x", "y"})
        self.assertAlmostEqual(rows["bad"]["models"][0]["error_rate"], 39 / 40)

    def test_perf_fallback_latency(self):
        rows = {r["provider"]: r for r in sla.table(USAGE, perf={"bad/x": {"ms": 1500}})}
        self.assertEqual(rows["bad"]["mean_latency_ms"], 1500)

    def test_bench_above_threshold_only(self):
        bench = sla.evaluate(USAGE, {}, now=1000.0)
        self.assertIn("bad", bench)
        self.assertNotIn("good", bench)
        self.assertEqual(bench["bad"]["until"], 1000.0 + 6 * 3600)
        self.assertTrue(sla.is_benched(bench, "bad", now=1001.0))
        self.assertFalse(sla.is_benched(bench, "good", now=1001.0))

    def test_exactly_threshold_not_benched(self):
        u = {"models": {"p/m": {"provider": "p", "model": "m", "requests": 20, "errors": 10}}}
        self.assertEqual(sla.evaluate(u, {}, now=1.0), {})

    def test_low_sample_and_paid_never_benched(self):
        bench = sla.evaluate(USAGE, {}, now=1.0)
        self.assertNotIn("tiny", bench)
        self.assertNotIn("claude-plan", bench)

    def test_expiry_and_keep_running_bench(self):
        bench = sla.evaluate(USAGE, {}, now=1000.0)
        later = sla.evaluate({"models": {}}, bench, now=1000.0 + 3600)
        self.assertIn("bad", later)  # still serving its time
        gone = sla.evaluate({"models": {}}, bench, now=1000.0 + 7 * 3600)
        self.assertEqual(gone, {})
        self.assertFalse(sla.is_benched(bench, "bad", now=1000.0 + 7 * 3600))

    def test_rebench_does_not_extend_running_bench(self):
        bench = sla.evaluate(USAGE, {}, now=1000.0)
        again = sla.evaluate(USAGE, bench, now=2000.0)
        self.assertEqual(again["bad"]["until"], bench["bad"]["until"])

    def test_view_marks_benched(self):
        bench = sla.evaluate(USAGE, {}, now=1000.0)
        view = {r["provider"]: r for r in sla.view(USAGE, bench, now=1001.0)}
        self.assertTrue(view["bad"]["benched"])
        self.assertGreater(view["bad"]["benched_for_s"], 0)
        self.assertFalse(view["good"]["benched"])

    def test_garbage_and_file_roundtrip(self):
        self.assertEqual(sla.table({}), [])
        self.assertEqual(sla.table({"models": {"x": "junk"}}), [])
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sla-bench.json")
            self.assertEqual(sla.load_bench(path), {})
            open(path, "w").write("{broken")
            self.assertEqual(sla.load_bench(path), {})
            sla.save_bench(path, {"bad": {"until": 5.0}})
            self.assertEqual(sla.load_bench(path), {"bad": {"until": 5.0}})


if __name__ == "__main__":
    unittest.main()
