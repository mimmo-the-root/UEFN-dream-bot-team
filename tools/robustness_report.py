#!/usr/bin/env python3
"""robustness_report.py - write the six robustness numbers from real telemetry (T-148).

Usage:
  python tools/robustness_report.py [--lab PATH] [--events PATH] [--runs PATH]
      [--ledger PATH] [--consumption PATH] [--gate PATH] [--usage PATH]
      [--now ISO|epoch] [--targets PATH] [--out PATH]

A missing input or a metric with no observations is written as "unknown", never 0.
Legacy event names are folded into the three T-149 kinds. Only --out is written.
"""
import argparse
import glob
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import telemetry_run as T

UNKNOWN = "unknown"
BLOCKED_KINDS = ("blocked_window", "blocking_window", "limit_busy")
CONTEXT_KINDS = ("context_loss", "session_compact")
OWNER_KINDS = ("owner_intervention", "owner_answer")
PAID_PROVIDERS = {"claude-plan", "anthropic"}
DEFAULT_OUT = os.path.join(ROOT, "plan", "robustness.json")
DEFAULT_TARGETS = os.path.join(ROOT, "data", "robustness-targets.json")
WEEK = 7 * 24 * 3600


def read_jsonl(path):
    rows = []
    if not path:
        return rows
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return rows
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def read_json(path):
    if not path:
        return None
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def day_of(value):
    text = str(value or "")
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    if not text:
        return ""
    try:
        return T._iso(num(text))[:10]
    except (ValueError, OverflowError, OSError):
        return ""


def days_in(rows):
    return sorted({day_of(row.get("ts") or row.get("ts_start")) for row in rows} - {""})


def count_kinds(rows, kinds):
    return sum(1 for row in rows if row.get("event") in kinds)


def per_day(rows, kinds):
    count = count_kinds(rows, kinds)
    days = days_in(rows)
    if not count or not days:
        return UNKNOWN
    return round(float(count) / len(days), 4)


def context_per_package(events, runs):
    count = count_kinds(events, CONTEXT_KINDS)
    packages = {str(row.get("cmd") or "").strip() for row in events + runs}
    packages.discard("")
    if not count or not packages:
        return UNKNOWN
    return round(float(count) / len(packages), 4)


def ledger_share(ledger):
    total = ledger.get("total") if isinstance(ledger, dict) else None
    if not isinstance(total, dict):
        return None
    paid, free = num(total.get("paid")), num(total.get("free"))
    if paid + free <= 0:
        return None
    return paid / (paid + free)


def paid_share(ledger, consumption):
    share = ledger_share(ledger)
    if share is not None:
        return round(share, 4)
    rows = read_jsonl(consumption)
    for row in reversed(rows):
        share = ledger_share(row.get("ledger"))
        if share is not None:
            return round(share, 4)
    return UNKNOWN


def gate_records(data):
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    for key in ("results", "checks", "records", "history"):
        if isinstance(data.get(key), list):
            return data[key]
    return [dict(value, task=task) if isinstance(value, dict) else {"task": task, "value": value}
            for task, value in data.items() if not str(task).startswith("_")]


def is_free(record):
    if isinstance(record.get("free"), bool):
        return record["free"]
    tier = str(record.get("tier") or "").strip().lower()
    if tier:
        return tier == "free"
    model = str(record.get("model") or record.get("provider") or "").lower()
    if not model:
        return False
    return not any(paid in model for paid in PAID_PROVIDERS)


def attempts_of(record):
    attempts = record.get("attempts")
    if isinstance(attempts, list) and attempts:
        return [item if isinstance(item, dict) else {"verdict": item} for item in attempts]
    return [record]


def passed(record):
    verdict = str(record.get("verdict") or record.get("value") or "").strip().upper()
    if verdict in ("PASS", "OK", "APPROVED"):
        return True
    if verdict in ("FAIL", "FAILED", "REJECTED", "BLOCKED", "HALTED"):
        return False
    if "reworks" in record or "fails" in record:
        return num(record.get("reworks", record.get("fails"))) == 0
    if isinstance(record.get("first_pass"), bool):
        return record["first_pass"]
    return False


def first_pass_free(gate):
    records = [record for record in gate_records(gate) if isinstance(record, dict) and is_free(record)]
    groups = {}
    for record in records:
        task = str(record.get("task") or record.get("id") or "")
        if task:
            groups.setdefault(task, []).extend(attempts_of(record))
    if not groups:
        return UNKNOWN
    accepted = sum(1 for group in groups.values() if group and passed(group[0]))
    return round(float(accepted) / len(groups), 4)


def timestamp(value):
    if value is None:
        return time.time()
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", text):
        try:
            return float(text)
        except ValueError:
            pass
    text = text.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return time.time()
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.timestamp()


def pro_use(usage, now):
    if not isinstance(usage, dict) or not usage:
        return UNKNOWN
    end = timestamp(now)
    start = end - WEEK
    paid = total = 0.0
    for entry in usage.values():
        if not isinstance(entry, dict):
            continue
        provider = str(entry.get("provider") or "").strip().lower()
        buckets = entry.get("hours")
        if not isinstance(buckets, dict):
            continue
        for hour, bucket in buckets.items():
            try:
                moment = int(hour) * 3600
            except (TypeError, ValueError):
                continue
            if not start <= moment <= end or not isinstance(bucket, (list, tuple)) or len(bucket) < 3:
                continue
            requests = num(bucket[2])
            total += requests
            if provider in PAID_PROVIDERS:
                paid += requests
    if total <= 0:
        return UNKNOWN
    return round(paid / total, 4)


def read_targets(path):
    """Return {metric: {"op", "value"}} from the targets file, or {} when missing or broken (T-150)."""
    data = read_json(path)
    targets = data.get("targets") if isinstance(data, dict) else None
    if not isinstance(targets, dict):
        return {}
    return {key: dict(value) for key, value in targets.items()
            if isinstance(value, dict) and value.get("op") in ("max", "min")
            and isinstance(value.get("value"), (int, float))}


def lab_from_env():
    for key in ("ROBUSTNESS_LAB", "CLAUDE_PROJECT_DIR", "UEFN_LAB_ROOT"):
        value = os.environ.get(key) or ""
        if value and os.path.isdir(os.path.join(value, "Claude", "plan", "telemetry")):
            return os.path.abspath(value)
    return ""


def discover_lab():
    found = []
    current = ROOT
    for _ in range(4):
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
        for pattern in (os.path.join(current, "*", "*", "Content", "Claude", "plan", "telemetry", "events.jsonl"),
                        os.path.join(current, "*", "Content", "Claude", "plan", "telemetry", "events.jsonl"),
                        os.path.join(current, "Content", "Claude", "plan", "telemetry", "events.jsonl")):
            found.extend(glob.glob(pattern))
    if not found:
        return ""
    found = sorted(set(found), key=lambda path: ("lab" not in path.lower(), path))
    return os.path.abspath(os.path.join(found[0], os.pardir, os.pardir, os.pardir, os.pardir))


def usage_default():
    home = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
    return os.path.join(home, "usage-72h.json")


def basename(path):
    return os.path.basename(path) if path else ""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--lab")
    parser.add_argument("--events")
    parser.add_argument("--runs")
    parser.add_argument("--ledger")
    parser.add_argument("--consumption")
    parser.add_argument("--gate")
    parser.add_argument("--usage")
    parser.add_argument("--now")
    parser.add_argument("--targets")
    parser.add_argument("--out")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    lab = args.lab or lab_from_env() or discover_lab()
    telemetry = os.path.join(lab, "Claude", "plan", "telemetry") if lab else ""
    events = args.events or (os.path.join(telemetry, "events.jsonl") if telemetry else T.EVENTS)
    runs = args.runs or (os.path.join(telemetry, "runs.jsonl") if telemetry else "")
    ledger = args.ledger or (os.path.join(lab, "Claude", "logs", "token-ledger.json") if lab else "")
    consumption = args.consumption or (os.path.join(telemetry, "consumption.jsonl") if telemetry else "")
    gate = args.gate or (os.path.join(telemetry, "gate-results.json") if telemetry else "")
    usage = args.usage or usage_default()

    event_rows = read_jsonl(events)
    counts = {kind: sum(1 for row in event_rows if row.get("event") == kind) for kind in T.EVENT_TYPES}
    numbers = {
        "blocked_windows_per_day": per_day(event_rows, BLOCKED_KINDS),
        "context_losses_per_package": context_per_package(event_rows, read_jsonl(runs)),
        "paid_token_share": paid_share(read_json(ledger), consumption),
        "first_pass_acceptance_free": first_pass_free(read_json(gate)),
        "weekly_pro_use": pro_use(read_json(usage), args.now),
        "owner_interventions_per_day": per_day(event_rows, OWNER_KINDS),
    }
    payload = {"src": "robustness_report", "ts": T._iso(time.time()), "numbers": numbers}
    payload.update(numbers)
    payload["targets"] = read_targets(args.targets or DEFAULT_TARGETS)
    payload["events"] = counts
    payload["total"] = sum(counts.values())
    payload["sources"] = {"events": basename(events), "runs": basename(runs),
                          "ledger": basename(ledger), "gate": basename(gate), "usage": basename(usage)}

    text = json.dumps(payload, ensure_ascii=False)
    out = args.out or DEFAULT_OUT
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
