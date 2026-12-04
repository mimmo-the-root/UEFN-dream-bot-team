"""List open ROADMAP tasks, grouped by release, into plan/OPEN-TASKS.md."""

import re
import sys
from pathlib import Path

ACTIVE = "P0-R3"
OPEN = ("In progress", "Planned", "To do", "Blocked")


def cells(line):
    parts = [p.strip() for p in line.strip().strip("|").split("|")]
    if len(parts) < 8:
        return None
    if len(parts) > 8:
        parts = parts[:2] + parts[-6:]
    return parts[:8]


def release_key(release):
    if release == "Later":
        return (2, 0)
    match = re.match(r"P0-R(\d+)", release)
    number = int(match.group(1)) if match else 999
    return (0 if release == ACTIVE else 1, number)


def main():
    lab = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    roadmap = lab / "docs" / "ROADMAP.md"
    lines = roadmap.read_text(encoding="utf-8", errors="replace").splitlines()
    start = lines.index("## Tasks")
    rows = []
    for line in lines[start:]:
        if not line.startswith("| T-"):
            continue
        row = cells(line)
        if not row or not row[2].startswith(OPEN):
            continue
        match = re.search(r"(\d+)\s*%", row[2])
        rows.append({
            "id": row[0],
            "feature": row[1],
            "status": row[2],
            "pct": int(match.group(1)) if match else 0,
            "acceptance": row[3],
            "release": row[5],
        })

    groups = {}
    for row in rows:
        groups.setdefault(row["release"], []).append(row)
    for group in groups.values():
        group.sort(key=lambda r: (-r["pct"], r["id"]))

    out = ["# OPEN TASKS", "", "Source: docs/ROADMAP.md Tasks table. Regenerate with "
           "`python Claude/hooks/open_tasks.py <Lab>`.", ""]
    for release in sorted(groups, key=release_key):
        out.append(f"## {release} ({len(groups[release])})")
        out.append("")
        for row in groups[release]:
            state = next(word for word in OPEN if row["status"].startswith(word))
            out.append(f"- {row['id']} | {state} {row['pct']}% | {row['acceptance']}")
        out.append("")
    out.append(f"TOTAL OPEN: {len(rows)}")
    out.append("")
    target = lab / "plan" / "OPEN-TASKS.md"
    target.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
