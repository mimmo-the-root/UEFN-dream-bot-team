#!/usr/bin/env python3
"""Check docs/SKILLS-TRACE.md: every row has a decision and a reason, every carrier exists, every analysis has a row.
Usage: python tools/check_skills_trace.py [--root KIT_ROOT]
"""
import argparse
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

DECISIONS = {"taken", "not-taken", "deferred"}
ANALYSES = {"analisi2", "analisi3", "analisi4", "analisi5"}


def check(root: Path) -> list:
    errors = []
    path = root / "docs" / "SKILLS-TRACE.md"
    if not path.exists():
        return ["docs/SKILLS-TRACE.md not found"]
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Analysis"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6:
            errors.append("bad column count (%d): %s" % (len(cells), line[:60]))
            continue
        rows.append(cells)
    seen = set()
    for analysis, source, item, decision, carrier, reason in rows:
        tag = "%s/%s" % (source, item[:40])
        seen.add(analysis)
        if decision not in DECISIONS:
            errors.append("%s: decision '%s' not one of %s" % (tag, decision, sorted(DECISIONS)))
        if not reason:
            errors.append("%s: no reason" % tag)
        if carrier == "-":
            if decision == "taken":
                errors.append("%s: taken row has no carrier" % tag)
        elif carrier.startswith("skill:"):
            name = carrier[6:]
            if not (root / "user-level-skills" / name / "SKILL.md").exists():
                errors.append("%s: skill '%s' does not exist" % (tag, name))
        elif carrier.startswith("file:"):
            if not (root / carrier[5:]).exists():
                errors.append("%s: file '%s' does not exist" % (tag, carrier[5:]))
        else:
            errors.append("%s: carrier '%s' must be skill:, file: or -" % (tag, carrier))
    for a in sorted(ANALYSES - seen):
        errors.append("analysis %s has no row" % a)
    if not rows:
        errors.append("no rows")
    return errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    errors = check(Path(args.root))
    for e in errors:
        print("FAIL: " + e)
    if not errors:
        print(_msg("check_skills_trace.skills_trace_ok"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
