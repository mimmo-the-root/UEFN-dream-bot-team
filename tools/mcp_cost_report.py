#!/usr/bin/env python3
import argparse
import json
import os
import io
import sys


for _h in (os.path.join("project-template", "Claude", "hooks"), os.path.join("Claude", "hooks")):
    sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), _h))
import log_archive  # noqa: E402  (T-844: archived days + live file)


def load_rows(path):
    rows = []
    if path != "-" and not log_archive.exists(path):
        raise FileNotFoundError(path)
    stream = sys.stdin if path == "-" else io.StringIO("".join(log_archive.lines(path)))
    try:
        for line in stream:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    finally:
        if stream is not sys.stdin:
            stream.close()
    return rows


def tool_key(row):
    toolset = str(row.get("toolset") or "")[:120]
    tool = str(row.get("tool") or "")[:120]
    if toolset and tool:
        return toolset + "/" + tool
    return tool or toolset or "unknown"


def answer_chars(row):
    value = row.get("chars")
    if value is not None:
        try:
            return max(0, int(value))
        except (TypeError, ValueError):
            pass
    return len(str(row.get("peek") or ""))


def args_key(row):
    args = row.get("args")
    if isinstance(args, str):
        return args
    return json.dumps(args, sort_keys=True, ensure_ascii=False, default=str)


def analyze(rows):
    stats = {}
    runs = []
    current = None

    def close(run):
        if run is not None and run["length"] >= 3:
            runs.append(dict(run))
            s = stats[run["tool"]]
            s["runs"] += 1
            s["run_calls"] += run["length"]

    for number, row in enumerate(rows, 1):
        key = tool_key(row)
        args = args_key(row)
        s = stats.setdefault(key, {"tool": key, "chars": 0, "calls": 0, "rejected": 0, "runs": 0, "run_calls": 0})
        s["chars"] += answer_chars(row)
        s["calls"] += 1
        if row.get("r") == "rejected":
            s["rejected"] += 1
        if current and current["tool"] == key and current["args"] == args:
            current["length"] += 1
            current["end"] = number
        else:
            close(current)
            current = {"tool": key, "args": args, "start": number, "end": number, "length": 1}
    close(current)

    ranked = sorted(stats.values(), key=lambda s: (-s["chars"], s["tool"]))
    for s in ranked:
        s["rejected_pct"] = round(100.0 * s["rejected"] / s["calls"], 1) if s["calls"] else 0.0
    return {"tools": ranked, "runs": runs, "calls": len(rows), "chars": sum(answer_chars(r) for r in rows)}


def render(result, label):
    lines = ["MCP cost report: %s" % label, "ranked by answer characters; %d calls, %d chars" % (result["calls"], result["chars"])]
    for s in result["tools"]:
        lines.extend(["", "[%s]" % s["tool"],
                      "| chars | calls | rejected% | batchable runs |",
                      "|------:|------:|----------:|----------------|",
                      "| %6d | %5d | %8.1f | %d run / %d calls |" % (s["chars"], s["calls"], s["rejected_pct"], s["runs"], s["run_calls"])])
    lines.extend(["", "Batchable runs (3+ identical calls):"])
    if not result["runs"]:
        lines.append("  none")
    for run in result["runs"]:
        lines.append("  %s x%d args %s (lines %d-%d)" % (run["tool"], run["length"], run["args"][:60], run["start"], run["end"]))
    return "\n".join(lines)


def cli(argv=None):
    parser = argparse.ArgumentParser(description="Rank MCP tools by answer size from an explore ledger")
    parser.add_argument("--ledger", default=os.path.join("Claude", "logs", "explore-ledger.jsonl"), help="JSONL ledger path, or - for stdin")
    parser.add_argument("--json", action="store_true", help="Print the analysis as JSON")
    args = parser.parse_args(argv)
    result = analyze(load_rows(args.ledger))
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result, args.ledger))
    return 0


if __name__ == "__main__":
    sys.exit(cli())
