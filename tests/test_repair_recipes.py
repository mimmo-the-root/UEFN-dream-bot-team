#!/usr/bin/env python3
"""Tests for tools/repair_recipes.py (T-182). Every file lives in a temp dir."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import repair_recipes as R  # noqa: E402

RENAMES = [("actor_label", "actorLabel"), ("folderPath", "folder_path"), ("asset", "assetPath"),
           ("class_name", "className"), ("sequence", "sequenceName")]


def schema(props):
    return {"type": "object", "properties": {k: {"type": t} for k, t in props.items()}}


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        self.before, self.after, self.recipes = {}, {}, {}
        for i, (old, new) in enumerate(RENAMES):
            t = "Tools/T%d" % i
            self.before[t] = schema({old: "string", "keep": "string"})
            self.after[t] = schema({new: "string", "keep": "string"})
            self.recipes[t] = {"status": "proven", "args": {old: "x", "keep": "y"}}
        self.before["Tools/Hopeless"] = schema({"alpha": "string"})
        self.after["Tools/Hopeless"] = schema({"zzzqq": "integer"})
        self.recipes["Tools/Hopeless"] = {"status": "proven", "args": {"alpha": "a"}}
        self.recipes["Tools/Untouched"] = {"status": "proven", "args": {"a": 1}}
        self.diff = {"schema_changed": sorted(self.before), "renamed": [], "added": [], "removed": []}
        self.inbox = self.d / "inbox"

    def run_repair(self):
        return R.repair(self.recipes, self.before, self.after, self.diff, str(self.inbox), first_id=900)

    def test_five_renamed_repaired_and_queued_hopeless_marked(self):
        res = self.run_repair()
        self.assertEqual(sorted(res["repaired"]), ["Tools/T%d" % i for i in range(5)])
        self.assertEqual(res["not_working"], ["Tools/Hopeless"])
        files = sorted(os.listdir(self.inbox))
        self.assertEqual(len(files), 5)
        text = (self.inbox / files[0]).read_text(encoding="utf-8")
        self.assertIn("needs_mcp: yes", text)
        self.assertIn("worker: cod", text)
        self.assertIn("approved: yes", text)
        for i, (old, new) in enumerate(RENAMES):
            r = self.recipes["Tools/T%d" % i]
            self.assertEqual(r["args43"], {new: "x", "keep": "y"})
            self.assertEqual(r["status"], "replay")
        bad = self.recipes["Tools/Hopeless"]
        self.assertEqual(bad["status"], "avoid")
        self.assertTrue(bad["not_working"])
        self.assertEqual(self.recipes["Tools/Untouched"]["status"], "proven")

    def test_second_run_does_not_send_again(self):
        self.run_repair()
        n = len(os.listdir(self.inbox))
        res = self.run_repair()
        self.assertEqual(res["repaired"], [])
        self.assertEqual(len(os.listdir(self.inbox)), n)

    def test_queued_recipe_that_stays_broken_is_marked(self):
        self.run_repair()
        # live check failed: the recipe is back to broken against the same schema
        r = self.recipes["Tools/T0"]
        r["args43"] = {"wrong": "x"}
        res = self.run_repair()
        self.assertIn("Tools/T0", res["not_working"])
        self.assertTrue(r["not_working"])

    def test_retyped_argument_is_kept_and_noted(self):
        self.before["Tools/Ty"] = schema({"count": "string"})
        self.after["Tools/Ty"] = schema({"count": "integer"})
        self.recipes["Tools/Ty"] = {"status": "proven", "args": {"count": "3"}}
        self.diff["schema_changed"].append("Tools/Ty")
        res = self.run_repair()
        self.assertIn("Tools/Ty", res["repaired"])
        self.assertEqual(self.recipes["Tools/Ty"]["retyped"], {"count": "integer"})

    def test_renamed_tool_is_followed(self):
        self.before["Old/Tool"] = schema({"name": "string"})
        self.after["New/Tool"] = schema({"name": "string", "extra": "string"})
        self.recipes["Old/Tool"] = {"status": "proven", "args": {"name": "n"}}
        self.diff["renamed"] = [{"from": "Old/Tool", "to": "New/Tool"}]
        res = self.run_repair()
        self.assertIn("Old/Tool", res["repaired"])
        self.assertEqual(self.recipes["Old/Tool"]["tool43"], "New/Tool")

    def test_cli_dry_run_writes_nothing(self):
        for n, obj in (("b.json", self.before), ("a.json", self.after)):
            (self.d / n).write_text(json.dumps({"tools": [{"name": k, "inputSchema": v} for k, v in obj.items()]}), encoding="utf-8")
        (self.d / "r.json").write_text(json.dumps(self.recipes), encoding="utf-8")
        rc = R.cli(["--before", str(self.d / "b.json"), "--after", str(self.d / "a.json"), "--recipes", str(self.d / "r.json"),
                    "--inbox", str(self.inbox)])
        self.assertEqual(rc, 0)
        self.assertFalse(self.inbox.exists())
        rc = R.cli(["--before", str(self.d / "b.json"), "--after", str(self.d / "a.json"), "--recipes", str(self.d / "r.json"),
                    "--inbox", str(self.inbox), "--write"])
        self.assertEqual(len(os.listdir(self.inbox)), 5)
        saved = json.loads((self.d / "r.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["Tools/Hopeless"]["status"], "avoid")


if __name__ == "__main__":
    unittest.main()
