"""mcp_probe_params: offline golden set, schema echoes, renames, safe calls and recipes output."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import mcp_probe_params as P  # noqa: E402

ok = lambda condition, message: (print(("PASS " if condition else "FAIL ") + message), condition or sys.exit(1))
FIXTURES = ROOT / "tools" / "data" / "mcp_probe_fixtures"
loaded = P.load_fixtures(FIXTURES)
result = P.probe(loaded)
report = P.score(result, loaded)
tools = result["tools"]

ok(report["ratio"] >= 0.8 and report["matched"] == 14, "golden: %d/%d names (%.0f%%)" % (report["matched"], report["total"], report["ratio"] * 100))
ok(not report["missing_renames"] and result["found_renames"] == ["assetPath", "baseClass", "dataTable", "logCategory"],
   "all four 43.00 argument renames found by the probe")
ok(tools["ConsoleToolset/GetLogEntries"]["args"]["logCategory"]["enum"] == ["LogTemp", "LogVerse"],
   "enum values come from the tool list")
ok(tools["EditorToolset/GetAssetClass"]["args"]["assetPath"]["required"] is True
   and "refused-echo" in tools["EditorToolset/GetAssetClass"]["source"], "required names come from the refused-call schema echo")
ok(tools["EditorToolset/GetDataTableRows"]["args"]["dataTable"]["type"] == "object",
   "nested object types survive the schema echo")
ok(tools["ConsoleToolset/GetLogEntries"]["fix"] == {"category": "logCategory", "max_entries": "maxEntries"},
   "old recipe names map to the discovered 43.00 names")
ok(tools["EditorToolset/GetAssetClass"]["fix"].get("asset_path") == "assetPath"
   and tools["ValkyrieToolset/CreateWidgetBlueprint"]["fix"].get("base_class") == "baseClass"
   and tools["EditorToolset/GetDataTableRows"]["fix"].get("data_table") == "dataTable",
   "assetPath, baseClass and dataTable are found from old recipe names without a human")
ok(report["readonly"] == 11 and report["calls"] == 11 and all(t["call"] is None for t in tools.values() if not t["readonly"]),
   "a minimal call exists for every read-only tool and no write tool gets one")
ok(tools["ConsoleToolset/GetLogEntries"]["call"]["arguments"] == {"logCategory": "LogTemp"},
   "the minimal call carries required arguments only")
ok(tools["EditorToolset/GetCurrentLevel"]["call"]["arguments"] == {}
   and tools["EditorToolset/FindAssets"]["call"]["arguments"] == {"folderPath": "/Engine/BasicShapes", "name": "Cube"},
   "no-argument and multi-argument calls are built from safe fixtures")

with tempfile.TemporaryDirectory() as tmp:
    recipes_path = os.path.join(tmp, "recipes.json")
    P.write_recipes(result, recipes_path)
    recipes = json.loads(Path(recipes_path).read_text(encoding="utf-8"))
    entry = recipes["ConsoleToolset/GetLogEntries"]
    ok(set(entry["args43"]) == {"logCategory", "maxEntries"} and entry["probe"]["args"]["logCategory"]["required"],
       "argument specs and 43.00 names are written into recipes")
    ok(recipes["EditorToolset/GetDataTableRows"]["probe"]["call"]["arguments"]["dataTable"]["refPath"].startswith("/Engine/"),
       "the saved call uses a safe fixture value")
    cli_recipes = os.path.join(tmp, "cli-recipes.json")
    cli_report = os.path.join(tmp, "cli-report.json")
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "mcp_probe_params.py"),
                          "--fixtures", str(FIXTURES), "--recipes", cli_recipes, "--report", cli_report],
                         cwd=str(ROOT), capture_output=True, text=True)
    ok(run.returncode == 0 and run.stdout.startswith("golden: 14/14 right argument names (100%)"),
       "the acceptance command passes offline: " + run.stdout.strip().split("; recipes:")[0])
    ok("renames: logCategory,baseClass,assetPath,dataTable found" in run.stdout and "read-only calls: 11/11" in run.stdout,
       "the acceptance command reports renames and safe calls")
    saved = json.loads(Path(cli_report).read_text(encoding="utf-8"))
    ok(saved["report"]["missing_renames"] == [] and saved["report"]["ratio"] == 1.0,
       "the saved report agrees with the printed verdict")
    strict = subprocess.run([sys.executable, str(ROOT / "tools" / "mcp_probe_params.py"),
                             "--fixtures", str(FIXTURES), "--recipes", os.path.join(tmp, "strict.json"),
                             "--min-score", "1.01"], cwd=str(ROOT), capture_output=True, text=True)
    ok(strict.returncode == 1, "a score below the requested threshold fails instead of claiming success")
print("mcp_probe_params tests OK")
