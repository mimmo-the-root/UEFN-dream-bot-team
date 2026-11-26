#!/usr/bin/env python3
"""free_tokens.py - count free tokens from the router ledger, run telemetry and OpenCode rows (T-167).

   python tools/free_tokens.py [--project PATH] [--out PATH] [--now ISO] [--lane-tokens PATH]
Writes Claude/community/free-tokens.json with today, week, total and by_provider. Missing sources are skipped.

"""
import json, os, sys, time
from datetime import datetime, timezone, timedelta

TOOL_ROOT = os.path.dirname(os.path.abspath(__file__))
KIT_ROOT = os.path.dirname(TOOL_ROOT)
DEFAULT_PROJECT = os.path.join(KIT_ROOT, "project-template")
SRC = "free_tokens"


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _load_jsonl(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    rows.append(row)
    except OSError:
        pass
    return rows


def _num(value):
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def _day(value, now):
    if isinstance(value, str) and value:
        try:
            d = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).date().isoformat()
        except ValueError:
            return value[:10]
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, timezone.utc).date().isoformat()
    return now.date().isoformat()


def _row_day(row, now):
    for key in ("day", "date", "ts", "ts_start", "time", "at"):
        if row.get(key) is not None:
            return _day(row[key], now)
    return now.date().isoformat()


def _tokens(row):
    nested = row.get("tokens") if isinstance(row.get("tokens"), dict) else {}
    cache = nested.get("cache") if isinstance(nested.get("cache"), dict) else {}
    cache_value = row.get("tokens_cache", row.get("cache"))
    if not isinstance(cache_value, (int, float)):
        cache_value = _num(cache.get("read")) + _num(cache.get("write"))
    return (_num(row.get("tokens_in", nested.get("input"))),
            _num(row.get("tokens_out", nested.get("output"))),
            _num(cache_value))


def _identity(row):
    provider = row.get("provider") or row.get("providerID")
    model = row.get("model") or row.get("modelID") or ""
    if not provider and "/" in str(model):
        provider, model = str(model).split("/", 1)
    if not provider:
        return None
    return str(provider), str(model or "unknown")


def _free_names(routing):
    names = set()
    for key in ("free_names", "free_tier", "free_providers", "free", "providers_free"):
        value = routing.get(key)
        if isinstance(value, dict):
            for name, flag in value.items():
                if flag is True or str(flag).lower() in ("free", "yes", "on"):
                    names.add(str(name).lower())
        elif isinstance(value, (list, tuple)):
            for name in value:
                if isinstance(name, str):
                    names.add(name.lower())
                elif isinstance(name, dict) and name.get("provider"):
                    names.add(str(name["provider"]).lower())
    for entry in routing.get("chain") or []:
        if isinstance(entry, dict) and (entry.get("free") is True or str(entry.get("tier", "")).lower() == "free"):
            name = entry.get("provider") or entry.get("name")
            if name:
                names.add(str(name).lower())
    return names


def _is_free(row, provider, free_names):
    if row.get("free") is False:
        return False
    if row.get("free") is True or row.get("src") == "mcp_lane":
        return True
    key = provider.lower()
    if key in free_names or ":free" in key or ":free" in str(row.get("model", "")).lower():
        return True
    return row.get("worker") == "opencode" or row.get("src") == "opencode_telemetry"


def _walk_ledger(node, rows):
    if not isinstance(node, dict):
        return
    if _identity(node):
        rows.append(node)
        return
    for value in node.values():
        if isinstance(value, dict):
            _walk_ledger(value, rows)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    _walk_ledger(item, rows)


def compute(project=None, now=None, runs=None, ledger=None, routing=None, lane_tokens=None):
    project = project or DEFAULT_PROJECT
    now = now or datetime.now(timezone.utc)
    runs = runs if runs is not None else os.path.join(project, "Claude", "plan", "telemetry", "runs.jsonl")
    ledger = ledger if ledger is not None else os.path.join(project, "Claude", "logs", "token-ledger.json")
    routing = routing if routing is not None else os.path.join(project, "Claude", "logs", "current-route.json")
    lane_tokens = lane_tokens if lane_tokens is not None else os.path.join(project, "Claude", "logs", "mcp-lane-tokens.jsonl")
    free_names = _free_names(_load_json(routing))
    rows = _load_jsonl(runs)
    ledger_rows = []
    _walk_ledger(_load_json(ledger), ledger_rows)
    rows.extend(ledger_rows)
    rows.extend(_load_jsonl(lane_tokens))
    today = now.date().isoformat()
    week_start = (now.date() - timedelta(days=6)).isoformat()
    groups = {}
    by_day = {}
    for row in rows:
        identity = _identity(row)
        if not identity:
            continue
        provider, model = identity
        tin, tout, tcache = _tokens(row)
        if not (tin or tout or tcache):
            continue
        day = _row_day(row, now)
        if not _is_free(row, provider, free_names):
            continue
        group = groups.setdefault((provider, model), {"provider": provider, "model": model,
                                                      "tokens_in": 0, "tokens_out": 0,
                                                      "tokens_cache": 0, "tokens_today": 0,
                                                      "last_used": ""})
        group["tokens_in"] += tin
        group["tokens_out"] += tout
        group["tokens_cache"] += tcache
        if now.date().isoformat() == day:
            group["tokens_today"] += tin + tout + tcache
        if day > group["last_used"]:
            group["last_used"] = day
        slot = by_day.setdefault(day, {"tokens_in": 0, "tokens_out": 0, "tokens_cache": 0})
        slot["tokens_in"] += tin
        slot["tokens_out"] += tout
        slot["tokens_cache"] += tcache
    by_provider = sorted(groups.values(),
                         key=lambda x: -(x["tokens_in"] + x["tokens_out"] + x["tokens_cache"]))
    total = sum(x["tokens_in"] + x["tokens_out"] + x["tokens_cache"] for x in by_provider)
    week = sum(sum(v.values()) for day, v in by_day.items() if day >= week_start)
    return {"src": SRC, "today": sum(x["tokens_today"] for x in by_provider),
            "week": week, "total": total, "by_provider": by_provider,
            "by_day": {day: by_day[day] for day in sorted(by_day)}}


def read_payload(project=None, now=None):
    path = os.path.join(project or DEFAULT_PROJECT, "Claude", "community", "free-tokens.json")
    payload = _load_json(path)
    return payload if payload.get("by_provider") is not None else compute(project, now)


def write(payload, out=None):
    path = out or os.path.join(DEFAULT_PROJECT, "Claude", "community", "free-tokens.json")
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return path


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    project = _arg(argv, "--project")
    now = datetime.fromisoformat(_arg(argv, "--now").replace("Z", "+00:00")) if "--now" in argv else None
    payload = compute(project, now, _arg(argv, "--runs"), _arg(argv, "--ledger"), _arg(argv, "--routing"),
                      _arg(argv, "--lane-tokens"))
    path = write(payload, _arg(argv, "--out"))
    print(json.dumps({"path": path, "today": payload["today"], "week": payload["week"],
                      "total": payload["total"], "providers": len(payload["by_provider"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
