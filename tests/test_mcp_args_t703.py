#!/usr/bin/env python3
"""T-703: MCP battery arguments come from the live inputSchema (fixture copy in tests/data), not from {}.

One class per change. Run: python tests/test_mcp_args_t703.py
"""
import importlib
import json
import os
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


def colliding_keys():
    seen = {}
    for tool in json.loads(LIVE.read_text(encoding="utf-8")):
        seen.setdefault(B.short_key(tool["name"]), []).append(tool["name"])
    return {key for key, names in seen.items() if len(names) > 1}


def build_to_tmp():
    # T-897: the real test results live only on the maintainer's PC, so a clean checkout (GitHub) has nothing to build from
    if not (ROOT / "plan" / "telemetry" / "mcp-battery-2026-11-26" / "_index.json").is_file():
        raise unittest.SkipTest("private test results are not in the repo")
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
        cls.colliding = colliding_keys()
        cls.by_tool = {row["alias"]: row for row in cls.rows if row["alias"] not in cls.colliding}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_c1_required_scalar_args_built_from_input_schema(self):
        # 1.124.74 (MCP-1B): tools that have a recipe take its recorded arguments; the schema is the source only for the tools without one.
        # InsightsToolset/CanCapture has no recipe: its required argument comes from the live inputSchema.
        row = self.by_tool["InsightsToolset/CanCapture"]
        self.assertEqual(row["arguments_source"], "inputSchema")
        schema = next(t for t in json.loads(LIVE.read_text(encoding="utf-8")) if t["name"] == row["tool"])["inputSchema"]
        self.assertTrue(schema.get("required"))
        self.assertEqual(set(schema["required"]) - set(row["arguments"]), set())
        self.assertEqual(row["args"], row["arguments"])
        # every schema-sourced row carries all the arguments the schema requires
        for r in self.rows:
            if r["alias"] in self.colliding or r["arguments_source"] != "inputSchema":
                continue
            sch = next(t for t in json.loads(LIVE.read_text(encoding="utf-8")) if t["name"] == r["tool"])["inputSchema"]
            self.assertEqual(set(sch.get("required") or []) - set(r["arguments"]), set(), r["tool"])
        # a tool WITH a recipe keeps naming its source
        self.assertTrue(self.by_tool["EditorToolset/GetDependencies"]["arguments_source"].startswith("recipes.json"))

    def test_c1_no_required_scalar_tool_keeps_empty_args(self):
        row = self.by_tool["FortGameplayToolset/GetLocalPlayerState"]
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
               if row["arguments_source"].startswith("none:") and row["alias"] in live_keys]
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
        # 1.124.74: a recipe records "{actor}" (a placeholder the fixture registry fills), never a made-up actor path
        recorded = next(r for r in rows if r["alias"] == "EditorToolset/GetActorBounds")
        self.assertEqual(recorded["arguments"], {"actor": {"refPath": "{actor}"}})
        row = next(r for r in marked if r["tool"] == "EditorToolset.DataTableToolset.ListRows")
        self.assertEqual(row["status"], "NEEDS_FIXTURE")
        self.assertEqual(row["needs_fixture"], ["dataTable"])
        sent = []
        test = {"id": "x", "toolset": "EditorToolset.DataTableToolset", "tool": "ListRows", "tool_key": "k",
                "recipe": "k", "args": row["arguments"], "writes": False, "needs_fixture": row["needs_fixture"]}
        result = Battery.run_one(test, lambda *a: sent.append(a) or {"r": "ok"})
        self.assertEqual(sent, [])
        self.assertEqual(result["status"], "skipped")
        self.assertIn("NEEDS_FIXTURE", result["why"])
        loaded = Battery.load_manifest(Path(tmp.name) / "wave-2.json")
        self.assertTrue(any(t.get("needs_fixture") for t in loaded))


class Change3RecipeRenames(unittest.TestCase):
    PROPS = {"logCategory": {}, "verbosity": {}, "materialOrFunction": {}, "widgetBlueprint": {}}

    def test_c3_old_name_maps_to_the_live_camel_case_name(self):
        args, renamed, unknown = B.rename_args({"category": "LogTemp", "verbosity": "Log"}, self.PROPS)
        self.assertEqual(args, {"logCategory": "LogTemp", "verbosity": "Log"})
        self.assertEqual(renamed, {"category": "logCategory"})
        self.assertEqual(unknown, [])

    def test_c3_snake_case_maps_to_camel_case(self):
        args, renamed, _ = B.rename_args({"material_or_function": "/G/M.M"}, self.PROPS)
        self.assertEqual(args, {"materialOrFunction": "/G/M.M"})
        self.assertEqual(renamed, {"material_or_function": "materialOrFunction"})

    def test_c3_unknown_and_ambiguous_names_are_kept_and_reported(self):
        args, renamed, unknown = B.rename_args({"outConfiguration": 1, "x": 2}, {"widgetBlueprint": {}, "xA": {}, "xB": {}})
        self.assertEqual(args, {"outConfiguration": 1, "x": 2})
        self.assertEqual(renamed, {})
        self.assertEqual(unknown, ["outConfiguration", "x"])

    def test_c3_names_already_live_are_untouched(self):
        args, renamed, unknown = B.rename_args({"logCategory": "LogTemp"}, self.PROPS)
        self.assertEqual((args, renamed, unknown), ({"logCategory": "LogTemp"}, {}, []))

    def test_c3_set_verbosity_row_uses_log_category(self):
        tmp, rows = build_to_tmp()
        self.addCleanup(tmp.cleanup)
        row = next(r for r in rows if r["alias"] == "ConsoleToolset/SetVerbosity")
        self.assertEqual(row["arguments"], {"logCategory": "LogTemp", "verbosity": "Log"})
        self.assertEqual(row["args"], row["arguments"])
        self.assertEqual(row["renamed_args"], {"category": "logCategory"})
        self.assertIn("renamed", row["arguments_source"])

    def test_c3_golden_arguments_are_never_renamed(self):
        tmp, rows = build_to_tmp()
        self.addCleanup(tmp.cleanup)
        golden = {r["recipe"].rsplit("/", 1)[-1]: r["args"] for r in
                  json.loads((ROOT / "data" / "mcp-golden.json").read_text(encoding="utf-8"))["recipes"]}
        for row in rows:
            if row["arguments_source"] == "data/mcp-golden.json":
                self.assertNotIn("renamed_args", row)
        self.assertTrue(golden)


class Change4LiveKeys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = json.loads(LIVE.read_text(encoding="utf-8"))
        cls.live_names = [tool["name"] for tool in cls.live]
        cls.classes = json.loads((ROOT / "data" / "mcp-tool-class.json").read_text(encoding="utf-8"))
        cls.known = set(json.loads((ROOT / "project-template" / "Claude" / "hooks" / "mcp-known-tools.json")
                                   .read_text(encoding="utf-8"))["tools"])
        cls.tmp, cls.rows = build_to_tmp()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_c4_class_file_gains_44_new_and_loses_12_removed_only(self):
        keys = {B.short_key(name) for name in self.live_names}
        d = self.classes
        self.assertEqual(set(d["tools"]), keys)
        self.assertEqual(len(d["live_added"]), 44)
        self.assertEqual(len(d["live_removed"]), 12)
        self.assertEqual(set(d["live_added"]), keys - self.known)
        self.assertEqual(set(d["live_removed"]), self.known - keys)
        self.assertEqual(d["count"], 839)
        self.assertEqual(d["classes"], {"read": 377, "scratch": 82, "write": 335, "dangerous": 45})

    def test_c4_old_classes_are_unchanged_and_follow_the_rules(self):
        import mcp_tool_class as C
        for key in self.known & set(self.classes["tools"]):
            self.assertEqual(self.classes["tools"][key], C.classify(key), key)
        self.assertEqual(C.classify("ValkyrieEditor/CheckIn"), "dangerous")
        self.assertEqual(self.classes["tools"]["ValkyrieEditor/CheckIn"], "dangerous")

    def test_c4_class_check_passes_with_the_new_keys(self):
        import mcp_tool_class as C
        errors, _ = C.check()
        self.assertEqual(errors, [])

    def test_c4_class_proposal_is_keyed_by_the_full_live_name(self):
        import mcp_tool_class as C
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "live.json"
            data = C.build_live(LIVE, out, ROOT / "data" / "mcp-tool-class.json")
        self.assertEqual(sorted(data["tools"]), sorted(self.live_names))
        self.assertEqual(data["count"], 858)
        self.assertEqual(len(data["collisions"]), 11)
        self.assertEqual(sum(len(v) for v in data["collisions"].values()), 30)
        self.assertEqual(data["tools"]["EditorToolset.ActorToolset.Diff"], "read")

    def test_c4_one_row_per_live_tool_keyed_by_the_full_dotted_name(self):
        self.assertEqual(sorted(row["tool"] for row in self.rows), sorted(self.live_names))
        self.assertEqual(len(self.rows), 858)
        self.assertEqual({row["alias"] for row in self.rows}, set(self.classes["tools"]))

    def test_c4_colliding_tools_have_separate_rows_with_their_own_arguments(self):
        by_name = {row["tool"]: row for row in self.rows}
        schemas = {tool["name"]: tool["inputSchema"] for tool in self.live}
        diffs = [name for name in self.live_names if B.short_key(name) == "EditorToolset/Diff"]
        self.assertGreaterEqual(len(diffs), 3)
        for name in diffs:
            row = by_name[name]
            self.assertEqual(row["alias"], "EditorToolset/Diff")
            self.assertEqual(row["toolset"], name.rsplit(".", 1)[0])
            self.assertEqual(set(row["arguments"]), set(schemas[name].get("required") or []), name)
        self.assertGreater(len({tuple(sorted(by_name[n]["arguments"])) for n in diffs}), 1)

    def test_c4_input_schema_rows_carry_exactly_the_required_arguments(self):
        schemas = {tool["name"]: tool["inputSchema"] for tool in self.live}
        checked = 0
        for row in self.rows:
            if row["arguments_source"] == "inputSchema":
                checked += 1
                self.assertEqual(set(row["arguments"]), set(schemas[row["tool"]].get("required") or []), row["tool"])
        self.assertGreater(checked, 400)

    def test_c4_runner_splits_the_dotted_name_into_toolset_and_tool(self):
        loaded = {t["tool_key"]: t for w in range(1, 5)
                  for t in Battery.load_manifest(Path(self.tmp.name) / ("wave-%d.json" % w))}
        test = loaded["EditorToolset.AssetToolset/GetDependencies"]
        self.assertEqual((test["toolset"], test["tool"]), ("EditorToolset.AssetToolset", "GetDependencies"))
        self.assertEqual(len(loaded), 858)


HOOKS = ROOT / "project-template" / "Claude" / "hooks"


def load_guard(**env):
    """Fresh copy of the lab guard with the given environment (same way tests/test_mcp_lab.py does it)."""
    if str(HOOKS) not in sys.path:
        sys.path.insert(0, str(HOOKS))
    for name in ("LAB_AGGRESSIVE", "LAB_ROOT", "LAB_LEVEL", "LAB_SESSION"):
        os.environ.pop(name, None)
    os.environ.update(env)
    sys.modules.pop("mcp_lab", None)
    return importlib.import_module("mcp_lab")


class Change5GuardReadOnly(unittest.TestCase):
    AS = "EditorToolset.AssetToolset"

    @classmethod
    def setUpClass(cls):
        cls.guard = load_guard(LAB_ROOT="/root_example_pillars")

    @classmethod
    def tearDownClass(cls):
        for name in ("LAB_AGGRESSIVE", "LAB_ROOT", "LAB_LEVEL", "LAB_SESSION"):
            os.environ.pop(name, None)
        sys.modules.pop("mcp_lab", None)

    def test_c5_exists_on_a_game_path_is_a_read_not_a_refused_write(self):
        self.assertEqual(self.guard.refusal(self.AS, "Exists", {"assetPath": "/Game/Real/A.A"}), "")

    def test_c5_other_unlisted_read_verbs_with_real_paths_pass(self):
        for tool, ts in (("TraceWorld", "EditorToolset.LevelToolset"), ("Grep", "VerseToolset.VerseToolset"),
                         ("SampleGradient", "EditorToolset.CurveAtlasToolset"), ("CanCapture", "InsightsToolset.TimingProfilerToolset")):
            self.assertEqual(self.guard.refusal(ts, tool, {"p": "/Game/Real/A.A"}), "", tool)

    def test_c5_a_real_write_on_the_same_path_is_still_refused(self):
        self.assertIn("outside the sandbox", self.guard.refusal(self.AS, "Duplicate", {"path": "/Game/Real/A.A"}))
        self.assertIn("outside the sandbox", self.guard.refusal(self.AS, "AddUserAssetTags", {"assetPath": "/Game/Real/A.A"}))

    def test_c5_a_name_that_starts_like_a_read_but_also_writes_is_still_a_write(self):
        self.assertIn("outside the sandbox", self.guard.refusal(self.AS, "ExistsAndCreate", {"path": "/Game/Real/A.A"}))
        self.assertIn("outside the sandbox", self.guard.refusal(self.AS, "TraceAndSet", {"path": "/Game/Real/A.A"}))

    def test_c5_explicit_read_only_hint_false_still_wins(self):
        self.guard._tools[self.AS + "/Exists"] = {"annotations": {"readOnlyHint": False}}
        try:
            self.assertIn("outside the sandbox", self.guard.refusal(self.AS, "Exists", {"assetPath": "/Game/Real/A.A"}))
        finally:
            self.guard._tools.pop(self.AS + "/Exists", None)

    def test_c5_lab_mode_reads_a_catalog_path_too(self):
        guard = load_guard(LAB_AGGRESSIVE="1", LAB_ROOT="/lab_mcp")
        guard._checked = True
        self.assertEqual(guard.refusal(self.AS, "Exists", {"assetPath": "/Game/Real/A.A"}), "")
        self.assertIn("outside /lab_mcp", guard.refusal(self.AS, "Delete", {"path": "/Game/Real/A.A"}))
        self.__class__.guard = load_guard(LAB_ROOT="/root_example_pillars")

    def test_c5_guard_reads_every_read_class_tool_and_adds_no_write_tool(self):
        live = json.loads((ROOT / "data" / "mcp-tool-class.live.json").read_text(encoding="utf-8"))["tools"]
        td = self.guard.td
        missed, widened = [], []
        for name, kind in live.items():
            ts, tool = name.rsplit(".", 1)
            guard_read = self.guard._is_read(ts, tool)
            if kind == "read" and not guard_read:
                missed.append(name)
            if kind in ("write", "dangerous") and guard_read and td.access(tool) != "read":
                widened.append(name)
        self.assertEqual(widened, [], "a write or dangerous tool became read-only for the guard")
        self.assertEqual(missed, [], "read tools the guard still treats as writes")


class Change6Regenerate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.rows = build_to_tmp()
        cls.live = {tool["name"]: tool for tool in json.loads(LIVE.read_text(encoding="utf-8"))}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_c6_committed_waves_and_readme_equal_a_fresh_build(self):
        for name in ("wave-1.json", "wave-2.json", "wave-3.json", "wave-4.json", "README.md"):
            fresh = (Path(self.tmp.name) / name).read_text(encoding="utf-8")
            committed = (ROOT / "data" / "mcp-battery" / name).read_text(encoding="utf-8")
            self.assertEqual(fresh.splitlines(), committed.splitlines(), name)

    def test_c6_counts_per_wave_add_up(self):
        counts = B.wave_counts(self.rows)
        self.assertEqual(sorted(counts), [1, 2, 3, 4])
        for wave, count in counts.items():
            in_wave = [row for row in self.rows if row["id"].startswith("w%d-" % wave)]
            self.assertEqual(count["total"], len(in_wave))
            self.assertEqual(count["real_args"] + count["no_args_needed"] + count["needs_fixture"] + count["skipped"], len(in_wave))
        self.assertEqual(counts[4]["skipped"], counts[4]["total"])
        self.assertEqual(sum(c["total"] for c in counts.values()), 858)
        readme = (ROOT / "data" / "mcp-battery" / "README.md").read_text(encoding="utf-8")
        self.assertIn("NEEDS_FIXTURE", readme)
        self.assertIn("real arguments", readme)

    def test_c6_validator_passes_on_the_committed_manifests(self):
        import validate_mcp_battery as V
        self.assertEqual(V.validate(ROOT), [])

    def test_c6_every_non_golden_row_matches_the_live_schema(self):
        bad = []
        for row in self.rows:
            if row["arguments_source"] == "data/mcp-golden.json":
                continue
            schema = self.live[row["tool"]]["inputSchema"]
            props, required = set(schema.get("properties") or {}), set(schema.get("required") or [])
            if not set(row["arguments"]) <= props or not required <= set(row["arguments"]):
                bad.append((row["tool"], sorted(set(row["arguments"]) - props), sorted(required - set(row["arguments"]))))
        self.assertEqual(bad, [])

    def test_c6_recorded_arguments_that_do_not_fit_the_live_schema_are_replaced(self):
        row = next(r for r in self.rows if r["tool"] == "MVVMToolset.MVVMToolset.GetWidgetViewConfig")
        self.assertTrue(row["arguments_source"].startswith("inputSchema"))
        self.assertEqual(row["dropped_args"], ["outConfiguration"])
        keys = next(r for r in self.rows if r["tool"].endswith("SequencerKeyframingTools.get_keys"))
        self.assertNotIn("curve_table", keys["arguments"])
        self.assertIn("section", keys["arguments"])

    def test_c6_invented_probe_path_is_not_sent_as_a_real_data_table(self):
        rows = [r for r in self.rows if r["tool"].startswith("EditorToolset.DataTableToolset.") and "dataTable" in r["arguments"]]
        self.assertGreaterEqual(len(rows), 7)
        for row in rows:
            self.assertNotIn("DT_Probe", json.dumps(row["arguments"]), row["tool"])
            # either marked NEEDS_FIXTURE (nothing is sent) or a recorded placeholder like "{dt}" that the fixture registry fills
            ref = (row["arguments"]["dataTable"] or {}).get("refPath", "")
            self.assertTrue("dataTable" in (row.get("needs_fixture") or []) or (ref.startswith("{") and ref.endswith("}")), row["tool"])

    def test_c6_registry_path_beats_the_placeholder(self):
        safe = P.merge_registry({"by_arg": {"dataTable": {"refPath": "/Engine/DataTables/DT_Probe.DT_Probe"}},
                                 "placeholder_args": ["dataTable"]}, {"dataTable": "/Game/Real/DT.DT"})
        self.assertEqual(safe["by_arg"]["dataTable"], "/Game/Real/DT.DT")
        offline = P.merge_registry({"by_arg": {"dataTable": {"refPath": "/Engine/x.x"}, "name": "Cube"},
                                    "by_tool": {"T/Get": {"dataTable": {"refPath": "/Engine/x.x"}, "name": "Cube"}},
                                    "placeholder_args": ["dataTable"]}, {})
        self.assertEqual(offline["by_arg"], {"name": "Cube"})
        self.assertEqual(offline["by_tool"], {"T/Get": {"name": "Cube"}})

    def test_c6_no_required_reference_object_is_sent_as_an_empty_object(self):
        for row in self.rows:
            if row["arguments_source"] != "inputSchema":
                continue
            specs = P.arg_specs(self.live[row["tool"]]["inputSchema"])
            for name, value in row["arguments"].items():
                if P.is_ref(specs[name]):
                    self.assertIn("refPath", value, row["tool"])
                    if not value["refPath"]:
                        self.assertIn(name, row["needs_fixture"], row["tool"])


if __name__ == "__main__":
    unittest.main()
