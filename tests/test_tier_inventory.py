#!/usr/bin/env python3
"""T-139: tiers are regenerated from SKILL.md files and agents, and new ones cannot be silent."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"


def run(script, root):
    return subprocess.run(
        [sys.executable, str(TOOLS / script), "--root", str(root)],
        cwd=ROOT, capture_output=True, text=True,
    )


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class TierInventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        write(self.root / "user-level-skills" / "alpha" / "SKILL.md",
              "---\ndescription: Small read-only checklist for UEFN\n---\n")
        write(self.root / "user-level-skills" / "genre" / "beta" / "SKILL.md",
              "---\ndescription: Style guide for a genre\n---\n")
        write(self.root / "user-level-agents" / "worker.md", "# worker\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_regeneration_computes_coverage_from_filesystem(self):
        result = run("tier_inventory.py", self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        tiers = json.loads((self.root / "data" / "tiers.json").read_text(encoding="utf-8"))
        coverage = tiers["coverage"]
        self.assertEqual(coverage["skills_total"], 2)
        self.assertEqual(coverage["skills_unique"], 2)
        self.assertEqual(coverage["agents_total"], 1)
        self.assertEqual(coverage["total_items"], 3)
        self.assertEqual(coverage["total_covered"], 3)
        self.assertEqual(coverage["percentage"], 100)
        self.assertEqual(tiers["tiers"]["skills"]["genre"], "T1")
        check = run("check_tiers.py", self.root)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("3/3", check.stdout)

    def test_new_skill_without_tier_fails_check(self):
        result = run("tier_inventory.py", self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        write(self.root / "user-level-skills" / "new-skill" / "SKILL.md",
              "---\ndescription: Creates a widget\n---\n")
        check = run("check_tiers.py", self.root)
        self.assertNotEqual(check.returncode, 0)
        self.assertIn("Skill 'new-skill' missing from tiers.json", check.stdout)
        regenerated = run("tier_inventory.py", self.root)
        self.assertEqual(regenerated.returncode, 0, regenerated.stdout + regenerated.stderr)
        after = run("check_tiers.py", self.root)
        self.assertEqual(after.returncode, 0, after.stdout + after.stderr)
        tiers = json.loads((self.root / "data" / "tiers.json").read_text(encoding="utf-8"))
        self.assertEqual(tiers["coverage"]["skills_total"], 3)
        self.assertEqual(tiers["coverage"]["total_items"], 4)
        self.assertIn("new-skill", tiers["tiers"]["skills"])

    def test_existing_tiers_are_preserved(self):
        write(self.root / "data" / "tiers.json", json.dumps({
            "tiers": {"skills": {"alpha": "T3"}, "agents": {"worker": "T1"}},
        }))
        result = run("tier_inventory.py", self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        tiers = json.loads((self.root / "data" / "tiers.json").read_text(encoding="utf-8"))
        self.assertEqual(tiers["tiers"]["skills"]["alpha"], "T3")
        self.assertEqual(tiers["tiers"]["agents"]["worker"], "T1")


if __name__ == "__main__":
    unittest.main()
