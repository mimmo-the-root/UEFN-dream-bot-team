#!/usr/bin/env python3
"""T-603 (3): MCP page numbers. ONE total (live tools, class file keyed by full dotted names: 858) and ONE 'proven' (a live call answered ok with real args),
the last live call date from plan/telemetry/mcp-battery-<date>, and a missing explore-ledger.jsonl never shows zeros as success."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import console_state as cs

REAL = os.path.join(ROOT, "data", "mcp-tool-class.live.json")
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


def mk(tools, batteries=None, ledger=None):
    root = tempfile.mkdtemp(prefix="cs-mcp-")
    claude = os.path.join(root, "Claude")
    os.makedirs(os.path.join(claude, "logs"))
    os.makedirs(os.path.join(claude, "plan", "telemetry"))
    cls = os.path.join(root, "mcp-tool-class.live.json")
    json.dump({"count": len(tools), "tools": {t: "read" for t in tools}}, open(cls, "w"))
    for day, results in (batteries or {}).items():
        d = os.path.join(claude, "plan", "telemetry", "mcp-battery-" + day)
        os.makedirs(d)
        for i, r in enumerate(results):
            json.dump(r, open(os.path.join(d, "r%03d.json" % i), "w"))
    if ledger is not None:
        with open(os.path.join(claude, "logs", "explore-ledger.jsonl"), "w") as f:
            for r in ledger:
                f.write(json.dumps(r) + "\n")
    return claude, cls


T = ["A.X.One", "A.X.Two", "B.Y.Three", "B.Y.Four", "C.Z.Five"]
ok = lambda name, args, **k: dict({"live_name": name, "status": "ok", "args_used": args}, **k)

# --- the real class file: 858 live tools, keyed by full dotted names
real = json.load(open(REAL, encoding="utf-8"))
m = cs.mcp_numbers(os.path.join(tempfile.mkdtemp(prefix="cs-mcp-real-"), "Claude"), class_file=REAL)
check("total = 858 live tools, taken from the class file keyed by full dotted names", m["total"] == 858 == len(real["tools"]) == real["count"], m["total"])
check("every key is a full dotted name (Toolset.Sub.Tool)", all(k.count(".") >= 2 for k in real["tools"]))
check("no battery, no ledger: proven is UNKNOWN (None), never 0 shown as a result", m["proven"] is None and m["status"] == "no-live-call" and m["last_live_call"] == "", m)
check("the line the page shows says so in words", "no live call recorded" in m["text"] and "858" in m["text"], m["text"])

# --- proven = answered ok with real args; the other outcomes are counted apart
c, cls = mk(T, {"2026-12-04": [
    ok("A.X.One", {"actorPath": "/Game/X"}),                      # proven
    ok("A.X.Two", {}),                                               # ok but no args: only proven when no argument is needed
    ok("B.Y.Three", {}, no_args_needed=True),                       # proven: the tool takes no arguments
    {"live_name": "B.Y.Four", "status": "rejected", "args_used": {"a": "b"}},   # rejected: not proven
    {"live_name": "C.Z.Five", "status": "skipped", "why": "NEEDS_FIXTURE: no real value", "args_used": {}},  # not sent
    {"live_name": "Not.In.Live", "status": "ok", "args_used": {"a": "b"}},      # not a live tool: ignored
]})
m = cs.mcp_numbers(c, class_file=cls)
check("total from the class file (5)", m["total"] == 5, m)
check("proven = ok with real args or no argument needed (2)", m["proven"] == 2, m)
check("ok without args is 'answered', not proven", m["answered"] == 1, m)
check("rejected and skipped are counted apart, never as proven", m["rejected"] == 1 and m["skipped"] == 1, m)
check("a result for a tool that is not live is ignored", m["total"] == 5 and m["proven"] + m["answered"] + m["rejected"] + m["skipped"] <= 5, m)
check("last live call date comes from the battery folder", m["last_live_call"] == "2026-12-04" and "2026-12-04" in m["text"], m)
check("status ok", m["status"] == "ok", m)

# --- newest battery wins per tool (a later replay fixes an earlier rejection)
c, cls = mk(T, {"2026-11-26": [{"live_name": "A.X.One", "status": "rejected", "args_used": {"a": "b"}}],
                "2026-12-04": [ok("A.X.One", {"a": "b"})]})
m = cs.mcp_numbers(c, class_file=cls)
check("newest battery decides per tool", m["proven"] == 1 and m["rejected"] == 0 and m["last_live_call"] == "2026-12-04", m)

# --- a battery folder with no result files is not a live call
c, cls = mk(T, {"2026-12-04": []})
m = cs.mcp_numbers(c, class_file=cls)
check("empty battery folder: no live call, proven unknown", m["last_live_call"] == "" and m["proven"] is None, m)

# --- ledger missing / present: missing never turns into 'all zero = fine'
c, cls = mk(T, {"2026-12-04": [ok("A.X.One", {"a": "b"})]})
m = cs.mcp_numbers(c, class_file=cls)
check("explore-ledger.jsonl missing: tolerated, said out loud", m["ledger"]["present"] is False and "ledger missing" in m["text"], m)
check("missing ledger does not erase the battery numbers", m["proven"] == 1, m)
c, cls = mk(T, None, [{"d": "2026-12-01", "t": "10:00:00", "toolset": "A.X", "tool": "One", "r": "ok"}])
m = cs.mcp_numbers(c, class_file=cls)
check("ledger only: last write date is shown, proven stays unknown (a ledger row has no verified args)", m["ledger"]["present"] and m["ledger"]["last_write"] == "2026-12-01" and m["proven"] is None, m)
check("ledger 'ok' rows are answered, not proven", m["answered"] == 1 and m["status"] == "ledger-only", m)

# --- class file missing: no 858 invented
m = cs.mcp_numbers(os.path.join(tempfile.mkdtemp(prefix="cs-mcp-nocls-"), "Claude"), class_file=os.path.join(tempfile.gettempdir(), "nope-no-class.json"))
check("class file missing: total unknown (None), not 0", m["total"] is None and m["status"] == "no-class-file" and "unknown" in m["text"], m)

print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
