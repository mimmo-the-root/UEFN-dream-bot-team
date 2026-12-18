"""MCP-1C: "proven" counts only on the UEFN build that proved it. The ledger rows of earlier builds (or rows with no build) make a recipe
"proven on an earlier UEFN, replay here"; a row carrying the current build makes it proven here. The statuses in the recipes file never change."""
import json, os, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import recipes_status as R
bad = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: bad.append(name)
d = tempfile.mkdtemp()
recipes = {"A.B/Make": {"args": {"x": 1}, "status": "proven"}, "A.B/Read": {"args": {}, "status": "proven"},
           "A.B/Late": {"args": {}, "status": "tool-ok"}, "A.B/Idle": {"args": {}, "status": "unverified"}, "recipe/note#n": {}}
rp = os.path.join(d, "r.json"); json.dump(recipes, open(rp, "w"))
before = open(rp).read()
led = os.path.join(d, "explore-ledger.jsonl")
def rows(*rs): open(led, "w").write("\n".join(json.dumps(r) for r in rs) + "\n")
R.current_uefn = lambda: "6.0.0-1"
row = lambda tool, **kw: dict({"toolset": "A.B", "tool": tool, "args": "{\"x\": 1}" if tool == "Make" else "{}", "r": "ok", "src": "work", "d": "2026-12-18"}, **kw)
rows(row("Make", uefn="43.00-9"), row("Read"))           # an old build, and a row with no build
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("proofs of an earlier build or with no build are earlier, none is proven here", pr["proven"] == 0 and pr["earlier"] == 2 and pr["uefn"] == "6.0.0-1")
check("the counts still add up to the total", pr["proven"] + pr["earlier"] + pr["tool_ok"] + pr["unverified"] + pr["replay"] == pr["total"] == 4)
check("the weekly history line keeps counting proven on any build", pr["history"][-1]["proven"] == 2)
rows(row("Make", uefn="6.0.0-1"), row("Read", uefn="43.00-9"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("a row with the current build makes that recipe proven here, the other stays earlier", pr["proven"] == 1 and pr["earlier"] == 1)
rows(row("Make", uefn="6.0.0-1", r="rejected"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("a failed call on the current build is not a proof", pr["proven"] == 0)
rows(dict(row("Make"), args="{\"other\": 1}", uefn="6.0.0-1"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("another call form on the current build does not prove this form", pr["proven"] == 0)
R.current_uefn = lambda: ""
rows(row("Make", uefn=""))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"))
check("without a saved map nothing is proven here", pr["proven"] == 0 and pr["earlier"] == 2)
# the tool states and areas
R.current_uefn = lambda: "6.0.0-1"
rows(row("Make", uefn="6.0.0-1"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"), tools=["A.B/Make", "A.B/Read", "A.B/Late", "A.B/Idle"])
ts = pr["tool_states"]
check("tool states: proven here, earlier, answered, not tried", (ts["proven"], ts["earlier"], ts["answered"], ts["not_tried"]) == (1, 1, 1, 1))
check("areas carry the earlier count", sum(a["earlier"] for a in ts["areas"]) == 1 and sum(a["earlier"] for a in pr["areas"]) == 1)
check("tools_proven counts only proven here", pr["tools_proven"] == 1)
check("the recipes file was not touched and no status was changed", open(rp).read() == before)
print("ALL PASS" if not bad else "%d FAIL" % len(bad))
sys.exit(1 if bad else 0)
