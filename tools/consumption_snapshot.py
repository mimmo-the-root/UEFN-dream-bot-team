#!/usr/bin/env python3
"""Append one consumption snapshot row to LAB/plan/telemetry/consumption.jsonl.
Sources (all optional): logs/agent-console-tokens.json (session input/output/cache), logs/token-ledger.json
(paid/free totals, free tokens per model), logs/explore-ledger.jsonl (MCP calls), relay/ counts, KIT-VERSION.
Used to compare numbers BEFORE and AFTER a release (label them with --label). Read-only on every source.
Usage: python tools/consumption_snapshot.py --lab LAB [--label baseline-pre-R13] [--repo REPO]"""
import argparse, collections, datetime, json, os, subprocess, sys, time


def jload(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


for _h in (os.path.join("project-template", "Claude", "hooks"), os.path.join("Claude", "hooks")):
    sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), _h))
import log_archive  # noqa: E402  (T-844: archived days + live file)


def explore_stats(p):
    calls, by_tool, by_day, chars = 0, collections.Counter(), collections.Counter(), 0
    for ln in log_archive.lines(p):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        calls += 1
        by_tool[str(r.get("tool"))] += 1
        by_day[str(r.get("d"))] += 1
        chars += int(r.get("chars") or 0)  # written by the R16 hook (T-170); 0 before it exists
    return {"calls": calls, "top_tools": by_tool.most_common(5), "calls_last_days": sorted(by_day.items())[-3:],
            "answer_chars": chars}


def last_ts(path):
    """Timestamp of the last valid row in a consumption JSONL file; corrupt lines are ignored."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        raw = row.get("ts")
        if not raw:
            continue
        try:
            return datetime.datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
        except (TypeError, ValueError):
            continue
    return None


def due(path, now=None, max_age_seconds=3600):
    """True when there is no usable row or the last one is at least max_age_seconds old."""
    last = last_ts(path)
    return last is None or (time.time() if now is None else now) - last >= max_age_seconds


def snapshot(lab, repo, label, now=None):
    tok = jload(os.path.join(lab, "logs", "agent-console-tokens.json"))
    led = jload(os.path.join(lab, "logs", "token-ledger.json"))
    last = led.get("last") if isinstance(led.get("last"), dict) else {}
    relay = os.path.join(lab, "relay")
    cnt = {s: len([n for n in os.listdir(os.path.join(relay, s)) if n.endswith(".md")])
           for s in ("inbox", "running", "done") if os.path.isdir(os.path.join(relay, s))}
    ver = ""
    try:
        ver = open(os.path.join(repo, "project-template", "Claude", "KIT-VERSION"), encoding="utf-8").read().strip()
    except OSError:
        pass
    branch = ""
    try:
        branch = subprocess.run(["git", "-C", repo, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    inp, out = int(tok.get("input") or 0), int(tok.get("output") or 0)
    total = led.get("total") if isinstance(led.get("total"), dict) else {}
    cache = led.get("cache_total") if isinstance(led.get("cache_total"), dict) else {}
    releases = led.get("releases") if isinstance(led.get("releases"), dict) else {}
    moment = (datetime.datetime.fromtimestamp(now, datetime.timezone.utc) if now is not None
              else datetime.datetime.now(datetime.timezone.utc))
    return {"ts": moment.strftime("%Y-%m-%dT%H:%M:%SZ"), "label": label,
            "kit_version": ver, "branch": branch,
            "session": {"input": inp, "output": out, "cache_read": int(tok.get("cache_read") or 0),
                        "cache_creation": int(tok.get("cache_creation") or 0),
                        "in_out_ratio": round(inp / out, 1) if out else None},
            "ledger": {"paid": total.get("paid"), "free": total.get("free"),
                       "active_task": led.get("active_task"), "active_release": led.get("active_release"),
                       "releases": releases,
                       "cache_read": int(cache.get("cache_read") or 0),
                       "cache_creation": int(cache.get("cache_creation") or 0),
                       "cache_paid": cache.get("paid"), "cache_free": cache.get("free"),
                       "free_top_models": sorted(last.items(), key=lambda kv: -kv[1])[:5]},
            "mcp": explore_stats(os.path.join(lab, "logs", "explore-ledger.jsonl")), "relay": cnt}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab", required=True)
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--label", default="")
    ap.add_argument("--now", type=float)
    a = ap.parse_args(argv)
    row = snapshot(os.path.abspath(a.lab), os.path.abspath(a.repo), a.label, a.now)
    dest = os.path.join(a.lab, "plan", "telemetry", "consumption.jsonl")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(row, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
