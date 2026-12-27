"""T-1009: one state per tool: works, does not work, not tried. A proof stays valid after a UEFN update; the latest real call decides.
The statuses in the recipes file never change."""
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
check("proofs of an earlier build or with no build still work", pr["proven"] == 3 and pr["unverified"] == 1 and pr["replay"] == 0 and pr["uefn"] == "6.0.0-1")
check("the counts add up to the total, with no earlier state", pr["proven"] + pr["unverified"] + pr["replay"] == pr["total"] == 4 and "earlier" not in pr and "tool_ok" not in pr)
rows(row("Make", uefn="43.00-9"), row("Make", uefn="6.0.0-1", r="rejected"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"), tools=["A.B/Make", "A.B/Read", "A.B/Late", "A.B/Idle"])
ts = pr["tool_states"]
check("a later failure turns the tool to does not work", pr["replay"] == 1 and (ts["proven"], ts["replay"], ts["not_tried"]) == (2, 1, 1))
check("a tool never tried is not shown as works", ts["not_tried"] == 1 and sum(a["unverified"] for a in ts["areas"]) == 1)
check("tools_proven counts the working ones", pr["tools_proven"] == 2)
rows(row("Make", r="rejected"), row("Make"))
pr = R.progress(ledger=led, recipes_path=rp, history=os.path.join(d, "h.json"), tools=["A.B/Make"])
check("a later success turns it back", pr["tool_states"]["proven"] == 1 and pr["replay"] == 0)
check("the recipes file was not touched and no status was changed", open(rp).read() == before)
print("ALL PASS" if not bad else "%d FAIL" % len(bad))
sys.exit(1 if bad else 0)
