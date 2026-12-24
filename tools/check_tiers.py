#!/usr/bin/env python3
"""
Check tiers coverage: every SKILL.md and agent from the filesystem must have a tier in tiers.json.
Usage: python tools/check_tiers.py [--root KIT_ROOT]
"""
import argparse
import json
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from tier_inventory import collect, coverage_for


def compare_inventory(path: Path, inventory: dict, errors: list) -> None:
    """The checked-in inventory must still match the filesystem."""
    if not path.exists():
        errors.append("inventory.json not found; run tools/tier_inventory.py")
        return
    with open(path, encoding="utf-8") as f:
        stored = json.load(f)
    for kind in ("skills", "agents"):
        expected = sorted((e["name"], e["path"]) for e in inventory[kind])
        actual = sorted((e["name"], e["path"]) for e in stored.get(kind, []))
        if actual != expected:
            errors.append("inventory.json is stale for %s; run tools/tier_inventory.py" % kind)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="kit root (defaults to the repo containing tools/)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    inventory_path = root / "data" / "inventory.json"
    tiers_path = root / "data" / "tiers.json"

    if not tiers_path.exists():
        print("FAIL: tiers.json not found at %s" % tiers_path)
        return 1

    with open(tiers_path, encoding="utf-8") as f:
        tiers = json.load(f)

    section = tiers.get("tiers", {})
    skill_tiers = section.get("skills", {})
    agent_tiers = section.get("agents", {})
    inventory = collect(root)
    errors = []
    warnings = []

    for entry in inventory["skills"]:
        name = entry["name"]
        if name not in skill_tiers:
            errors.append("Skill '%s' missing from tiers.json (%s)" % (name, entry["path"]))
        elif skill_tiers[name] not in ("T1", "T2", "T3"):
            errors.append("Skill '%s' has invalid tier '%s'" % (name, skill_tiers[name]))

    for entry in inventory["agents"]:
        name = entry["name"]
        if name not in agent_tiers:
            errors.append("Agent '%s' missing from tiers.json (%s)" % (name, entry["path"]))
        elif agent_tiers[name] not in ("T1", "T2", "T3"):
            errors.append("Agent '%s' has invalid tier '%s'" % (name, agent_tiers[name]))

    for name in skill_tiers:
        if name not in {s["name"] for s in inventory["skills"]}:
            warnings.append("Skill '%s' in tiers.json but not in the filesystem" % name)
    for name in agent_tiers:
        if name not in {a["name"] for a in inventory["agents"]}:
            warnings.append("Agent '%s' in tiers.json but not in the filesystem" % name)

    compare_inventory(inventory_path, inventory, errors)

    coverage = coverage_for(inventory, skill_tiers, agent_tiers)
    stored = tiers.get("coverage", {})
    if not stored:
        errors.append("tiers.json coverage is missing; run tools/tier_inventory.py")
    else:
        for key, value in coverage.items():
            if stored.get(key) != value:
                errors.append("tiers.json coverage.%s is %r, expected %r" % (key, stored.get(key), value))

    print(_msg("check_tiers.skills_in_inventory_skill_md") % coverage["skills_total"])
    print(_msg("check_tiers.covered_in_tiers_json") % coverage["skills_covered"])
    print(_msg("check_tiers.skills_unique_names") % coverage["skills_unique"])
    print(_msg("check_tiers.covered_in_tiers_json") % coverage["skills_unique_covered"])
    print(_msg("check_tiers.agents_in_inventory") % coverage["agents_total"])
    print(_msg("check_tiers.covered_in_tiers_json") % coverage["agents_covered"])
    print(_msg("check_tiers.total_items_skill_md_files") % coverage["total_items"])
    print(_msg("check_tiers.total_covered") % coverage["total_covered"])
    print(_msg("check_tiers.filesystem_coverage") % (
        coverage["total_covered"], coverage["total_items"], coverage["percentage"]))
    print(_msg("check_tiers.tiers_json_coverage") % (
        stored.get("total_covered", 0), stored.get("total_items", 0), stored.get("percentage", "?")))

    if warnings:
        print("\nWARNINGS:")
        for warning in warnings:
            print("  - %s" % warning)

    if errors:
        print("\nERRORS:")
        for error in errors:
            print("  - %s" % error)
        return 1

    print("\nPASS: 100% coverage, all tiers valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
