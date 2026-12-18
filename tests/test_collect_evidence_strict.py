"""T-755: the release step (publish.ps1 1b4, tools/collect_mcp_evidence.py) cannot mark a tool proven from this computer's ordinary work.
Only a row written by mcp_lab.py on the UEFN build of the saved map counts; with no saved map, or on this PC today, proven stays 0."""
import json, os, subprocess, sys, tempfile
d = tempfile.mkdtemp(); os.environ["HOME"] = d; os.environ["USERPROFILE"] = d
os.environ["UEFN_FAB_LAB_DIR"] = os.path.join(d, "lab")
os.environ["UEFN_MCP_EVIDENCE"] = os.path.join(d, "mcp-evidence.json")
os.environ["UEFN_KIT_MCP_DIR"] = os.path.join(d, "map")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import recipes_status as RS
import collect_mcp_evidence as CE
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

rp = os.path.join(d, "recipes.json")
rec = {"T.Set/A": {"args": {"n": "x"}, "status": "unverified"}, "T.Set/B": {"args": {"n": "x"}, "status": "tool-ok"}, "T.Set/Old": {"args": {"n": "x"}, "status": "proven"}}
open(rp, "w", encoding="utf-8", newline="").write(json.dumps(rec, indent=2, ensure_ascii=False))
proj = os.path.join(d, "P"); os.makedirs(os.path.join(proj, "Claude", "logs")); os.makedirs(os.path.join(d, ".claude"))
json.dump([proj], open(os.path.join(d, ".claude", "kit-projects.json"), "w"))
led = os.path.join(proj, "Claude", "logs", "explore-ledger.jsonl")
args = json.dumps({"n": "x"})
rows = [{"toolset": "T.Set", "tool": t, "src": s, "r": "ok", "args": args, "uefn": "9.9.9-1"} for t in ("A", "B") for s in ("work", "replay")]
open(led, "w").write("\n".join(json.dumps(r) for r in rows) + "\n")
ok(RS.ledger_paths() == [led], "the ledger of the project is found")
ok(CE.collect(recipes_path=rp) == [], "no saved map: nothing is proven, even with 4 ok rows of the work hook")
os.makedirs(os.environ["UEFN_KIT_MCP_DIR"]); json.dump({"uefn_version": "9.9.9-1", "tools": {}}, open(os.path.join(os.environ["UEFN_KIT_MCP_DIR"], "latest.json"), "w"))
ok(CE.collect(recipes_path=rp) == [], "a saved map and ok rows of the work hook on that build: still nothing")
open(led, "a").write(json.dumps({"toolset": "T.Set", "tool": "A", "src": "battery", "by": "mcp_lab", "r": "ok", "args": args, "uefn": "9.9.9-1"}) + "\n")
ok(CE.collect(dry=True, recipes_path=rp) == ["T.Set/A"], "a battery row of the wrapper on the current build counts, for that recipe only")
got = json.load(open(rp)); ok(got["T.Set/A"]["status"] == "unverified", "a dry run writes nothing")
before = dict((k, v["status"]) for k, v in json.load(open(rp)).items())
CE.collect(recipes_path=rp)
after = dict((k, v["status"]) for k, v in json.load(open(rp)).items())
ok(after == dict(before, **{"T.Set/A": "proven"}), "the release changes exactly that one status line")
ok(not os.path.exists(os.environ["UEFN_MCP_EVIDENCE"]), "the release step no longer writes the profile store")
# the wrapper stamps its rows
src = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp_lab.py"), encoding="utf-8").read()
ok('"by": "mcp_lab"' in src and '"uefn": _uefn_build()' in src, "mcp_lab.py writes by and uefn on every row")
# the shipped file: the number of proven recipes of THIS UEFN is the number of rows of the current build by the wrapper
shipped = json.load(open(os.path.join(ROOT, "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json"), encoding="utf-8"))
print("OK (recipes in the repo file:", len(shipped), ", proven on an earlier UEFN:", sum(1 for v in shipped.values() if v.get("status") == "proven"), ")")
