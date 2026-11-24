"""check_runs.py port test (T-075/T-130): old unknown rows stay, new unknown rows fail, damaged lines are counted only."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "project-template" / "Claude" / "hooks" / "check_runs.py"
DIR = tempfile.mkdtemp()
PATH = os.path.join(DIR, "runs.jsonl")


def run(rows, extra=""):
    with open(PATH, "w", encoding="utf-8") as f:
        for row in rows:
            f.write((json.dumps(row) if isinstance(row, dict) else row) + "\n")
        f.write(extra)
    return subprocess.run([sys.executable, str(TOOL), PATH], capture_output=True, text=True).returncode


def test_good_and_history_pass():
    good = [{"ts_start": "2026-11-19T0%d:00:00Z" % (4 + i % 5), "model": "nvidia/m%d" % i} for i in range(20)]
    assert run(good) == 0
    assert run([{"ts_start": "2026-11-18T10:00:00Z", "model": "unknown"}] + good) == 0


def test_new_unknown_fails():
    good = [{"ts_start": "2026-11-19T0%d:00:00Z" % (4 + i % 5), "model": "nvidia/m%d" % i} for i in range(20)]
    assert run(good + [{"ts_start": "2026-11-19T09:00:00Z", "model": "unknown"}]) == 1


def test_damaged_line_and_missing_file():
    good = [{"ts_start": "2026-11-19T04:00:00Z", "model": "nvidia/m0"}]
    assert run(good, extra='{"model":"x","http_code":000,"broken\n') == 0
    assert subprocess.run([sys.executable, str(TOOL), os.path.join(DIR, "missing.jsonl")],
                          capture_output=True).returncode == 2


if __name__ == "__main__":
    tests = [test_good_and_history_pass, test_new_unknown_fails, test_damaged_line_and_missing_file]
    bad = 0
    for test in tests:
        try:
            test()
            print("  PASS %s" % test.__name__)
        except AssertionError as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
