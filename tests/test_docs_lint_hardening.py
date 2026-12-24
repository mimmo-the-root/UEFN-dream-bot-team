"""docs_lint hardening: bad status, T-row outside the Tasks table, a paragraph in the table and non-contiguous rows each give a clear failure; task_status reorders across gaps."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "project-template" / "Claude" / "hooks"))
import docs_lint as dl
import task_status as ts

BASE = """# Roadmap

## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |
|---|---|---|---|---|---|---|---|
| T-001 | first | To do | x | P1 | P0-R1 | feature | test |
| T-002 | second | Done | x | P1 | P0-R1 | feature | test |
"""


def lint_text(tmp, text):
    project = Path(tmp)
    docs = project / "Claude" / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "ROADMAP.md").write_text(text, encoding="utf-8")
    return dl.lint(str(project))


def test_bad_status_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = lint_text(tmp, BASE.replace("| To do |", "| Closed |"))
    assert any("status 'Closed'" in p and "must start with To do" in p for p in problems), problems


def test_row_outside_tasks_table_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = lint_text(tmp, BASE + "\n## Other\n\n| T-003 | stray | To do | x | P1 | P0-R1 | feature | test |\n")
    assert any("outside the Tasks table" in p for p in problems), problems


def test_paragraph_inside_table_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = lint_text(tmp, BASE.replace("| T-002", "A paragraph breaks the table.\n| T-002"))
    assert any("paragraph breaks the Tasks table" in p for p in problems), problems


def test_non_contiguous_rows_fail():
    with tempfile.TemporaryDirectory() as tmp:
        problems = lint_text(tmp, BASE.replace("| T-002", "\n| T-002"))
    assert any("not contiguous" in p for p in problems), problems


def test_row_with_missing_cells_fails():
    short = "| T-003 | third | To do | x | P1 | P0-R1 |\n"          # no Kind, no Source
    unclosed = "| T-003 | third | To do | x | P1 | P0-R1 | feature | test\n"
    for extra in (short, unclosed):
        with tempfile.TemporaryDirectory() as tmp:
            problems = lint_text(tmp, BASE + extra)
        assert any("line 9" in p and "missing cells" in p for p in problems), problems
    with tempfile.TemporaryDirectory() as tmp:   # an empty cell is not a missing cell
        problems = lint_text(tmp, BASE + "| T-003 | third | To do | x | P1 | P0-R1 | feature | |\n")
    assert not problems, problems


def test_reorder_rows_tolerates_a_gap():
    lines = ["| T-002 | b | Done | x | P1 | P0-R1 | feature | test |", "",
             "| T-001 | a | To do | x | P1 | P0-R1 | feature | test |"]
    ts._reorder_rows(lines)
    assert lines[0].startswith("| T-001") and lines[1] == "" and lines[2].startswith("| T-002"), lines


if __name__ == "__main__":
    tests = [test_bad_status_fails, test_row_outside_tasks_table_fails,
             test_paragraph_inside_table_fails, test_non_contiguous_rows_fail,
             test_reorder_rows_tolerates_a_gap, test_row_with_missing_cells_fails]
    bad = 0
    for test in tests:
        try:
            test()
            print("  PASS %s" % test.__name__)
        except AssertionError as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
