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
# T-1401: a tool the wrapper proved and that has no recipe gets one; names from the schema only
import toolset_diff as TD
required = json.load(open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp-required-args.json"), encoding="utf-8"))
avoided = next(iter(json.load(open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp-avoid.json"), encoding="utf-8"))["avoid"]))
full, spec = next((k, v) for k, v in sorted(required.items()) if v.get("r") and k.replace(".", "/") != avoided)
name, need = full.rsplit(".", 1)[0] + "/" + full.rsplit(".", 1)[1], spec["r"][0]
tools = {name: {"a": "read", "pn": [need]}, avoided: {"a": "write", "pn": []}, "Mine.Own/Thing": {"a": "read", "pn": ["n"]}}
json.dump({"uefn_version": "9.9.9-1", "tools": tools}, open(os.path.join(os.environ["UEFN_KIT_MCP_DIR"], "latest.json"), "w"))
call = {need: "/secret/path", "not_in_schema": "secret"}
open(led, "a").write("".join(json.dumps({"toolset": t.split("/")[0], "tool": t.split("/")[1], "by": "mcp_lab", "r": "ok", "args": json.dumps(call), "uefn": "9.9.9-1"}) + "\n" for t in tools))
ok(CE.missing_recipes(rec, [led], "9.9.9-1", set()).keys() == {name}, "only the shipped, not avoided tool gets a recipe")
ok(CE.missing_recipes(rec, [led], "9.9.9-1", {name}) == {}, "a tool kept private stays out")
short = name.split(".")[0] + "/" + name.split("/")[1]
ok(CE.missing_recipes({short: {"args": {}}}, [led], "9.9.9-1", set()) == {}, "a recipe under the short toolset name already counts")
CE.collect(recipes_path=rp)
made = json.load(open(rp))[name]
ok(list(made["args"]) == [need] and made["status"] == "proven" and made["auto"] and not made["writes"], "the added recipe holds schema names")
ok("secret" not in open(rp).read(), "no value from the ledger enters the kit")
ok(CE.collect(recipes_path=rp) == [], "a second run adds nothing")
# the wrapper stamps its rows
src = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp_lab.py"), encoding="utf-8").read()
ok('"by": "mcp_lab"' in src and '"uefn": _uefn_build()' in src, "mcp_lab.py writes by and uefn on every row")
# the shipped file: the number of proven recipes of THIS UEFN is the number of rows of the current build by the wrapper
shipped = json.load(open(os.path.join(ROOT, "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json"), encoding="utf-8"))
print("OK (recipes in the repo file:", len(shipped), ", proven:", sum(1 for v in shipped.values() if v.get("status") == "proven"), ")")
