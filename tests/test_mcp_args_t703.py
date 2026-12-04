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


if __name__ == "__main__":
    unittest.main()
