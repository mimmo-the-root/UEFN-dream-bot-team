#!/usr/bin/env python3
"""The skills trace passes, and a row naming a missing skill fails."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_skills_trace


class SkillsTraceTests(unittest.TestCase):
    def test_repo_trace_is_clean(self):
        self.assertEqual(check_skills_trace.check(ROOT), [])

    def test_missing_skill_fails(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "docs").mkdir()
            head = "| Analysis | Source | Item | Decision | Carrier | Reason |\n|---|---|---|---|---|---|\n"
            rows = "".join("| %s | S | i | not-taken | - | r |\n" % a for a in ("analisi2", "analisi3", "analisi4", "analisi5"))
            (tmp / "docs" / "SKILLS-TRACE.md").write_text(head + rows + "| analisi2 | S | i | taken | skill:nope | r |\n", encoding="utf-8")
            errs = check_skills_trace.check(tmp)
            self.assertTrue(any("nope" in e for e in errs))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
