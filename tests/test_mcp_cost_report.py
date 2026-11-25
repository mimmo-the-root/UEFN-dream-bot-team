#!/usr/bin/env python3
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import mcp_cost_report as C

fails = []


def check(name, condition):
    print(("PASS " if condition else "FAIL ") + name)
    if not condition:
        fails.append(name)


fixture = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "mcp-cost-ledger.jsonl")
rows = C.load_rows(fixture)
check("the fixture ledger is read", len(rows) == 10)
result = C.analyze(rows)
tools = result["tools"]
check("tools are ranked by answer characters", [s["tool"] for s in tools] == ["A.Editor/FindAssets", "B.Asset/GetLogEntries", "C.Session/StartSession"])
check("each tool carries chars, calls and rejected share", [(s["chars"], s["calls"], s["rejected_pct"]) for s in tools] == [(4200, 4, 25.0), (1800, 3, 0.0), (600, 3, 33.3)])
check("runs of three identical calls are batchable", len(result["runs"]) == 2 and [(r["tool"], r["length"], r["start"], r["end"]) for r in result["runs"]] == [("B.Asset/GetLogEntries", 3, 2, 4), ("C.Session/StartSession", 3, 6, 8)])
check("separated identical calls are not a run", all(r["tool"] != "A.Editor/FindAssets" for r in result["runs"]))
text = C.render(result, "fixture")
check("one table is printed per tool", text.count("| chars | calls | rejected% | batchable runs |") == 3)
check("the table shows the batchable runs", "B.Asset/GetLogEntries x3 args {\"n\":3} (lines 2-4)" in text and "C.Session/StartSession x3 args {\"name\":\"round\"} (lines 6-8)" in text)
with tempfile.TemporaryDirectory() as d:
    ledger = os.path.join(d, "explore-ledger.jsonl")
    shutil.copyfile(fixture, ledger)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = C.cli(["--ledger", ledger])
    check("the command line prints the report from a ledger", code == 0 and buf.getvalue().count("| chars | calls | rejected% | batchable runs |") == 3)
    with open(ledger, "a", encoding="utf-8") as f:
        f.write("not json\n")
    check("a broken line is ignored", len(C.load_rows(ledger)) == 10)
    old = os.path.join(d, "old.jsonl")
    with open(old, "w", encoding="utf-8") as f:
        f.write(json.dumps({"tool": "Old/Read", "peek": "12345", "r": "ok"}) + "\n")
    check("an older row without chars falls back to the peek length", C.analyze(C.load_rows(old))["tools"][0]["chars"] == 5)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C.cli(["--ledger", old, "--json"])
    check("json output is available", json.loads(buf.getvalue())["calls"] == 1)
print("ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
