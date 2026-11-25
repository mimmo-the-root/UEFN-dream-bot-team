import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "mcp_recipe.py"
HOOK = ROOT / "project-template" / "Claude" / "hooks" / "mcp_recipe.py"
REAL_RECIPES = ROOT / "user-level-skills" / "mcp-tool-contracts" / "references" / "areas" / "recipes.json"
SKILL = ROOT / "user-level-skills" / "mcp-tool-contracts" / "SKILL.md"
QUESTIONS = [
    "how do I place a device in the level",
    "read the island settings",
    "find actors in the scene",
    "write a Verse file and build it",
    "create a widget blueprint",
    "set a material on an actor",
    "get the current level",
    "list event bindings between devices",
    "read editor log entries",
    "spawn an NPC in the map",
]
FIXTURE = {
    "ValkyrieToolset.DeviceToolset/PlaceDevice": {"args": {"x": 1}, "note": "Places a device in the level", "status": "proven", "writes": True},
    "ValkyrieToolset.DeviceToolset/GetDeviceProperties": {"args": {}, "note": "Reads settings", "status": "proven", "writes": False},
    "ValkyrieToolset.DeviceToolset/ListEventBindings": {"args": {}, "note": "Lists wiring between devices", "status": "tool-ok", "writes": False},
    "editor_toolset.toolsets.scene.SceneTools.find_actors": {"args": {}, "note": "Finds actors", "status": "proven", "writes": False},
    "editor_toolset.toolsets.scene.SceneTools.get_current_level": {"args": {}, "note": "Gets the current level", "status": "proven", "writes": False},
    "ValkyrieToolset.VerseToolset.WriteFile": {"args": {}, "note": "Writes a Verse file", "status": "proven", "writes": True},
    "ValkyrieToolset.VerseToolset.BuildAll": {"args": {}, "note": "Builds Verse code", "status": "proven", "writes": True},
    "UMGToolSet.UMGToolSet/CreateWidgetBlueprint": {"args": {}, "note": "Creates a widget blueprint", "status": "proven", "writes": True},
    "UMGToolSet.UMGToolSet/AddWidget": {"args": {}, "note": "Adds a widget", "status": "proven", "writes": True},
    "editor_toolset.toolsets.object.ObjectTools/set_properties": {"args": {}, "note": "Sets a material on an actor", "status": "proven", "writes": True},
    "EditorToolset.LogsToolset/GetLogEntries": {"args": {}, "note": "Reads editor log entries", "status": "proven", "writes": False},
    "ValkyrieFortniteToolset.CharacterToolset/SpawnNPC": {"args": {}, "note": "Spawns an NPC", "status": "tool-ok", "writes": True},
}


def run(script, command, args, recipes):
    cmd = [sys.executable, str(script), command, "--recipes", str(recipes)] + args
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.recipes = Path(self.tmp.name) / "recipes.json"
        self.recipes.write_text(json.dumps(FIXTURE, ensure_ascii=False), encoding="utf-8", newline="\n")

    def test_find_is_names_only_capped_and_short_for_ten_questions(self):
        for question in QUESTIONS:
            result = run(TOOL, "find", [question], self.recipes)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertLessEqual(len(lines), 10, question)
            for line in lines:
                self.assertIn(line, FIXTURE, question)

    def test_find_ranks_the_question_first(self):
        result = run(TOOL, "find", ["how do I place a device in the level"], self.recipes)
        self.assertEqual(result.stdout.splitlines()[0], "ValkyrieToolset.DeviceToolset/PlaceDevice")

    def test_show_is_a_description_and_schema_is_full(self):
        name = "ValkyrieToolset.VerseToolset.BuildAll"
        shown = run(TOOL, "show", [name], self.recipes)
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn(name, shown.stdout)
        self.assertIn("status: proven", shown.stdout)
        self.assertNotIn('"args"', shown.stdout)
        schema = run(TOOL, "schema", [name], self.recipes)
        self.assertEqual(schema.returncode, 0, schema.stderr)
        self.assertEqual(json.loads(schema.stdout), FIXTURE[name])

    def test_unknown_name_fails_without_traceback(self):
        for command in ("show", "schema"):
            result = run(TOOL, command, ["no.such/Recipe"], self.recipes)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown recipe", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_hook_entry_point_uses_the_same_commands(self):
        env = dict(os.environ, KIT_REPO=str(ROOT))
        cmd = [sys.executable, str(HOOK), "find", "--recipes", str(self.recipes), "place a device"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ValkyrieToolset.DeviceToolset/PlaceDevice", result.stdout.splitlines())

    def test_skill_starts_from_find_and_never_loads_the_whole_catalog(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("mcp_recipe.py find", text)
        self.assertIn("never read `recipes.json` whole", text)

    def test_real_catalog_find_stays_short_for_ten_questions(self):
        for question in QUESTIONS:
            result = run(TOOL, "find", [question], REAL_RECIPES)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertLessEqual(len(lines), 10, question)
            self.assertTrue(lines, question)
            print("find %-42s -> %2d lines" % ('"' + question + '"', len(lines)))


if __name__ == "__main__":
    unittest.main()
