#!/usr/bin/env python3
"""tests/test_mcp_battery_manifests.py - offline validator checks for the four battery waves."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate_mcp_battery as V  # noqa: E402


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2, sort_keys=True, ensure_ascii=False)
        handle.write("\n")


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "data" / "mcp-battery").mkdir(parents=True)
        for name in ("mcp-tool-class.json", "mcp-golden.json"):
            shutil.copyfile(ROOT / "data" / name, self.root / "data" / name)
        for wave in range(1, 5):
            shutil.copyfile(ROOT / "data" / "mcp-battery" / ("wave-%d.json" % wave),
                            self.root / "data" / "mcp-battery" / ("wave-%d.json" % wave))

    def wave(self, number):
        path = self.root / "data" / "mcp-battery" / ("wave-%d.json" % number)
        return json.loads(path.read_text(encoding="utf-8")), path

    def save(self, path, data):
        write_json(path, data)

    def problems(self):
        return V.validate(self.root)

    def test_valid_manifests_cover_every_tool_once(self):
        self.assertEqual(self.problems(), [])
        seen = []
        aliases = set()
        for number in range(1, 5):
            data, _ = self.wave(number)
            seen.extend(row["tool"] for row in data["tests"])
            aliases.update(row["alias"] for row in data["tests"])
        self.assertEqual(len(seen), 858)  # one row per live tool, keyed by the full dotted name
        self.assertEqual(len(set(seen)), 858)
        self.assertEqual(len(aliases), 839)  # every short key still has at least one row

    def test_duplicate_tool_fails(self):
        data, path = self.wave(2)
        other, _ = self.wave(1)
        data["tests"].append(dict(other["tests"][0]))
        self.save(path, data)
        self.assertTrue(any("is in two waves" in p for p in self.problems()))

    def test_write_tool_in_wave_2_fails(self):
        data, path = self.wave(2)
        writing, _ = self.wave(3)
        data["tests"].append(writing["tests"][0])
        self.save(path, data)
        self.assertTrue(any("is a write tool in wave 2" in p for p in self.problems()))

    def test_wave_3_without_all_steps_fails(self):
        data, path = self.wave(3)
        data["tests"][0]["steps"] = {"stage": "create fixture"}
        self.save(path, data)
        problems = self.problems()
        self.assertTrue(any("lacks the read_back step" in p for p in problems))
        self.assertTrue(any("lacks the cleanup step" in p for p in problems))

    def test_golden_tool_alteration_fails(self):
        data, path = self.wave(2)
        classes = json.loads((self.root / "data" / "mcp-tool-class.json").read_text(encoding="utf-8"))["tools"]
        golden = json.loads((self.root / "data" / "mcp-golden.json").read_text(encoding="utf-8"))["recipes"]
        resolve = V.resolver(classes)
        golden_tools = {resolve(recipe["recipe"]) for recipe in golden}
        row = next(row for row in data["tests"] if row["alias"] in golden_tools)
        row["arguments"] = {"changed": "by hand"}
        row["args"] = {"changed": "by hand"}
        self.save(path, data)
        self.assertTrue(any("golden set tool" in p and "altered arguments" in p for p in self.problems()))

    def test_tool_in_no_wave_fails(self):
        data, path = self.wave(4)
        counts = {}
        for number in range(1, 5):
            for row in self.wave(number)[0]["tests"]:
                counts[row["alias"]] = counts.get(row["alias"], 0) + 1
        index = max(i for i, row in enumerate(data["tests"]) if counts[row["alias"]] == 1)
        removed = data["tests"].pop(index)
        data["count"] = len(data["tests"])
        self.save(path, data)
        problems = self.problems()
        self.assertTrue(any("%s is in no wave" % removed["alias"] in p for p in problems))

    def test_missing_row_of_a_shared_key_is_reported_as_a_live_tool_without_row(self):
        (self.root / "tests" / "data").mkdir(parents=True)
        shutil.copyfile(ROOT / "tests" / "data" / "mcp_editor_tools.json",
                        self.root / "tests" / "data" / "mcp_editor_tools.json")
        counts = {}
        for number in range(1, 5):
            for row in self.wave(number)[0]["tests"]:
                counts[row["alias"]] = counts.get(row["alias"], 0) + 1
        found = None
        for number in range(1, 5):
            data, path = self.wave(number)
            for i, row in enumerate(data["tests"]):
                if counts[row["alias"]] > 1:
                    found = (data, path, data["tests"].pop(i))
                    break
            if found:
                break
        data, path, removed = found
        data["count"] = len(data["tests"])
        self.save(path, data)
        self.assertTrue(any("%s is a live tool with no row" % removed["tool"] in p for p in self.problems()))


if __name__ == "__main__":
    unittest.main()
