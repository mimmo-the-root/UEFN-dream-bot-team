#!/usr/bin/env python3
"""Tests for tools/check_safety_samples.py: safety-samples.jsonl structure validation."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(ROOT, "tools", "check_safety_samples.py")

SAMPLE_GOOD = [
    {"at": "2026-11-17T12:00:00", "chars": 42, "mode": "normal",
     "tail": "some tool command", "manual": True, "preview": "hello"},
    {"at": "2026-11-17T13:00:00", "chars": 1024, "mode": "safe",
     "tail": "longer tool text", "manual": False, "preview": "world"},
]


def run_tool(path):
    return subprocess.run(
        [sys.executable, TOOL, path],
        capture_output=True, text=True, timeout=30,
    )


def write_jsonl(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        for ln in lines:
            f.write(ln + "\n")


def main():
    # 1. missing file -> exit 1
    r = run_tool("/no/such/path/safety-samples.jsonl")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "missing file" in r.stdout

    # 2. valid file -> PASS, exit 0
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        write_jsonl(path, [json.dumps(s) for s in SAMPLE_GOOD])
        r = run_tool(path)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "PASS" in r.stdout

    # 3. file with invalid JSON -> FAIL
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        write_jsonl(path, [json.dumps(SAMPLE_GOOD[0]), "{not valid json", ""])
        r = run_tool(path)
        assert r.returncode == 1, r.stdout + r.stderr
        assert "invalid JSON" in r.stdout

    # 4. missing required field -> FAIL
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        bad = {"at": "2026-11-17T12:00:00", "mode": "normal", "tail": "x"}  # no chars
        write_jsonl(path, [json.dumps(bad)])
        r = run_tool(path)
        assert r.returncode == 1, r.stdout + r.stderr
        assert "missing field 'chars'" in r.stdout

    # 5. wrong type for 'chars' -> FAIL
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        bad = dict(SAMPLE_GOOD[0])
        bad["chars"] = "not-int"
        write_jsonl(path, [json.dumps(bad)])
        r = run_tool(path)
        assert r.returncode == 1, r.stdout + r.stderr
        assert "'chars' must be int" in r.stdout

    # 6. empty file -> PASS (no entries, no errors)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        open(path, "w").close()
        r = run_tool(path)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "PASS" in r.stdout

    # 7. no-arg invocation respects DREAM_ROUTER_HOME
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "safety-samples.jsonl")
        write_jsonl(path, [json.dumps(SAMPLE_GOOD[0])])
        r = subprocess.run(
            [sys.executable, TOOL],
            capture_output=True, text=True, timeout=30,
            env=dict(os.environ, DREAM_ROUTER_HOME=d),
        )
        assert r.returncode == 0, r.stdout + r.stderr
        assert "PASS" in r.stdout

    print("test_safety_samples ok")


if __name__ == "__main__":
    main()
