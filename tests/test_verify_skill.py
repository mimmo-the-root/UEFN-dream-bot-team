"""T-816: the verify skill really runs the kit from a fresh clone and can fail."""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILL = os.path.join(ROOT, "user-level-skills", "verify")


def test_skill_names_the_command():
    with open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    assert "name: verify" in text, "frontmatter name"
    for needle in ("git clone", "verify_kit.py", "--with-changes", "must fail"):
        assert needle in text, "SKILL.md lacks " + needle


def test_fresh_clone_run_passes_and_its_negative_case_fails():
    run = subprocess.run([sys.executable, os.path.join(SKILL, "verify_kit.py"), "--source", ROOT, "--with-changes"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=170,
                         stdin=subprocess.DEVNULL)
    out = run.stdout + run.stderr
    assert run.returncode == 0, out[-3000:]
    for needle in ("PASS clone", "PASS install", "PASS pages", "PASS shipped numbers", "PASS forged write is refused",
                   "PASS zeroed numbers are caught", "VERIFY OK"):
        assert needle in out, "missing %r in:\n%s" % (needle, out[-3000:])


if __name__ == "__main__":
    bad = 0
    for test in (test_skill_names_the_command, test_fresh_clone_run_passes_and_its_negative_case_fails):
        try:
            test()
            print("  PASS %s" % test.__name__)
        except (AssertionError, OSError) as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    sys.exit(1 if bad else 0)
