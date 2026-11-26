#!/usr/bin/env python3
"""Split the To do tasks of the active release into small packages in relay/later.

Usage: python tools/pkg_split.py LAB [--dry-run] [--json] [--max-files 5] [--start-id N] [--release P0-R13]
Reads LAB/docs/ROADMAP.md and LAB/relay/{inbox,running,later,done}; writes LF-only files to LAB/relay/later.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from orchestrate import header, parse_roadmap, rel_key

FOLDERS = ("inbox", "running", "later", "done")
PKG_RE = re.compile(r"^(\d+)-t-(\d+)-[^\s]+\.md$", re.I)
PATH_RE = re.compile(r"(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:py|md|json|verse|ini|js|ts|html|css|cmd|ps1|txt|yaml|yml|toml)\b")
CREATE_RE = re.compile(r"\b(add|adds|write|writes|create|creates|generate|generates|implement|implements|build|builds|produce|produces|introduce)\b", re.I)
USE_RE = re.compile(r"\b(use|uses|using|read|reads|from|with|input|depends on|based on|run|runs|test|tests)\b", re.I)
CMD_RE = re.compile(r"^\s*(?:python3?|py|pytest|node)\b", re.I)
DEFAULT_ACCEPT = "python tests/run_all.py"
DOCS_TASK = 207
DOCS_FILES = ("CHANGELOG.md", "README.md", "docs/manual/commands.md", "docs/PHILOSOPHY.md", "Claude/KIT-VERSION")
DOCS_REPORT = "max 5 lines: what changed and classes; files updated; checks and results; what the owner must do; what is still open"
DOCS_GOAL = ("Update the release docs for %s with the docs-librarian skill (classes A to F: console, commands/agents/skills/hooks, "
             "philosophy, manual/build, version/release, lab state). The planner never writes release docs; it only checks the five-line report.")


def cells(row):
    return [c.strip() for c in row["text"].strip().strip("|").split("|")]


def active_release(rows):
    releases = sorted({r["release"] for r in rows if r["release"]}, key=rel_key)
    for wanted in ("In progress", "Planned", "To do"):
        for rel in releases:
            if any(r["release"] == rel and r["status"].lower() == wanted.lower() for r in rows):
                return rel
    return None


def existing_packages(lab):
    ids, top, names = set(), 0, set()
    for sub in FOLDERS:
        d = os.path.join(lab, "relay", sub)
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            if name.endswith(".result.md"):
                continue
            m = PKG_RE.match(name)
            if not m:
                continue
            top = max(top, int(m.group(1)))
            ids.add(int(m.group(2)))
            names.add(name)
    return ids, top, names


def acceptance_commands(text):
    parts = re.split(r";\s*|\s+and\s+(?=(?:python3?|py|pytest|node)\b)", text or "", flags=re.I)
    cmds = [p.strip(" .;:") for p in parts if CMD_RE.match(p.strip())]
    return cmds or [DEFAULT_ACCEPT]


def role(clause, pos):
    found, at = "", -1
    for regex, value in ((CREATE_RE, "produces"), (USE_RE, "uses")):
        for m in regex.finditer(clause):
            if m.start() <= pos and m.start() >= at:
                at, found = m.start(), value
    return found or ("produces" if CREATE_RE.search(clause) else "uses")


def clause_files(clause):
    out = []
    for m in PATH_RE.finditer(clause):
        path = m.group(0).strip(".,;:")
        if path not in [p for p, _ in out]:
            out.append((path, role(clause, m.start())))
    return out


def short(text, limit=72):
    flat = " ".join(str(text).split())
    return flat if len(flat) <= limit else flat[:limit - 3].rstrip() + "..."


def slug(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    return "-".join(words[:5])[:48] or "part"


def split_task(row, max_files):
    cs = cells(row)
    desc = cs[1] if len(cs) > 1 else ""
    commands = acceptance_commands(cs[3] if len(cs) > 3 else "")
    if "[owner]" in desc.lower():
        return [], "it needs an owner decision"
    clauses = [c for c in (p.strip(" .;:") for p in desc.split(";")) if c
               and not CMD_RE.match(c) and not re.match(r"^(?:run|execute)\s+", c, re.I)]
    if not clauses:
        return [], "it has no goal to split"
    plans = []
    for clause in clauses:
        files = clause_files(clause)
        if not files:
            return [], "it names no file artifact to bound a package"
        for i in range(0, len(files), max_files):
            chunk = files[i:i + max_files]
            plans.append({"goal": clause, "files": [p for p, _ in chunk],
                          "produces": [p for p, r in chunk if r == "produces"],
                          "uses": [p for p, r in chunk if r == "uses"]})
    for i, plan in enumerate(plans):
        plan["acceptance"] = commands[i % len(commands)]
    return plans, ""


def nofit(row, reason):
    tid = "T-%d" % row["id"]
    return ("NOFIT: %s %s | SPLIT: one package to name the files and the acceptance command for %s, "
            "then one package per named file with at most five files each" % (tid, reason, tid))


def render(plan):
    lines = [
        "id: %s" % plan["id"],
        "title: %s [%d/%d] %s" % (plan["task_id"], plan["part"], plan["parts"], short(plan["goal"])),
        "risk: low",
        "needs_owner: no",
        "needs_mcp: no",
        "do: One goal: %s. Files (at most 5): %s. Acceptance command: %s. Change only these files and report the exact command output.%s"
        % (plan["goal"], ", ".join(plan["files"]), plan["acceptance"],
           (" Needs artifact: %s from %s." % (", ".join(plan["needs"]), ", ".join(plan["after_ids"]))) if plan["needs"] else ""),
        "report: max 2 lines: what changed, exact acceptance command output",
        "approved: yes",
        "parallel: %s" % plan["parallel"],
        "after: %s" % ", ".join(plan["after"]),
        "worker: opencode",
        "agent: coder",
        "kind: code",
    ]
    if plan["produces"]:
        lines.append("artifact: %s" % ", ".join(plan["produces"]))
    if plan["needs"]:
        lines.append("needs: %s" % ", ".join(plan["needs"]))
    return "\n".join(lines) + "\n"


def generate(lab, max_files=5, start_id=0, dry_run=False, release=None):
    lab = os.path.abspath(lab)
    rows = parse_roadmap(os.path.join(lab, "docs", "ROADMAP.md"))
    active = release or active_release(rows)
    known_ids, top, names = existing_packages(lab)
    tasks = [r for r in rows if r["release"] == active and r["status"].lower() == "to do"
             and r["id"] not in known_ids]
    next_num = max(top, start_id) + 1
    plans, nofits = [], []
    for row in tasks:
        parts, reason = split_task(row, max_files)
        if not parts:
            nofits.append(nofit(row, reason))
            continue
        for part, plan in enumerate(parts, 1):
            num = next_num
            name = "%03d-t-%d-%s.md" % (num, row["id"], slug(plan["goal"]))
            while name in names:
                num += 1
                name = "%03d-t-%d-%s.md" % (num, row["id"], slug(plan["goal"]))
            next_num = num + 1
            names.add(name)
            plan.update({"id": "pkg-%d" % num, "num": num, "name": name,
                         "task_id": "T-%d" % row["id"], "task": row["id"],
                         "part": part, "parts": len(parts), "parallel": "yes"})
            plans.append(plan)
    producers = {}
    for plan in plans:
        for path in plan["produces"]:
            producers.setdefault(path, []).append(plan)
    for plan in plans:
        after, needs, after_ids = [], [], []
        for path in plan["uses"]:
            for maker in producers.get(path, []):
                if maker is plan:
                    continue
                if maker["num"] not in after:
                    after.append(maker["num"])
                    after_ids.append(maker["id"])
                if path not in needs:
                    needs.append(path)
        plan["after"] = ["%03d" % n for n in sorted(after)]
        plan["after_ids"] = after_ids
        plan["needs"] = needs
    written = []
    for plan in plans:
        path = os.path.join(lab, "relay", "later", plan["name"])
        if not dry_run:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(render(plan))
        written.append(os.path.relpath(path, lab).replace(os.sep, "/"))
    return {"tool": "pkg_split", "active": active, "tasks": ["T-%d" % r["id"] for r in tasks],
            "packages": [{"id": p["id"], "file": written[i], "task": p["task_id"], "files": p["files"],
                          "acceptance": p["acceptance"], "parallel": p["parallel"], "after": p["after"],
                          "needs": p["needs"], "artifact": p["produces"]}
                         for i, p in enumerate(plans)],
            "nofit": nofits, "written": bool(plans) and not dry_run}


def closed_release(rows):
    releases = sorted({r["release"] for r in rows if r["release"]}, key=rel_key)
    for rel in reversed(releases):
        if all(r["status"].lower() == "done" for r in rows if r["release"] == rel):
            return rel
    return ""


def docs_release_package(lab, release=None, dry_run=False):
    """Create one standing docs package when a release closes (T-207). Never duplicate it."""
    lab = os.path.abspath(lab)
    rows = parse_roadmap(os.path.join(lab, "docs", "ROADMAP.md"))
    release = release or closed_release(rows)
    if not release:
        return {"tool": "docs_release_package", "release": "", "created": False, "reason": "no closed release"}
    _, top, names = existing_packages(lab)
    for sub in FOLDERS + ("outbox",):
        d = os.path.join(lab, "relay", sub)
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            if not name.endswith(".md") or name.endswith(".result.md"):
                continue
            if "t-%d" % DOCS_TASK not in name.lower() or "docs" not in name.lower():
                continue
            if header(os.path.join(d, name), "release") == release:
                return {"tool": "docs_release_package", "release": release, "created": False,
                        "reason": "docs package already exists", "package": name}
    num = top + 1
    name = "%03d-t-%d-docs-%s.md" % (num, DOCS_TASK, slug(release))
    while name in names:
        num += 1
        name = "%03d-t-%d-docs-%s.md" % (num, DOCS_TASK, slug(release))
    text = "\n".join([
        "id: pkg-%d" % num,
        "title: T-%d [OpenCode] Standing docs package for release %s" % (DOCS_TASK, release),
        "risk: low",
        "needs_owner: no",
        "needs_mcp: no",
        "do: One goal: %s Files (at most 5): %s. Acceptance command: %s." % (
            DOCS_GOAL % release, ", ".join(DOCS_FILES), DEFAULT_ACCEPT),
        "report: %s" % DOCS_REPORT,
        "approved: yes",
        "parallel: no",
        "after: ",
        "worker: opencode",
        "executor: opencode",
        "agent: docs-librarian",
        "kind: docs",
        "release: %s" % release,
    ]) + "\n"
    if not dry_run:
        path = os.path.join(lab, "relay", "inbox", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return {"tool": "docs_release_package", "release": release, "created": not dry_run,
            "package": name, "path": "relay/inbox/%s" % name}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lab")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-files", type=int, default=5)
    ap.add_argument("--start-id", type=int, default=0)
    ap.add_argument("--release", default="")
    ap.add_argument("--docs-release", default=None)
    a = ap.parse_args(argv)
    try:
        if a.docs_release is not None:
            rep = docs_release_package(a.lab, a.docs_release or None, a.dry_run)
        else:
            rep = generate(a.lab, a.max_files, a.start_id, a.dry_run, a.release or None)
    except (OSError, ValueError) as e:
        print("FAIL %s" % e)
        return 2
    print(json.dumps(rep, indent=2 if a.json else None, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
