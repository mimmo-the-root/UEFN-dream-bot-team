#!/usr/bin/env python3
"""Tests for tools/mcp_discovery.py (T-181). Every file lives in a temp dir."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import mcp_discovery as M  # noqa: E402

OLD, NEW = "EditorToolset.EditorAppToolset/GetCurrentLevel", "EditorToolset/GetCurrentLevel"
SAME, CHANGED, GONE, ADDED = "VerseToolset/BuildAll", "SceneTools/find_actors", "OldTools/Gone", "NewTools/BrandNew"


def tool(name, props):
    return {"name": name, "inputSchema": {"type": "object", "properties": props}}


def catalog(rows):
    return {"tools": rows}


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        self.before = self.d / "before.json"
        self.after = self.d / "after.json"
        self.known = self.d / "known.json"
        self.names = self.d / "names.json"
        self.baseline = self.d / "telemetry" / "baseline.json"
        self.out = self.d / "telemetry"
        schema_a = {"type": "object", "properties": {"name": {"type": "string"}}}
        schema_b = {"properties": {"name": {"type": "string"}}, "type": "object"}
        schema_c = {"type": "object", "properties": {"path": {"type": "string"}}}
        self.before.write_text(json.dumps(catalog([
            tool(OLD, schema_a["properties"]), tool(SAME, {"a": {}}),
            tool(CHANGED, schema_a["properties"]), tool(GONE, {"x": {}})])), encoding="utf-8")
        raw_b = {"properties": schema_b["properties"], "type": "object"}
        self.after.write_text(json.dumps(catalog([
            tool(NEW, schema_a["properties"]), tool(SAME, {"a": {}}),
            tool(CHANGED, schema_c["properties"]), tool(ADDED, {"z": {}})])), encoding="utf-8")
        raw = raw_b  # key order differs on purpose; the hashes must agree
        self.assertTrue(M.normalize({"tools": [{"name": "X/Y", "inputSchema": raw}]})["X/Y"] == M.schema_hash(schema_a),
                        "schema hash ignores key order")
        self.known.write_text(json.dumps({"tools": {n: {"s": "ok"} for n in (OLD, SAME, CHANGED, GONE)}}), encoding="utf-8")
        self.names.write_text(json.dumps({"names": {OLD: NEW}}), encoding="utf-8")

    def diff(self, argv=None):
        cmd = [sys.executable, str(ROOT / "tools" / "mcp_discovery.py"),
               "--before", str(self.before), "--after", str(self.after),
               "--known", str(self.known), "--names", str(self.names)] + (argv or [])
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
        return json.loads(r.stdout)

    def test_exact_fixture_diff(self):
        self.assertEqual(self.diff(), {
            "added": [ADDED], "removed": [GONE],
            "renamed": [{"from": OLD, "to": NEW}], "schema_changed": [CHANGED]})

    def test_first_run_seeds_baseline_without_noise(self):
        result = M.run(json.loads(self.before.read_text(encoding="utf-8")), str(self.known),
                       str(self.baseline), str(self.out), "session_start", "42.00", "2026-11-25", str(self.names))
        self.assertTrue(result["first_run"])
        self.assertEqual((result["added"], result["removed"], result["renamed"], result["schema_changed"]),
                         ([], [], [], []))
        self.assertEqual(json.loads(self.baseline.read_text(encoding="utf-8"))["uefn_version"], "42.00")
        self.assertTrue((self.out / "mcp-diff-2026-11-25.json").is_file())

    def test_version_change_triggers_the_diff(self):
        M.run(json.loads(self.before.read_text(encoding="utf-8")), str(self.known),
              str(self.baseline), str(self.out), "session_start", "42.00", "2026-11-25", str(self.names))
        result = M.run(json.loads(self.after.read_text(encoding="utf-8")), str(self.known),
                       str(self.baseline), str(self.out), "manual", "43.00", "2026-11-26", str(self.names))
        self.assertEqual((result["trigger"], result["version_changed"]), ("version_change", True))
        self.assertEqual((result["added"], result["removed"], result["renamed"], result["schema_changed"]),
                         ([ADDED], [GONE], [{"from": OLD, "to": NEW}], [CHANGED]))
        saved = json.loads((self.out / "mcp-diff-2026-11-26.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, result)
        self.assertEqual(json.loads(self.baseline.read_text(encoding="utf-8"))["uefn_version"], "43.00")

    def test_session_start_runs_and_reports_no_change(self):
        live = json.loads(self.after.read_text(encoding="utf-8"))
        M.run(live, str(self.known), str(self.baseline), str(self.out), "manual", "43.00", "2026-11-25", str(self.names))
        result = M.run(live, str(self.known), str(self.baseline), str(self.out),
                       "session_start", "43.00", "2026-11-26", str(self.names))
        self.assertEqual((result["trigger"], result["tools"], result["added"]), ("session_start", 4, []))
        self.assertEqual((result["removed"], result["renamed"], result["schema_changed"]), ([], [], []))

    def test_empty_schemas_are_not_treated_as_a_rename(self):
        diff = M.compare({"OldTools/Gone": M.schema_hash({})},
                         {"NewTools/BrandNew": M.schema_hash({})}, set(), {})
        self.assertEqual(diff, {"added": ["NewTools/BrandNew"], "removed": ["OldTools/Gone"],
                                "renamed": [], "schema_changed": []})

    def test_output_has_no_personal_path(self):
        text = (self.out / "mcp-diff-2026-11-25.json").read_text(encoding="utf-8") if (self.out / "mcp-diff-2026-11-25.json").exists() else ""
        self.assertNotIn(str(Path.home()), text)
        self.assertNotIn(str(self.d), text)


if __name__ == "__main__":
    unittest.main()
