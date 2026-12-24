#!/usr/bin/env python3
"""
Tier Inventory Script
Walks user-level-skills (including genre/*) and user-level-agents, writes
data/inventory.json and regenerates data/tiers.json with computed coverage.
"""
import argparse
import json
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

DEFAULT_TIER_DEFINITIONS = {
    "T1": "small free — documentation, summaries, probes, classification, read-only, style guides, checklists, indexes, how-to references",
    "T2": "best free — implementation, build, create, write, place, wire, edit, transform, compile, batch scripts, asset operations",
    "T3": "paid — planning, splitting, hard review, architecture decisions, audit, orchestration, gatekeeping, final verdict",
}

TIER_RULES = (
    ("T3", (
        "audit", "review", "verdict", "plan", "split", "architect", "orchestrat",
        "gatekeep", "decision", "decides", "diagnos", "cross-check", "final",
    )),
    ("T2", (
        "create", "build", "write", "place", "wire", "edit", "transform", "compile",
        "export", "import", "retarget", "run ", "sets ", "upload", "drive",
        "localiz", "stress", "test", "implement", "assemble", "bake", "ship", "adds ",
    )),
    ("T1", (
        "document", "summar", "probe", "classif", "read-only", "style guide",
        "checklist", "index", "how-to", "reference", "check", "rules", "defines",
        "maps ", "turns ", "terminology",
    )),
)


def get_skill_name(skill_path: Path) -> str:
    """Extract skill name from path: user-level-skills/<name>/SKILL.md"""
    parts = skill_path.parts
    for i, part in enumerate(parts):
        if part == "user-level-skills" and i + 1 < len(parts):
            return parts[i + 1]
    return skill_path.stem


def get_agent_name(agent_path: Path) -> str:
    """Extract agent name from filename"""
    return agent_path.stem


def skill_description(path: Path) -> str:
    """Read the one-line description from a SKILL.md frontmatter, when present."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("description:"):
                return line.split(":", 1)[1].strip()
    return ""


def collect(root: Path) -> dict:
    """Collect every SKILL.md and agent .md below root."""
    skills = []
    agents = []
    skills_dir = root / "user-level-skills"
    agents_dir = root / "user-level-agents"

    if skills_dir.exists():
        for skill_file in sorted(skills_dir.rglob("SKILL.md")):
            skills.append({
                "name": get_skill_name(skill_file),
                "kind": "skill",
                "path": skill_file.relative_to(root).as_posix(),
            })

    if agents_dir.exists():
        for agent_file in sorted(agents_dir.glob("*.md")):
            agents.append({
                "name": get_agent_name(agent_file),
                "kind": "agent",
                "path": agent_file.relative_to(root).as_posix(),
            })

    return {
        "skills": skills,
        "agents": agents,
        "total_skills": len(skills),
        "total_agents": len(agents),
    }


def assign_tier(name: str, kind: str, text: str, current: str = "") -> str:
    """Keep a valid assigned tier; otherwise apply the published T1/T2/T3 rules."""
    if current in ("T1", "T2", "T3"):
        return current
    blob = ("%s %s" % (name, text)).lower()
    for tier, keywords in TIER_RULES:
        if any(keyword in blob for keyword in keywords):
            return tier
    return "T2"


def coverage_for(inventory: dict, skill_tiers: dict, agent_tiers: dict) -> dict:
    """Compute coverage from the filesystem list and the assigned tiers."""
    skill_files = inventory["skills"]
    agent_files = inventory["agents"]
    unique_skills = sorted({s["name"] for s in skill_files})
    skills_covered = sum(1 for s in skill_files if s["name"] in skill_tiers)
    agents_covered = sum(1 for a in agent_files if a["name"] in agent_tiers)
    total = len(skill_files) + len(agent_files)
    covered = skills_covered + agents_covered
    percentage = round(100.0 * covered / total, 1) if total else 100
    if percentage == int(percentage):
        percentage = int(percentage)
    return {
        "skills_total": len(skill_files),
        "skills_covered": skills_covered,
        "skills_unique": len(unique_skills),
        "skills_unique_covered": sum(1 for n in unique_skills if n in skill_tiers),
        "agents_total": len(agent_files),
        "agents_covered": agents_covered,
        "total_items": total,
        "total_covered": covered,
        "percentage": percentage,
    }


def build_tiers(root: Path, inventory: dict, existing: dict = None) -> dict:
    """Build tiers.json entries from the filesystem, preserving existing tiers."""
    existing = existing or {}
    old_tiers = existing.get("tiers", {})
    old_skills = old_tiers.get("skills", {})
    old_agents = old_tiers.get("agents", {})

    skill_files = inventory["skills"]
    unique_skills = sorted({s["name"] for s in skill_files})
    descriptions = {}
    for entry in skill_files:
        if entry["name"] not in descriptions:
            descriptions[entry["name"]] = skill_description(root / entry["path"])

    skills = {
        name: assign_tier(name, "skill", descriptions.get(name, ""), old_skills.get(name, ""))
        for name in unique_skills
    }
    agents = {
        entry["name"]: assign_tier(entry["name"], "agent", "", old_agents.get(entry["name"], ""))
        for entry in sorted(inventory["agents"], key=lambda a: a["name"])
    }

    return {
        "tiers": {"skills": skills, "agents": agents},
        "tier_definitions": existing.get("tier_definitions", DEFAULT_TIER_DEFINITIONS),
        "coverage": coverage_for(inventory, skills, agents),
    }


def read_json(path: Path, default=None):
    if not path.exists():
        return {} if default is None else default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="kit root (defaults to the repo containing tools/)")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    inventory = collect(root)
    write_json(root / "data" / "inventory.json", inventory)
    tiers = build_tiers(root, inventory, read_json(root / "data" / "tiers.json"))
    write_json(root / "data" / "tiers.json", tiers)

    coverage = tiers["coverage"]
    print(_msg("tier_inventory.skills_found") % len(inventory["skills"]))
    print(_msg("tier_inventory.agents_found") % len(inventory["agents"]))
    print(_msg("tier_inventory.tiers_written_to_data_tiers"))
    print("Coverage: %d/%d = %s%%" % (coverage["total_covered"], coverage["total_items"], coverage["percentage"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
