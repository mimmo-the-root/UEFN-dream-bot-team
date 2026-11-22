#!/usr/bin/env python3
"""Tests for tools/bench_2x2.py (T-042 / P0-R4). Simulated data only."""

import copy
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.bench_2x2 import (
    KEEP_KILL_RULE,
    LOSS_THRESHOLD_PCT,
    METRICS,
    PHASES,
    REPO_ROOT,
    TIERS,
    TASKS,
    RunRejected,
    append_history,
    assert_pure,
    build_report,
    classify_run,
    ensure_outside_repo,
    format_table,
    read_history,
    simulated_runs,
)

DOCS = Path(__file__).resolve().parent.parent / "docs" / "BENCH-2X2.md"


def test_fixed_package_and_design():
    assert TASKS == ("task_1", "task_2", "task_3", "task_4")
    assert TIERS == ("free", "paid")
    assert PHASES == ("before_r1", "after_r1")
    assert METRICS == ("pass", "score")


def test_rule_is_fixed_in_writing_before_data():
    assert KEEP_KILL_RULE
    assert LOSS_THRESHOLD_PCT == 5.0
    assert "5.0" in KEEP_KILL_RULE
    text = DOCS.read_text(encoding="utf-8")
    assert KEEP_KILL_RULE in text
    assert "before any data" in text
    report = build_report(simulated_runs())
    assert report["rule"] == KEEP_KILL_RULE
    assert report["threshold_pct"] == LOSS_THRESHOLD_PCT


def test_all_simulated_runs_are_pure():
    runs = simulated_runs()
    assert len(runs) == 16
    assert all(classify_run(r) == "pure" for r in runs)
    for run in runs:
        assert_pure(run)


def test_mixed_rows_rejected_and_excluded():
    runs = simulated_runs()
    mixed = copy.deepcopy(runs[0])
    mixed["model_end"] = "another-model"
    runs.append(mixed)
    report = build_report(runs)
    assert classify_run(mixed) == "mixed"
    assert report["counts"]["rejected"]["mixed"] == 1
    assert report["counts"]["pure_rows"] == 16
    assert report["cells"]["before_r1/free"]["runs"] == 4
    assert "mixed=1" in format_table(report)


def test_unpinned_rows_rejected_and_excluded():
    runs = simulated_runs()
    unpinned = copy.deepcopy(runs[1])
    unpinned["pinned"] = False
    runs.append(unpinned)
    report = build_report(runs)
    assert classify_run(unpinned) == "unpinned"
    assert report["counts"]["rejected"]["unpinned"] == 1
    assert report["counts"]["pure_rows"] == 16
    assert "unpinned=1" in format_table(report)


def test_invalid_rows_rejected():
    runs = simulated_runs()
    broken = copy.deepcopy(runs[0])
    broken["task"] = "not_in_package"
    runs.append(broken)
    report = build_report(runs)
    assert classify_run(broken) == "invalid"
    assert report["counts"]["rejected"]["invalid"] == 1
    assert report["counts"]["pure_rows"] == 16


def test_loss_pct_formula_per_metric():
    report = build_report(simulated_runs())
    by_metric = {entry["metric"]: entry for entry in report["metrics"]}
    assert by_metric["pass"]["phases"]["before_r1"]["loss_pct"] == 25.0
    assert by_metric["pass"]["phases"]["after_r1"]["loss_pct"] == 0.0
    assert by_metric["score"]["phases"]["before_r1"]["loss_pct"] == 38.8889
    assert by_metric["score"]["phases"]["after_r1"]["loss_pct"] == 15.7895


def test_table_has_raw_counts():
    table = format_table(build_report(simulated_runs()))
    assert "loss%" in table
    assert "free raw" in table and "paid raw" in table
    assert "3/4" in table and "4/4" in table
    assert "Rejected rows: mixed=0 unpinned=0 invalid=0 (total rows=16, pure=16)" in table
    assert KEEP_KILL_RULE in table


def test_history_is_append_only_in_temp_file():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "bench_history.jsonl"
        assert append_history(path, simulated_runs()) == 16
        first = read_history(path)
        assert len(first) == 16
        assert append_history(path, simulated_runs()[:2]) == 2
        second = read_history(path)
        assert len(second) == 18
        assert second[:16] == first
        assert second[16:] == first[:2]
        assert path.read_text(encoding="utf-8").count("\n") == 18


def test_history_rejects_mixed_and_unpinned_without_writing():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "bench_history.jsonl"
        runs = simulated_runs()
        mixed = copy.deepcopy(runs[0])
        mixed["model_end"] = "another-model"
        try:
            append_history(path, runs[:2] + [mixed])
            raise AssertionError("mixed run should have been rejected")
        except RunRejected:
            pass
        assert not path.exists()
        unpinned = copy.deepcopy(runs[0])
        unpinned["pinned"] = False
        try:
            append_history(path, [unpinned])
            raise AssertionError("unpinned run should have been rejected")
        except RunRejected:
            pass
        assert not path.exists()


def test_history_path_outside_repo_is_enforced():
    with tempfile.TemporaryDirectory() as tmp:
        assert ensure_outside_repo(Path(tmp) / "ok.jsonl").is_absolute()
    inside = REPO_ROOT / "tools" / "must_not_be_created.jsonl"
    try:
        append_history(inside, simulated_runs()[:1])
        raise AssertionError("in-repo history path should have been rejected")
    except RunRejected:
        pass
    assert not inside.exists()


def test_tool_is_offline_and_simulated_only():
    source = (REPO_ROOT / "tools" / "bench_2x2.py").read_text(encoding="utf-8")
    for forbidden in ("import requests", "import socket", "import subprocess", "urllib", "httpx", "openai"):
        assert forbidden not in source
    assert "simulated" in source.lower()
    text = DOCS.read_text(encoding="utf-8")
    assert "no real paid runs" in text
    assert "no keys" in text
    assert "owner" in text


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as exc:  # noqa: BLE001
            failed.append(name)
            print("FAIL %s: %s" % (name, exc))
    if failed:
        print("\nFAILED: %s" % ", ".join(failed))
        return 1
    print("\nPASS test_bench_2x2: %d/%d cases" % (len(tests), len(tests)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
