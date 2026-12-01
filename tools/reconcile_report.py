#!/usr/bin/env python3
"""Reconcile report: one markdown row per relay package.

Usage:  python tools/reconcile_report.py LAB KIT [--from 494] [--to 525] [--stable BRANCH]

LAB = the lab project folder that holds Claude/relay (the Content folder).
KIT = the kit git repository (commits are looked up there).
Read-only: it never writes to either folder.

Per package it prints: where the package file is (inbox/running/done/later/
abandoned), lease state/attempt/calls, whether a result file exists and the
branch + commit it names, the newest commit found by `git log --grep pkg-NNN`,
whether the commit is an ancestor of the stable release branch, and whether it
lives only on a side branch (not main, not release/*).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

STABLE = "release/stable-1.124.60"
FOLDERS = ("inbox", "running", "done", "later", "abandoned")
SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b")


def git(kit, *args):
    """Run git without a shell. Returns (stdout, returncode); (\"\", 99) if git is unusable."""
    try:
        p = subprocess.run(["git", "-C", str(kit), *args], capture_output=True,
                           text=True, timeout=60, encoding="utf-8", errors="replace")
        return p.stdout.strip(), p.returncode
    except (OSError, subprocess.SubprocessError):
        return "", 99


class Report:
    def __init__(self, lab, kit, stable=STABLE):
        self.lab, self.kit, self.stable = Path(lab), Path(kit), stable
        self.relay = self.lab / "Claude" / "relay"

    # ---- files ----
    def files(self, folder, pkg):
        d = self.relay / folder
        if not d.is_dir():
            return []
        return sorted(p for p in d.glob(f"{pkg}-*") if p.is_file())

    def where(self, pkg):
        found = [f for f in FOLDERS
                 if any(p.name.endswith(".md") and ".result." not in p.name and ".reason." not in p.name
                        for p in self.files(f, pkg))]
        return "+".join(found) if found else "none"

    def lease(self, pkg):
        f = self.relay / "lease" / f"{pkg}.json"
        if not f.is_file():
            return ("-", "-", "-")
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            cur = d.get("cursor") or {}
            return (str(d.get("state", "?")), str(d.get("attempt", "?")), str(cur.get("calls", "?")))
        except (OSError, ValueError, AttributeError):
            return ("unreadable", "?", "?")

    def result_text(self, pkg):
        for folder in ("outbox", "done"):
            for p in self.files(folder, pkg):
                if ".result." in p.name:
                    try:
                        return p.read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        pass
        return None

    # ---- git ----
    def is_commit(self, sha):
        _, rc = git(self.kit, "cat-file", "-e", f"{sha}^{{commit}}")
        return rc == 0

    def grep_commits(self, pkg):
        out, rc = git(self.kit, "log", "--all", f"--grep=pkg-{pkg}\\b", "--format=%h")
        return out.split() if rc == 0 and out else []

    def ancestor(self, sha):
        _, rc = git(self.kit, "merge-base", "--is-ancestor", sha, self.stable)
        return {0: "yes", 1: "no"}.get(rc, "?")

    def side_only(self, sha):
        out, rc = git(self.kit, "branch", "--contains", sha, "--format=%(refname:short)")
        if rc != 0:
            return "?"
        names = [b for b in out.split() if b]
        if not names:
            return "none"
        other = [b for b in names if b != "main" and not b.startswith("release/")]
        return "yes: " + ",".join(other) if len(other) == len(names) else "no"

    def named_in_result(self, text):
        """(branch, commit) named in a result file; empty strings if none."""
        if not text:
            return "", ""
        branch = commit = ""
        m = re.search(r"^\s*branch:\s*(\S+)", text, re.M | re.I)
        if m:
            branch = m.group(1)
        m = re.search(r"^\s*commit:\s*([0-9a-f]{7,40})", text, re.M | re.I)
        if m and self.is_commit(m.group(1)):
            commit = m.group(1)[:7]
        if not branch:
            m = re.search(r"\b(r\d+/[\w.\-/]+|release/[\w.\-/]+)", text)
            branch = m.group(1) if m else ""
        if not commit:
            for sha in SHA_RE.findall(text):
                if self.is_commit(sha):
                    commit = sha[:7]
                    break
        return branch, commit

    # ---- rows ----
    def row(self, pkg):
        state, attempt, calls = self.lease(pkg)
        text = self.result_text(pkg)
        rbranch, rcommit = self.named_in_result(text)
        grep = self.grep_commits(pkg)
        gcommit = grep[0] if grep else ""
        chosen = rcommit or gcommit
        anc = self.ancestor(chosen) if chosen else "-"
        side = self.side_only(chosen) if chosen else "-"
        return [str(pkg), self.where(pkg), state, attempt, calls,
                "yes" if text is not None else "no",
                f"{rbranch} {rcommit}".strip() or "-",
                f"{gcommit} (+{len(grep) - 1})" if grep else "-",
                anc, side]

    def package_ids(self, lo, hi):
        """Numbers lo..hi; report each one even when no file exists."""
        return range(lo, hi + 1)

    def render(self, lo, hi):
        head = ["pkg", "where", "lease", "attempt", "calls", "result file",
                "result branch+commit", "git log --grep (newest, +others)",
                "ancestor of stable", "only on side branch"]
        out = [f"# Reconcile report: packages {lo}..{hi}", "",
               f"Stable branch: `{self.stable}`", "",
               "| " + " | ".join(head) + " |",
               "|" + "|".join("---" for _ in head) + "|"]
        for n in self.package_ids(lo, hi):
            out.append("| " + " | ".join(self.row(n)) + " |")
        return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reconcile relay packages against kit git history.")
    ap.add_argument("lab")
    ap.add_argument("kit")
    ap.add_argument("--from", dest="lo", type=int, default=494)
    ap.add_argument("--to", dest="hi", type=int, default=525)
    ap.add_argument("--stable", default=STABLE)
    a = ap.parse_args(argv)
    if not (Path(a.lab) / "Claude" / "relay").is_dir():
        print(f"error: {a.lab} has no Claude/relay", file=sys.stderr)
        return 2
    sys.stdout.write(Report(a.lab, a.kit, a.stable).render(a.lo, a.hi))
    return 0


if __name__ == "__main__":
    sys.exit(main())
