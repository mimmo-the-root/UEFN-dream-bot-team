#!/usr/bin/env python3
"""Fail when a Done roadmap row carries a sha that is not in the release branch.

Usage:
  python tools/check_done_reachable.py --branch <branch> [--roadmap PATH] [--repo PATH]

Done rows without a sha get a WARN line (not a failure). A row whose shas are all unknown
or outside --branch gets one FAIL line for that task id and the command exits 1; a row that
also carries the integration commit on the release branch is reachable.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SHA_RE = re.compile(r"(?<![0-9A-Za-z_])[0-9a-fA-F]{7,40}(?![0-9A-Za-z_])")


def default_roadmap():
    candidates = [
        os.path.join(os.getcwd(), "Claude", "docs", "ROADMAP.md"),
        os.path.join(os.getcwd(), "docs", "ROADMAP.md"),
        os.path.join(ROOT, "Claude", "docs", "ROADMAP.md"),
        os.path.join(ROOT, "docs", "ROADMAP.md"),
        os.path.join(ROOT, "project-template", "Claude", "docs-template", "ROADMAP.md"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


def done_rows(path):
    """Return [(task id, row text)] for rows of the Tasks table whose Status starts with Done."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError as e:
        raise ValueError("cannot read roadmap %s: %s" % (path, e))
    rows = []
    in_tasks = False
    for line in lines:
        stripped = line.strip()
        if re.match(r"^#{1,6}\s", stripped):
            in_tasks = stripped == "## Tasks"
            continue
        if not in_tasks or not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^T-\d+$", cells[0]):
            continue
        if cells[2].startswith("Done"):
            rows.append((cells[0], line))
    return rows


def shas(text):
    found = []
    for match in SHA_RE.finditer(text):
        value = match.group(0)
        if any(c in "abcdefABCDEF" for c in value) and value not in found:
            found.append(value)
    return found


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)


def check(repo, branch, rows):
    """Return (fail lines, Done row count, warning count)."""
    fails = []
    warnings = 0
    for task, text in rows:
        commits = shas(text)
        if not commits:
            warnings += 1
            print("WARN %s no sha" % task)
            continue
        bad = []
        reachable = False
        for sha in commits:
            result = git(repo, "merge-base", "--is-ancestor", sha, branch)
            if result.returncode == 0:
                reachable = True
            elif result.returncode == 128:
                bad.append("%s unknown sha" % sha)
            else:
                bad.append("%s not reachable from %s" % (sha, branch))
        if not reachable and bad:
            fails.append("FAIL %s %s" % (task, "; ".join(bad)))
    return fails, len(rows), warnings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--branch", required=True, help="release branch every Done sha must be an ancestor of")
    ap.add_argument("--roadmap", default="", help="ROADMAP.md to read (default: auto-detect)")
    ap.add_argument("--repo", default=ROOT, help="git repo holding the shas (default: this kit repo)")
    args = ap.parse_args(argv)

    if git(args.repo, "rev-parse", "--verify", "--quiet", args.branch + "^{commit}").returncode != 0:
        print("FAIL branch %s is not a commit in %s" % (args.branch, args.repo))
        return 2
    roadmap = args.roadmap or default_roadmap()
    try:
        rows = done_rows(roadmap)
    except ValueError as e:
        print("FAIL %s" % e)
        return 2

    fails, count, warnings = check(args.repo, args.branch, rows)
    for line in fails:
        print(line)
    if fails:
        print("REACHABILITY FAIL: %d of %d Done rows have shas outside %s" % (len(fails), count, args.branch))
        return 1
    print("REACHABILITY OK: %d Done rows checked, %d WARN without sha, all shas are ancestors of %s"
          % (count, warnings, args.branch))
    return 0


if __name__ == "__main__":
    sys.exit(main())
