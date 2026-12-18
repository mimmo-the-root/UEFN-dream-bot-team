"""MCP-1D: every row of the work log carries the UEFN build ("uefn"), null without a map; a proof made on the open build proves the recipe here.
Also: the stats key behind the README badge is spelled the same everywhere."""
import json, os, re, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
H = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, H)
import mcp_work_log as W, recipes_status as R
bad = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: bad.append(name)
def payload(event="PostToolUse", ok=True):
    p = {"hook_event_name": event, "session_id": "s", "tool_name": "mcp__unreal-mcp__call_tool",
         "tool_input": {"toolset_name": "A.B", "tool_name": "Make", "arguments": {"x": 1}}}
    if ok: p["tool_response"] = "{\"ok\": true}"
    else: p["error"] = "boom"
    return p
R.current_uefn = lambda: "6.0.0-1"
r = W.row_from_payload(payload()); check("a successful call carries the build", r and r["uefn"] == "6.0.0-1" and r["r"] == "ok")
r = W.row_from_payload(payload("PostToolUseFailure", False)); check("a failed call carries the build", r and r["uefn"] == "6.0.0-1" and r["r"] == "rejected")
R.current_uefn = lambda: ""
r = W.row_from_payload(payload()); check("without a map the field is null, the row is still written", r and "uefn" in r and r["uefn"] is None)
def boom(): raise RuntimeError("no map")
R.current_uefn = boom
r = W.row_from_payload(payload()); check("an error reading the map never stops the row", r and r["uefn"] is None)
# a row written by the hook proves the recipe here
R.current_uefn = lambda: "6.0.0-1"
d = tempfile.mkdtemp(); led = os.path.join(d, "explore-ledger.jsonl")
open(led, "w").write(json.dumps(W.row_from_payload(payload())) + "\n")
rp = os.path.join(d, "r.json"); json.dump({"A.B/Make": {"args": {"x": 1}, "status": "proven"}}, open(rp, "w"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("the recipe becomes proven on this UEFN", pr["proven"] == 1 and pr["earlier"] == 0)
R.current_uefn = lambda: "6.0.1-2"
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("on a newer build the same row is earlier", pr["proven"] == 0 and pr["earlier"] == 1)
# one spelling of the stats key everywhere
def rd(*a): return open(os.path.join(ROOT, *a), encoding="utf-8").read()
key = "recipes_earlier_uefn"
check("kit-stats.json (docs and console copy) has the key", all(key in json.loads(rd(*f)) for f in (("docs", "kit-stats.json"), ("project-template", "Claude", "community", "kit-stats.json"))))
check("the README badge reads the key", "query=%24." + key + "&" in rd("README.md"))
check("both console servers and the builder read or write the key", all(key in rd(*f) for f in (("project-template", "Claude", "hooks", "agent-console-server.py"), ("project-template", "Claude", "hooks", "agent-console-server.ps1"), ("tools", "build_kit_stats.py"))))
old = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [x for x in dn if x not in (".git", "data", "__pycache__", "local-evidence")]  # local-evidence: git-ignored scratch (screenshots, archives of old versions for audits)
    for f in fn:
        if f.endswith((".py", ".ps1", ".html", ".json", ".md", ".yml")) and f not in ("CHANGELOG.md", "whats-new.json", "test_work_log_uefn.py"):
            try:
                if "recipes_proven" in open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read(): old.append(f)
            except OSError: pass
check("the old key recipes_proven is used nowhere (%s)" % old, not old)
print("ALL PASS" if not bad else "%d FAIL" % len(bad)); sys.exit(1 if bad else 0)
