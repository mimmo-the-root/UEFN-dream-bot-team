#!/usr/bin/env python3
"""consumption_snapshot reads the console/ledger files and appends one JSON row."""
import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(ROOT, "tools", "consumption_snapshot.py")


class T(unittest.TestCase):
    def test_row(self):
        lab = tempfile.mkdtemp()
        os.makedirs(os.path.join(lab, "logs"))
        with open(os.path.join(lab, "logs", "agent-console-tokens.json"), "w", encoding="utf-8-sig") as f:
            json.dump({"input": 1000, "output": 10, "cache_read": 0, "cache_creation": 0}, f)
        with open(os.path.join(lab, "logs", "token-ledger.json"), "w") as f:
            json.dump({"total": {"paid": 0, "free": 500}, "last": {"m1": 400, "m2": 100}}, f)
        with open(os.path.join(lab, "logs", "explore-ledger.jsonl"), "w") as f:
            f.write(json.dumps({"d": "2026-11-25", "tool": "a", "chars": 7}) + "\nnot json\n")
        for _ in range(2):
            r = subprocess.run([sys.executable, SCRIPT, "--lab", lab, "--label", "t"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        rows = [json.loads(l) for l in open(os.path.join(lab, "plan", "telemetry", "consumption.jsonl"))]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["session"]["in_out_ratio"], 100.0)
        self.assertEqual(rows[0]["ledger"]["free_top_models"][0], ["m1", 400])
        self.assertEqual(rows[0]["mcp"]["calls"], 1)
        self.assertEqual(rows[0]["mcp"]["answer_chars"], 7)

    def test_missing_files(self):
        lab = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, SCRIPT, "--lab", lab], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
