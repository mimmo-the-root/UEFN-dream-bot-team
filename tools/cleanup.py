#!/usr/bin/env python3
"""Safe cleanup after integration: merged package branches, their worktrees and old temp folders.

Usage: python tools/cleanup.py --repo REPO --target release/x [--lab LAB] [--tmp-hours 24] [--apply] [--json]

Without --apply it only reports. With --apply it removes, and only these:
  - a worktree under REPO/.par whose branch is already contained in the target (or that has no branch) and has no local change
  - a local branch r1/* or r2/* already contained in the target and not checked out in any worktree (git branch -d, never -D)
  - temp folders integrate-* and test-integrate-* in the system temp dir older than --tmp-hours
Never touches: unmerged branches, dirty worktrees, tags, the target, remote refs, files inside the repo. Never pushes.
A branch whose code was brought in by cherry-pick is not contained in the target: it is kept and listed as 'kept'.
Exit 0 always unless usage is wrong (2). One summary line goes to LAB/logs/cleanup.log when --lab is given.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

PREFIXES = ("r1/", "r2/")
TMP_PREFIXES = ("integrate-", "test-integrate-")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def out(repo, *args):
    p = git(repo, *args)
    return p.stdout.strip() if p.returncode == 0 else ""


def worktrees(repo):
    res, cur = [], {}
    for ln in out(repo, "worktree", "list", "--porcelain").splitlines() + [""]:
        if not ln:
            if cur:
                res.append((cur.get("worktree"), cur.get("branch", "").replace("refs/heads/", "") or None))
            cur = {}
        elif " " in ln:
            k, v = ln.split(" ", 1)
            cur[k] = v
    return res


def force_remove(path):
    """rmtree that also removes read-only files (git objects on Windows); True when the folder is gone."""
    def onerr(func, p, exc):
        try:
            os.chmod(p, 0o700)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=onerr)
    return not os.path.exists(path)


def merged(repo, target, branch):
    return git(repo, "merge-base", "--is-ancestor", branch, target).returncode == 0


def run(repo, target, apply, tmp_hours, now=None):
    now = now or time.time()
    res = {"worktrees": [], "branches": [], "kept": [], "tmp": []}
    par = os.path.realpath(os.path.join(repo, ".par"))
    held = set()
    for path, br in worktrees(repo):
        if not path:
            continue
        rp = os.path.realpath(path)
        if os.path.dirname(rp) != par:
            if br:
                held.add(br)
            continue
        dirty = bool(out(path, "status", "--porcelain", "--untracked-files=no").strip())
        if br and not merged(repo, target, br):
            held.add(br)
            res["kept"].append("%s (worktree %s: not merged)" % (br, os.path.basename(rp)))
            continue
        if dirty:
            if br:
                held.add(br)
            res["kept"].append("%s (worktree %s: local changes)" % (br or "-", os.path.basename(rp)))
            continue
        res["worktrees"].append(os.path.basename(rp))
        if apply and git(repo, "worktree", "remove", path).returncode != 0:
            res["kept"].append("worktree %s (git refused)" % os.path.basename(rp))
            res["worktrees"].pop()
    if apply:
        git(repo, "worktree", "prune")
    names = out(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/").splitlines()
    for b in sorted(names):
        if b == target or not b.startswith(PREFIXES) or b in held:
            continue
        if not merged(repo, target, b):
            if not any(b in k for k in res["kept"]):
                res["kept"].append("%s (not merged)" % b)
            continue
        if apply and git(repo, "branch", "-d", b).returncode != 0:
            res["kept"].append("%s (git refused)" % b)
            continue
        res["branches"].append(b)
    tmp = os.path.realpath(tempfile.gettempdir())
    try:
        entries = os.listdir(tmp)
    except OSError:
        entries = []
    for name in entries:
        if not name.startswith(TMP_PREFIXES):
            continue
        p = os.path.join(tmp, name)
        try:
            old = now - os.path.getmtime(p) > tmp_hours * 3600
        except OSError:
            continue
        if old and os.path.isdir(p):
            if apply and not force_remove(p):
                res["kept"].append("%s (temp folder in use or locked)" % name)
                continue
            res["tmp"].append(name)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cleanup.py", description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--lab")
    ap.add_argument("--tmp-hours", type=float, default=24)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    repo = os.path.abspath(args.repo)
    if not os.path.isdir(repo) or git(repo, "rev-parse", "--git-dir").returncode != 0 \
            or git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + args.target).returncode != 0:
        print("cleanup: --repo must be a git repository with the target branch", file=sys.stderr)
        return 2
    res = run(repo, args.target, args.apply, args.tmp_hours)
    line = "%s | %s | worktrees %d, branches %d, tmp %d, kept %d" % (
        time.strftime("%Y-%m-%d %H:%M"), "applied" if args.apply else "dry-run",
        len(res["worktrees"]), len(res["branches"]), len(res["tmp"]), len(res["kept"]))
    if args.lab:
        try:
            os.makedirs(os.path.join(args.lab, "logs"), exist_ok=True)
            if args.apply and (res["worktrees"] or res["branches"] or res["tmp"]):
                with open(os.path.join(args.lab, "logs", "cleanup.log"), "a", encoding="utf-8", newline="\n") as f:
                    f.write(line + " | " + ", ".join(res["branches"] + res["worktrees"] + res["tmp"])[:300] + "\n")
        except OSError:
            pass
    if args.json:
        print(json.dumps(dict(res, summary=line), indent=2))
    else:
        print(line)
        for k in ("worktrees", "branches", "tmp"):
            for n in res[k]:
                print("  %s %s: %s" % ("removed" if args.apply else "would remove", k[:-1] if k != "tmp" else "temp folder", n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
