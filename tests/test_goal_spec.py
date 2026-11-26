"""T-190 goal spec: docs/RELEASE-CONTRACT.md has the seven parts for each release R13..R18 and docs_lint flags a release with a missing part."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "project-template" / "Claude" / "hooks"))
import docs_lint as dl

PARTS = ["Outcome", "Metric", "Counter-metric", "Review unit", "Feedback sink", "Horizon", "Budget and escalation"]


def block(rel, skip=None):
    lines = ["### %s" % rel, ""]
    lines += ["- %s: something concrete%s" % (p, "; stall exit: stop after two equal failures" if p == "Horizon" else "") for p in PARTS if p != skip]
    return "\n".join(lines) + "\n"


def contract(*blocks):
    return "# Release contract\n\n## Goal spec per release\n\n" + "\n".join(blocks) + "\n## IN\n\nx\n"


def problems_for(text):
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "Claude" / "docs"
        docs.mkdir(parents=True)
        (docs / "RELEASE-CONTRACT.md").write_text(text, encoding="utf-8")
        return dl.lint(tmp)


def test_complete_release_passes():
    assert problems_for(contract(block("P0-R13"))) == []


def test_missing_part_is_flagged():
    p = problems_for(contract(block("P0-R14", skip="Counter-metric")))
    assert any("P0-R14" in x and "Counter-metric" in x for x in p), p


def test_stall_exit_required_in_horizon():
    text = contract(block("P0-R15").replace("Horizon: something concrete; stall exit: stop after two equal failures", "Horizon: 3 days"))
    p = problems_for(text)
    assert any("P0-R15" in x and "stall" in x.lower() for x in p), p


def test_no_goal_spec_section_is_ignored():
    assert problems_for("# Release contract\n\n## IN\n\nx\n") == []


def test_kit_contract_covers_r13_to_r18():
    text = (ROOT / "docs" / "RELEASE-CONTRACT.md").read_text(encoding="utf-8")
    for n in range(13, 19):
        assert "### P0-R%d" % n in text, n
    assert dl.contract_problems(text) == [], dl.contract_problems(text)
    assert "## Director's Cut" in text


if __name__ == "__main__":
    bad = 0
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        try:
            t()
            print("  PASS %s" % t.__name__)
        except AssertionError as e:
            bad += 1
            print("  FAIL %s: %s" % (t.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
