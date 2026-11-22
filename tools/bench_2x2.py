#!/usr/bin/env python3
"""Local, offline 2x2 benchmark for the fixed 4-task package (T-042, P0-R4).

Simulated data only: no keys, no paid calls, no network, no editor/MCP.
The keep/kill rule is pre-registered below and in docs/BENCH-2X2.md BEFORE
any data is collected; the tool reports numbers but never makes the decision.
"""

import argparse
import json
from pathlib import Path

TASKS = ("task_1", "task_2", "task_3", "task_4")
TIERS = ("free", "paid")
PHASES = ("before_r1", "after_r1")
METRICS = ("pass", "score")

LOSS_THRESHOLD_PCT = 5.0
KEEP_KILL_RULE = (
    "KEEP only if loss% <= 5.0 on every metric in both phases; otherwise KILL. "
    "Mixed or unpinned rows are dropped before scoring. "
    "The owner records the decision after the table is produced."
)

REPO_ROOT = Path(__file__).resolve().parent.parent


class RunRejected(ValueError):
    """Raised when a run is not allowed into the pure history."""


def shape_issues(run: dict) -> list:
    issues = []
    if not isinstance(run, dict):
        return ["not_an_object"]
    if run.get("task") not in TASKS:
        issues.append("bad_task")
    if run.get("tier") not in TIERS:
        issues.append("bad_tier")
    if run.get("phase") not in PHASES:
        issues.append("bad_phase")
    for key in ("model_start", "model_end"):
        value = run.get(key)
        if not isinstance(value, str) or not value.strip():
            issues.append("bad_" + key)
    metrics = run.get("metrics")
    if not isinstance(metrics, dict):
        metrics = {}
    for metric in METRICS:
        value = metrics.get(metric)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            issues.append("bad_metric_" + metric)
    return issues


def classify_run(run: dict) -> str:
    if shape_issues(run):
        return "invalid"
    if run["model_start"] != run["model_end"]:
        return "mixed"
    if run.get("pinned") is not True:
        return "unpinned"
    return "pure"


def assert_pure(run: dict) -> None:
    status = classify_run(run)
    if status != "pure":
        raise RunRejected("%s row rejected: %s" % (status, ", ".join(shape_issues(run)) or status))


def ensure_outside_repo(path, repo_root=REPO_ROOT) -> Path:
    target = Path(path).expanduser().resolve()
    root = Path(repo_root).resolve()
    inside = target == root or target.is_relative_to(root)
    if inside:
        raise RunRejected("history path must be outside the repo: %s" % target)
    return target


def append_history(path, runs, repo_root=REPO_ROOT) -> int:
    target = ensure_outside_repo(path, repo_root)
    checked = []
    for run in runs:
        assert_pure(run)
        checked.append(run)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        for run in checked:
            handle.write(json.dumps(run, sort_keys=True, separators=(",", ":")) + "\n")
    return len(checked)


def read_history(path, repo_root=REPO_ROOT) -> list:
    target = ensure_outside_repo(path, repo_root)
    if not target.exists():
        return []
    with target.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def build_report(runs) -> dict:
    rejected = {}
    pure = []
    for run in runs:
        status = classify_run(run)
        if status == "pure":
            pure.append(run)
        else:
            rejected[status] = rejected.get(status, 0) + 1

    cells = {}
    for phase in PHASES:
        for tier in TIERS:
            cells["%s/%s" % (phase, tier)] = {
                "runs": sum(1 for r in pure if r["phase"] == phase and r["tier"] == tier)
            }

    metrics = []
    for metric in METRICS:
        entry = {"metric": metric, "phases": {}}
        for phase in PHASES:
            stats = {}
            for tier in TIERS:
                values = [
                    float(r["metrics"][metric])
                    for r in pure
                    if r["phase"] == phase and r["tier"] == tier
                ]
                total = sum(values)
                count = len(values)
                stats[tier] = {
                    "sum": total,
                    "n": count,
                    "mean": (total / count) if count else None,
                }
            free_mean = stats["free"]["mean"]
            paid_mean = stats["paid"]["mean"]
            if free_mean is None or not paid_mean:
                loss_pct = None
            else:
                loss_pct = round((1.0 - free_mean / paid_mean) * 100.0, 4)
            stats["loss_pct"] = loss_pct
            entry["phases"][phase] = stats
        metrics.append(entry)

    return {
        "tasks": list(TASKS),
        "design": {"tiers": list(TIERS), "phases": list(PHASES)},
        "rule": KEEP_KILL_RULE,
        "threshold_pct": LOSS_THRESHOLD_PCT,
        "counts": {
            "total_rows": len(runs),
            "pure_rows": len(pure),
            "rejected": rejected,
        },
        "cells": cells,
        "metrics": metrics,
    }


def format_table(report: dict) -> str:
    lines = [
        "Fixed 4-task package (simulated data only): " + " ".join(report["tasks"]),
        "Design: tiers=%s phases=%s" % (",".join(TIERS), ",".join(PHASES)),
        "Pre-registered rule: " + report["rule"],
        "",
        "Run counts (pure rows only):",
        "%-12s %-6s %s" % ("phase", "tier", "runs"),
    ]
    for phase in PHASES:
        for tier in TIERS:
            lines.append("%-12s %-6s %d" % (phase, tier, report["cells"]["%s/%s" % (phase, tier)]["runs"]))
    rejected = report["counts"]["rejected"]
    lines.append(
        "Rejected rows: mixed=%d unpinned=%d invalid=%d (total rows=%d, pure=%d)"
        % (rejected.get("mixed", 0), rejected.get("unpinned", 0), rejected.get("invalid", 0),
           report["counts"]["total_rows"], report["counts"]["pure_rows"])
    )
    lines.append("")
    lines.append("%-8s %-12s %-10s %-12s %-10s %-12s %-10s" % (
        "metric", "phase", "free raw", "free score", "paid raw", "paid score", "loss%"))
    for entry in report["metrics"]:
        for phase in PHASES:
            stats = entry["phases"][phase]
            loss = stats["loss_pct"]
            loss_text = "n/a" if loss is None else "%.4f%%" % loss
            lines.append("%-8s %-12s %-10s %-12s %-10s %-12s %-10s" % (
                entry["metric"], phase,
                "%g/%d" % (stats["free"]["sum"], stats["free"]["n"]),
                "n/a" if stats["free"]["mean"] is None else "%.4f" % stats["free"]["mean"],
                "%g/%d" % (stats["paid"]["sum"], stats["paid"]["n"]),
                "n/a" if stats["paid"]["mean"] is None else "%.4f" % stats["paid"]["mean"],
                loss_text,
            ))
    return "\n".join(lines)


def simulated_runs() -> list:
    values = {
        ("before_r1", "free"): ((1, 1, 1, 0), (0.60, 0.60, 0.60, 0.40)),
        ("before_r1", "paid"): ((1, 1, 1, 1), (0.90, 0.90, 0.90, 0.90)),
        ("after_r1", "free"): ((1, 1, 1, 1), (0.80, 0.80, 0.80, 0.80)),
        ("after_r1", "paid"): ((1, 1, 1, 1), (0.95, 0.95, 0.95, 0.95)),
    }
    runs = []
    for phase in PHASES:
        for tier in TIERS:
            passed, scores = values[(phase, tier)]
            model = "sim-free-v1" if tier == "free" else "sim-paid-v1"
            for index, task in enumerate(TASKS):
                runs.append({
                    "run_id": "%s-%s-%s" % (phase, tier, task),
                    "task": task,
                    "tier": tier,
                    "phase": phase,
                    "pinned": True,
                    "model_start": model,
                    "model_end": model,
                    "metrics": {"pass": passed[index], "score": scores[index]},
                })
    return runs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Offline 2x2 benchmark (simulated data only)")
    parser.add_argument("--runs", help="JSON file with a list of simulated run records")
    parser.add_argument("--history", help="caller-supplied JSONL path OUTSIDE the repo; pure runs are appended")
    args = parser.parse_args(argv)
    if not args.runs:
        parser.error("--runs is required (a JSON file of simulated runs)")
    with open(args.runs, "r", encoding="utf-8") as handle:
        runs = json.load(handle)
    if args.history:
        append_history(args.history, runs)
        runs = read_history(args.history)
    print(format_table(build_report(runs)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
