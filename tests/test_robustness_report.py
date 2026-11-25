#!/usr/bin/env python3
"""Tests for the six-number robustness report (T-148)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "robustness_report.py"
NOW = 1795000000.0
EXPECTED = {
    "blocked_windows_per_day": 1.5,
    "context_losses_per_package": 0.5,
    "paid_token_share": 0.3,
    "first_pass_acceptance_free": 0.5,
    "weekly_pro_use": 0.25,
    "owner_interventions_per_day": 0.5,
}


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False)
        handle.write("\n")


def fixture(directory, with_gate=True):
    events = os.path.join(directory, "events.jsonl")
    write_rows(events, [
        {"ts": "2026-11-24T10:00:00Z", "event": "blocked_window", "cmd": "pkg-A"},
        {"ts": "2026-11-24T11:00:00Z", "event": "limit_busy", "cmd": "pkg-B"},
        {"ts": "2026-11-24T12:00:00Z", "event": "context_loss", "cmd": "pkg-A"},
        {"ts": "2026-11-24T13:00:00Z", "event": "owner_intervention", "cmd": "pkg-A"},
        {"ts": "2026-11-25T10:00:00Z", "event": "blocked_window", "cmd": "pkg-B"},
        {"ts": "2026-11-25T11:00:00Z", "event": "subagent_complete", "cmd": "pkg-A"},
        "not json",
    ])
    runs = os.path.join(directory, "runs.jsonl")
    write_rows(runs, [{"cmd": "pkg-A"}, {"cmd": "pkg-B"}])
    ledger = os.path.join(directory, "token-ledger.json")
    write_json(ledger, {"total": {"paid": 300, "free": 700}})
    hour = str(int(NOW) // 3600)
    usage = os.path.join(directory, "usage-72h.json")
    write_json(usage, {
        "claude-plan/model": {"provider": "claude-plan", "hours": {hour: [1, 1, 25, 0]}},
        "kilo/model": {"provider": "kilo", "hours": {hour: [1, 1, 75, 0]}},
        "claude-plan/old": {"provider": "claude-plan", "hours": {"1": [0, 0, 1000, 0]}},
    })
    gate = os.path.join(directory, "gate-results.json")
    if with_gate:
        write_json(gate, {"results": [
            {"task": "pkg-A", "verdict": "PASS", "tier": "free"},
            {"task": "pkg-B", "attempts": [{"verdict": "FAIL"}, {"verdict": "PASS"}], "tier": "free"},
            {"task": "pkg-C", "verdict": "FAIL", "tier": "free"},
            {"task": "pkg-D", "verdict": "PASS", "tier": "free"},
            {"task": "pkg-P", "verdict": "PASS", "tier": "paid"},
        ]})
    else:
        gate = os.path.join(directory, "missing-gate.json")
    return {"events": events, "runs": runs, "ledger": ledger, "usage": usage, "gate": gate}


def run_report(paths, out):
    args = [sys.executable, str(TOOL), "--out", out, "--now", str(NOW)]
    for key, value in paths.items():
        args += ["--" + key, value]
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result, json.loads(Path(out).read_text(encoding="utf-8"))


class Tests(unittest.TestCase):
    def test_empty_fixture_writes_unknown_for_every_number(self):
        with tempfile.TemporaryDirectory() as directory:
            out = os.path.join(directory, "robustness.json")
            paths = {key: os.path.join(directory, key + ".jsonl")
                     for key in ("events", "runs", "ledger", "usage", "gate")}
            paths["ledger"] = os.path.join(directory, "missing-ledger.json")
            paths["usage"] = os.path.join(directory, "missing-usage.json")
            paths["gate"] = os.path.join(directory, "missing-gate.json")
            result, payload = run_report(paths, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["numbers"], dict.fromkeys(EXPECTED, "unknown"))
            self.assertEqual(set(payload["numbers"].values()), {"unknown"})

    def test_known_rows_give_five_numbers_and_unknown_without_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = fixture(directory, with_gate=False)
            result, payload = run_report(paths, os.path.join(directory, "robustness.json"))
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = dict(EXPECTED, first_pass_acceptance_free="unknown")
            self.assertEqual(payload["numbers"], expected)

    def test_all_six_numbers_are_right_on_known_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = fixture(directory)
            result, payload = run_report(paths, os.path.join(directory, "robustness.json"))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["numbers"], EXPECTED)
            self.assertEqual(payload["events"], {"owner_intervention": 1, "blocked_window": 2, "context_loss": 1})
            self.assertEqual(payload["total"], 4)


if __name__ == "__main__":
    unittest.main()
