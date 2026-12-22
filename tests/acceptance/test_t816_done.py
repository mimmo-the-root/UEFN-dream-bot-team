"""Acceptance tests of done for T-816, written before the code (rule: docs/PACKAGE-TEMPLATE.md, "Risky packages").
A worker never edits this folder to make a test pass: a wrong acceptance test is the planner's to change."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def rd(*parts):
    path = os.path.join(ROOT, *parts)
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_verify_skill_is_there():
    assert "name: verify" in rd("user-level-skills", "verify", "SKILL.md")


def test_rule_is_in_the_package_template():
    text = rd("docs", "PACKAGE-TEMPLATE.md")
    for needle in ("## Risky packages", "tests/acceptance/", "written FIRST", "shown failing"):
        assert needle in text, "package template lacks " + needle


def test_rule_is_in_the_manual():
    text = rd("docs", "manual", "daily-work.md")
    for needle in ("tests/acceptance/", "before the code"):
        assert needle in text, "manual lacks " + needle


def test_the_suite_runs_the_acceptance_folder():
    assert '"tests", "acceptance", "test_*.py"' in rd("tests", "run_all.py")


def test_migration_and_fallback_tests_are_there():
    for name in ("test_mcp_name_differential.py", "test_fallback_property.py"):
        assert rd("tests", name), "tests/%s is missing" % name


if __name__ == "__main__":
    bad = 0
    for name, test in sorted(globals().items()):
        if name.startswith("test_") and callable(test):
            try:
                test()
                print("  PASS %s" % name)
            except AssertionError as e:
                bad += 1
                print("  FAIL %s: %s" % (name, e))
    sys.exit(1 if bad else 0)
