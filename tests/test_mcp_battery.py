#!/usr/bin/env python3
"""tests/test_mcp_battery.py - the battery runs from a fixture manifest in temp dirs only."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import mcp_battery as B  # noqa: E402
import mcp_cost_report as C  # noqa: E402

TOOL = ROOT / "tools" / "mcp_battery.py"
FIXTURES = ROOT / "tests" / "fixtures"
MANIFEST = FIXTURES / "mcp-battery-manifest.json"
RECIPES = FIXTURES / "mcp-battery-recipes.json"
RUNNER = FIXTURES / "mcp-battery-runner.py"
EXPECTED = "mcp_battery: 10 results (ok %d, rejected %d, no_answer %d, refused %d); recipes 6; ledger 10 rows; chars %d"


def fixture_call():
    spec = importlib.util.spec_from_file_location("fixture_runner", str(RUNNER))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.call


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.recipes = self.base / "recipes.json"
        shutil.copyfile(RECIPES, self.recipes)
        self.out = self.base / "results"
        self.ledger = self.base / "ledger.jsonl"

    def battery(self, scratch_level=False, track=False):
        call = fixture_call()
        seen = []

        def tracked(toolset, tool, args):
            seen.append((toolset, tool, args))
            return call(toolset, tool, args)

        summary = B.run(MANIFEST, self.out, recipes=self.recipes, ledger=self.ledger,
                        call=(tracked if track else call), scratch_level=scratch_level)
        return summary, seen

    def by_id(self):
        return {r["id"]: r for r in (json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.out.glob("*.json")))}

    def test_manifest_has_ten_tests_with_read_and_write_tools(self):
        tests = B.load_manifest(MANIFEST)
        self.assertEqual([t["id"] for t in tests], ["t%02d" % n for n in range(1, 11)])
        self.assertFalse(tests[0]["writes"])
        self.assertTrue(tests[9]["writes"])
        self.assertTrue(tests[6]["writes"])

    def test_ten_tests_produce_ten_results_and_matching_recipe_updates(self):
        summary, seen = self.battery(track=True)
        files = sorted(self.out.glob("*.json"))
        self.assertEqual(len(files), 10)
        rows = self.by_id()
        self.assertEqual(set(rows), {"t%02d" % n for n in range(1, 11)})
        for row in rows.values():
            self.assertIn(row["status"], B.STATUSES)
            self.assertIn("args_used", row)
            self.assertIn("answer_chars", row)
        self.assertEqual([rows[k]["status"] for k in ("t01", "t03", "t04", "t10")],
                         ["ok", "rejected", "no_answer", "rejected"])
        self.assertEqual(rows["t01"]["answer_chars"], 900)
        self.assertEqual(rows["t01"]["args_used"], {"path": "/a"})
        self.assertIn("scratch-level", rows["t10"]["why"])
        self.assertTrue(rows["t10"]["refused"])
        self.assertFalse(any(name == "WriteFile" for _, name, _ in seen))
        self.assertFalse(any(name == "StartSession" for _, name, _ in seen))
        self.assertEqual(summary["counts"], {"ok": 5, "rejected": 3, "no_answer": 2, "refused": 2})
        data = json.loads(self.recipes.read_text(encoding="utf-8"))
        self.assertEqual(summary["recipes_updated"], sorted(data))
        self.assertEqual(data["A.Editor/FindAssets"]["battery"]["ok"], 2)
        self.assertEqual(data["A.Editor/FindAssets"]["battery"]["answer_chars"], 2100)
        self.assertEqual(data["A.Editor/FindAssets"]["status"], "proven")
        self.assertEqual(data["C.Session/StartSession"]["battery"]["rejected"], 1)
        self.assertEqual(data["C.Session/StartSession"]["status"], "replay")
        self.assertEqual(data["W.Verse/WriteFile"]["status"], "replay")

    def test_ledger_feeds_the_cost_report(self):
        summary, _ = self.battery()
        result = C.analyze(C.load_rows(str(self.ledger)))
        self.assertEqual(result["calls"], 10)
        self.assertEqual(result["chars"], summary["chars"])
        self.assertEqual(len(result["tools"]), 6)
        self.assertIn("| chars | calls | rejected% | batchable runs |", C.render(result, "battery fixture"))

    def test_scratch_level_allows_the_write_tool(self):
        summary, seen = self.battery(scratch_level=True, track=True)
        rows = self.by_id()
        self.assertEqual(rows["t10"]["status"], "ok")
        self.assertFalse(rows["t10"]["refused"])
        self.assertTrue(any(name == "WriteFile" for _, name, _ in seen))
        self.assertEqual(summary["counts"]["refused"], 0)
        data = json.loads(self.recipes.read_text(encoding="utf-8"))
        self.assertEqual(data["W.Verse/WriteFile"]["status"], "proven")
        self.assertEqual(data["W.Verse/WriteFile"]["battery"]["ok"], 1)

    def test_cli_prints_the_acceptance_summary_without_mcp(self):
        cli_out, cli_recipes, cli_ledger = self.base / "cli-results", self.base / "cli-recipes.json", self.base / "cli-ledger.jsonl"
        shutil.copyfile(RECIPES, cli_recipes)
        cmd = [sys.executable, str(TOOL), "--manifest", str(MANIFEST), "--out", str(cli_out),
               "--recipes", str(cli_recipes), "--ledger", str(cli_ledger), "--runner", str(RUNNER)]
        run = subprocess.run(cmd, cwd=self.base, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.strip(), EXPECTED % (5, 3, 2, 2, 3050))
        self.assertEqual(len(list(cli_out.glob("*.json"))), 10)
        self.assertEqual(len(cli_ledger.read_text(encoding="utf-8").splitlines()), 10)

    def test_cli_scratch_level_runs_the_write_tool(self):
        cli_out, cli_recipes, cli_ledger = self.base / "scratch-results", self.base / "scratch-recipes.json", self.base / "scratch-ledger.jsonl"
        shutil.copyfile(RECIPES, cli_recipes)
        env = dict(os.environ, MCP_BATTERY_SCRATCH="1")
        cmd = [sys.executable, str(TOOL), "--manifest", str(MANIFEST), "--out", str(cli_out),
               "--recipes", str(cli_recipes), "--ledger", str(cli_ledger), "--runner", str(RUNNER)]
        run = subprocess.run(cmd, cwd=self.base, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.strip(), EXPECTED % (6, 2, 2, 0, 3130))
        self.assertEqual(json.loads((cli_out / "t10.json").read_text(encoding="utf-8"))["status"], "ok")


if __name__ == "__main__":
    unittest.main()
