#!/usr/bin/env python3
"""T-703: MCP battery arguments come from the live inputSchema (fixture copy in tests/data), not from {}.

One class per change. Run: python tests/test_mcp_args_t703.py
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_mcp_battery_manifests as B  # noqa: E402
import mcp_battery as Battery  # noqa: E402
import mcp_probe_params as P  # noqa: E402

LIVE = ROOT / "tests" / "data" / "mcp_editor_tools.json"


def build_to_tmp():
    tmp = tempfile.TemporaryDirectory()
    out = Path(tmp.name)
    B.build(out=out, live_path=LIVE)
    rows = []
    for wave in range(1, 5):
        rows.extend(json.loads((out / ("wave-%d.json" % wave)).read_text(encoding="utf-8"))["tests"])
    return tmp, rows


class Change1SchemaArgs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.rows = build_to_tmp()
        cls.by_tool = {row["tool"]: row for row in cls.rows}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_c1_required_scalar_args_built_from_input_schema(self):
        row = self.by_tool["EditorToolset/GetDependencies"]
        self.assertEqual(row["arguments_source"], "inputSchema")
        self.assertIn("assetPath", row["arguments"])
        self.assertTrue(isinstance(row["arguments"]["assetPath"], str) and row["arguments"]["assetPath"])
        self.assertEqual(row["args"], row["arguments"])

    def test_c1_no_required_scalar_tool_keeps_empty_args(self):
        row = self.by_tool["EditorToolset/GetCurrentLevel"]
        self.assertEqual(row["arguments"], {})
        self.assertEqual(row["arguments_source"], "inputSchema")

    def test_c1_golden_args_still_come_from_the_golden_file(self):
        golden = json.loads((ROOT / "data" / "mcp-golden.json").read_text(encoding="utf-8"))["recipes"]
        sources = {row["arguments_source"] for row in self.rows if row["arguments_source"] == "data/mcp-golden.json"}
        self.assertEqual(sources, {"data/mcp-golden.json"})
        self.assertTrue(golden)

    def test_c1_nothing_left_with_the_old_no_schema_source(self):
        live = json.loads(LIVE.read_text(encoding="utf-8"))
        live_keys = {B.short_key(tool["name"]) for tool in live}
        old = [row["tool"] for row in self.rows
               if row["arguments_source"].startswith("none:") and row["tool"] in live_keys]
        self.assertEqual(old[:5], [])


REF = {"type": "object", "title": "/Script/Engine.MaterialInterface",
       "properties": {"refPath": {"type": "string"}}, "required": ["refPath"]}


class Change2ObjectsAndFixtures(unittest.TestCase):
    def test_c2_arg_specs_keeps_nested_properties_and_required_recursively(self):
        schema = {"type": "object", "required": ["outer"], "properties": {
            "outer": {"type": "object", "required": ["inner"], "properties": {
                "inner": {"type": "object", "required": ["leaf"], "properties": {"leaf": {"type": "integer"}}},
                "other": {"type": "string"}}}}}
        specs = P.arg_specs(schema)
        outer = specs["outer"]
        self.assertEqual(sorted(outer["properties"]), ["inner", "other"])
        self.assertTrue(outer["properties"]["inner"]["required"])
        self.assertFalse(outer["properties"]["other"]["required"])
        self.assertEqual(outer["properties"]["inner"]["properties"]["leaf"]["type"], "integer")

    def test_c2_reference_object_gets_refpath_from_safe_by_arg(self):
        specs = P.arg_specs({"type": "object", "required": ["material"], "properties": {"material": REF}})
        args, sources = P.build_call("X/GetThing", specs, {"by_arg": {"material": "/Engine/Mat.Mat"}})
        self.assertEqual(args, {"material": {"refPath": "/Engine/Mat.Mat"}})
        self.assertNotEqual(sources["material"], P.NEEDS_FIXTURE)

    def test_c2_reference_object_without_a_known_path_is_needs_fixture_not_empty_object(self):
        specs = P.arg_specs({"type": "object", "required": ["material"], "properties": {"material": REF}})
        args, sources = P.build_call("X/GetThing", specs, {"by_arg": {}})
        self.assertEqual(sources["material"], P.NEEDS_FIXTURE)
        self.assertNotEqual(args["material"], {})

    def test_c2_registry_map_supplies_the_path(self):
        specs = P.arg_specs({"type": "object", "required": ["material"], "properties": {"material": REF}})
        safe = P.merge_registry({"by_arg": {}}, {"material": "/Game/Real/M.M"})
        args, _ = P.build_call("X/GetThing", specs, safe)
        self.assertEqual(args["material"], {"refPath": "/Game/Real/M.M"})

    def test_c2_registry_is_filled_from_the_live_fixtures_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "fixtures.json"
            source.write_text(json.dumps({"made": [
                {"fixture": "actor", "tool": "A.B.GetLabel", "args": {"actor": {"refPath": "/G/lvl:PersistentLevel.A1"}}},
                {"fixture": "mat", "tool": "A.B.CreateMaterial", "args": {"folderPath": "/G/lab/_T/", "assetName": "M"}}]}),
                encoding="utf-8")
            registry = P.registry_from_fixtures(source)
        self.assertEqual(registry["actor"], "/G/lvl:PersistentLevel.A1")
        self.assertEqual(registry["folderPath"], "/G/lab/_T/")

    def test_c2_asset_path_string_without_a_value_is_needs_fixture_but_folder_keeps_game(self):
        specs = P.arg_specs({"type": "object", "required": ["oldAssetPath", "folderPath"],
                             "properties": {"oldAssetPath": {"type": "string"}, "folderPath": {"type": "string"}}})
        args, sources = P.build_call("X/Diff", specs, {"by_arg": {}})
        self.assertEqual(sources["oldAssetPath"], P.NEEDS_FIXTURE)
        self.assertEqual(args["folderPath"], "/Game")

    def test_c2_builder_marks_rows_and_runner_does_not_send_them(self):
        tmp, rows = build_to_tmp()
        self.addCleanup(tmp.cleanup)
        marked = [row for row in rows if row.get("needs_fixture")]
        self.assertTrue(marked, "reference-object tools must be marked NEEDS_FIXTURE")
        row = next(r for r in marked if r["tool"] == "EditorToolset/GetActorBounds")
        self.assertEqual(row["status"], "NEEDS_FIXTURE")
        self.assertEqual(row["needs_fixture"], ["actor"])
        sent = []
        test = {"id": "x", "toolset": "EditorToolset.ActorToolset", "tool": "GetActorBounds", "tool_key": "k",
                "recipe": "k", "args": row["arguments"], "writes": False, "needs_fixture": row["needs_fixture"]}
        result = Battery.run_one(test, lambda *a: sent.append(a) or {"r": "ok"})
        self.assertEqual(sent, [])
        self.assertEqual(result["status"], "skipped")
        self.assertIn("NEEDS_FIXTURE", result["why"])
        loaded = Battery.load_manifest(Path(tmp.name) / "wave-2.json")
        self.assertTrue(any(t.get("needs_fixture") for t in loaded))


if __name__ == "__main__":
    unittest.main()
