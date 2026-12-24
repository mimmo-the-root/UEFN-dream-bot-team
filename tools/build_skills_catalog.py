#!/usr/bin/env python3
"""Build the installed-skills catalog embedded in the console Skills page."""
import html
import json
import re
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "project-template" / "Claude" / "hooks" / "agent-console-skills.html"
BEGIN = "<!-- installed-skills:begin -->"
END = "<!-- installed-skills:end -->"


def release_for(changelog, key):
    release = "before this changelog"
    token = key.split("/")[-1]
    pattern = re.compile(r"(?<![\w-])" + re.escape(token) + r"(?![\w-])", re.I)
    for line in changelog.splitlines():
        if line.startswith("## v"):
            release = line[3:].split(" — ")[0].strip()
        elif pattern.search(line):
            return release
    return release


def build(root=ROOT):
    tiers = json.loads((root / "data" / "tiers.json").read_text(encoding="utf-8"))
    coverage = tiers.get("coverage", {})
    skill_tiers = tiers.get("tiers", {}).get("skills", {})
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    rows = []
    for path in sorted((root / "user-level-skills").rglob("SKILL.md")):
        parts = path.relative_to(root).parts
        dirs = list(parts[1:-1])
        key = "/".join(dirs)
        rows.append({
            "key": key,
            "name": key,
            "tier": skill_tiers.get(dirs[0], "T2"),
            "release": release_for(changelog, key),
            "path": path.relative_to(root).as_posix(),
        })
    count = len(rows)
    expected = coverage.get("skills_total", coverage.get("total_items"))
    if count != expected:
        raise ValueError("installed skills %d != tiers.json coverage.total_items %s" % (count, expected))
    return {"count": count, "tiers_count": expected, "rows": rows}


def embed(catalog):
    text = HTML.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        raise ValueError("installed-skills markers missing from %s" % HTML)
    payload = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    block = BEGIN + "\n<template id=\"installed-skills\" data-catalog=\"" + html.escape(payload, quote=True) + "\"></template>\n" + END
    start = text.index(BEGIN)
    end = text.index(END, start) + len(END)
    HTML.write_text(text[:start] + block + text[end:], encoding="utf-8", newline="\n")
    return payload


def main():
    catalog = build()
    embed(catalog)
    print(_msg("build_skills_catalog.skills_tiers") % (catalog["count"], catalog["tiers_count"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
