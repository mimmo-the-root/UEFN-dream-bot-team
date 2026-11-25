#!/usr/bin/env python3
"""consumption_snapshot reads the console/ledger files and appends one JSON row."""
import json, os, subprocess, sys, tempfile, time, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(ROOT, "tools", "consumption_snapshot.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import consumption_snapshot as C


class T(unittest.TestCase):
    def test_row(self):
        lab = tempfile.mkdtemp()
        os.makedirs(os.path.join(lab, "logs"))
        with open(os.path.join(lab, "logs", "agent-console-tokens.json"), "w", encoding="utf-8-sig") as f:
            json.dump({"input": 1000, "output": 10, "cache_read": 0, "cache_creation": 0}, f)
        with open(os.path.join(lab, "logs", "token-ledger.json"), "w") as f:
            json.dump({"total": {"paid": 12, "free": 500}, "active_task": "T-204", "active_release": "P0-R13",
                       "releases": {"P0-R13": {"paid": 12, "free": 500, "cache_read": 9, "cache_creation": 3}},
                       "cache_total": {"paid": 4, "free": 8, "cache_read": 9, "cache_creation": 3},
                       "last": {"m1": 400, "m2": 100}}, f)
        with open(os.path.join(lab, "logs", "explore-ledger.jsonl"), "w") as f:
            f.write(json.dumps({"d": "2026-11-25", "tool": "a", "chars": 7}) + "\nnot json\n")
        for _ in range(2):
            r = subprocess.run([sys.executable, SCRIPT, "--lab", lab, "--label", "t"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(lab, "plan", "telemetry", "consumption.jsonl"), encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["session"]["in_out_ratio"], 100.0)
        self.assertEqual(rows[0]["ledger"]["free_top_models"][0], ["m1", 400])
        self.assertEqual(rows[0]["mcp"]["calls"], 1)
        self.assertEqual(rows[0]["mcp"]["answer_chars"], 7)
        self.assertEqual(rows[0]["ledger"]["active_release"], "P0-R13")
        self.assertEqual(rows[0]["ledger"]["releases"]["P0-R13"]["paid"], 12)
        self.assertEqual((rows[0]["ledger"]["cache_read"], rows[0]["ledger"]["cache_creation"]), (9, 3))

    def test_hourly_limit_ignores_corrupt_lines(self):
        with tempfile.TemporaryDirectory() as lab:
            dest = os.path.join(lab, "consumption.jsonl")
            now = time.time()
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
            with open(dest, "w", encoding="utf-8") as f:
                f.write("not json\n" + json.dumps({"ts": stamp, "label": "P0-R13"}) + "\n")
            self.assertEqual(C.last_ts(dest), int(now))
            self.assertFalse(C.due(dest, now=now + 60))
            self.assertTrue(C.due(dest, now=now + 3600))
            self.assertTrue(C.due(os.path.join(lab, "missing.jsonl"), now=now))

    def test_missing_files(self):
        lab = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, SCRIPT, "--lab", lab], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
