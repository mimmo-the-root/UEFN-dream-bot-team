"""T-892: a proof made in one project on this computer counts in every other project, on the same UEFN build only."""
import json, os, sys, tempfile
d = tempfile.mkdtemp(); os.environ["HOME"] = d; os.environ["USERPROFILE"] = d
os.environ["UEFN_MCP_EVIDENCE"] = os.path.join(d, "mcp-evidence.json")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import recipes_status as R
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

rp = os.path.join(d, "r.json")
json.dump({"A.B/Make": {"args": {"x": 1}, "status": "unverified"}, "A.B/Read": {"args": {}, "status": "unverified"}}, open(rp, "w"))
tools = ["A.B/Make", "A.B/Read"]
R.current_uefn = lambda: "6.0.0-1"
one, two = os.path.join(d, "one.jsonl"), os.path.join(d, "two.jsonl")
row = lambda tool, args, **kw: dict({"toolset": "A.B", "tool": tool, "args": json.dumps(args), "r": "ok", "src": "work", "uefn": "6.0.0-1"}, **kw)
json.dump({"proven": {"A.B/Old": ["{}"]}}, open(os.environ["UEFN_MCP_EVIDENCE"], "w"))   # a store written before builds were kept
open(one, "w").write(json.dumps(row("Make", {"x": 5})) + "\n" + json.dumps(row("Read", {}, uefn="5.0.0-9")) + "\n")
R.sync([one])
store = R.load_store()
ok(store["proven"]["A.B/Old"] == ["{}"] and "A.B/Make" in store["builds"], "old entries are kept and the build is added")
progress = lambda led: R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"), tools=tools)
pr = progress(two)   # the second project has no calls
ok(pr["proven"] == 1 and pr["tool_states"]["proven"] == 1 and pr["tool_states"]["not_tried"] == 1, "a project with no calls shows the shared proof, same build only")
open(two, "w").write(json.dumps(row("Make", {"x": 2}, r="rejected")) + "\n")
pr = progress(two)
ok(pr["replay"] == 1 and pr["tool_states"]["replay"] == 1 and pr["tool_states"]["proven"] == 0, "the latest real call of this project wins")
R.current_uefn = lambda: "7.0.0-1"
os.remove(two)
pr = progress(two)
ok(pr["proven"] == 0 and pr["tool_states"]["proven"] == 0, "nothing is shared across UEFN builds")
print("ALL PASS")
