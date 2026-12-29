#!/usr/bin/env python3
"""auto_version.py - T-1050: a task closed as Done gets its kit version by itself (nobody types or remembers the number).

Acts only in the kit's lab (Claude/LAB-PROJECT.txt) with a kit folder on this computer (UEFN_KIT_REPO, KIT_REPO,
UEFN_KIT_ROOT, or the folder of PIPELINE_GUARDIAN). Elsewhere it does nothing. It never raises and never blocks the close:
it returns one line to show ('' when there is nothing to say)."""
import os
import re
import subprocess
import sys

PLACEHOLDER = "- [other] **Notes to write.** Replace this line."
KINDS = {"bug": "fix", "feature": "feature"}


def kit_repo():
    guardian = os.environ.get("PIPELINE_GUARDIAN", "")
    roots = [os.environ.get(k, "") for k in ("UEFN_KIT_REPO", "KIT_REPO", "UEFN_KIT_ROOT")]
    roots.append(os.path.dirname(os.path.dirname(guardian)) if guardian else "")
    for root in roots:
        if root and os.path.isfile(os.path.join(root, "tools", "bump_version.py")):
            return root
    return ""


def title_and_kind(roadmap, tid):
    with open(roadmap, encoding="utf-8-sig") as f:
        for line in f:
            cells = [c.strip() for c in line.split("|")]
            if len(cells) > 3 and cells[1] == tid:
                kind = next((KINDS[c] for c in cells[3:] if c in KINDS), "other")
                return re.sub(r"^(\[[^\]]*\]\s*)+", "", cells[2]), kind
    return tid, "other"


def already_versioned(lab, repo, tid):
    """A version was given by this step (auto-version.log) or by hand in a commit 'T-NNN v1.x.y ...'."""
    log = os.path.join(lab, "logs", "auto-version.log")
    if os.path.isfile(log):
        with open(log, encoding="utf-8") as f:
            if any(line.split()[:1] == [tid] for line in f):
                return True
    try:
        r = subprocess.run(["git", "-C", repo, "log", "-200", "--format=%s"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0 and any(re.match(re.escape(tid) + r" v\d+\.\d+\.\d+", s) for s in r.stdout.splitlines())


def close(lab, tid):
    try:
        repo = kit_repo()
        if not repo or not os.path.isfile(os.path.join(lab, "LAB-PROJECT.txt")) or already_versioned(lab, repo, tid):
            return ""
        roadmap = os.path.abspath(os.path.join(lab, "docs", "ROADMAP.md"))
        title, kind = title_and_kind(roadmap, tid)
        r = subprocess.run([sys.executable, os.path.join(repo, "tools", "bump_version.py"), "--task", tid, "--roadmap", roadmap,
                            "--title", title], cwd=repo, capture_output=True, text=True, timeout=240)
        found = re.search(r"version \S+ -> (\S+)", r.stdout or "")
        if r.returncode or not found:
            why = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
            return "version not given to %s: %s" % (tid, why[-1] if why else "bump_version failed")
        with open(os.path.join(lab, "logs", "auto-version.log"), "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (tid, found.group(1)))
        log = os.path.join(repo, "CHANGELOG.md")
        with open(log, encoding="utf-8", newline="") as f:
            text = f.read()
        with open(log, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(PLACEHOLDER, "- [%s] %s" % (kind, title), 1))
        news = os.path.join(repo, "tools", "build_whats_new.py")
        if os.path.isfile(news):
            subprocess.run([sys.executable, news], cwd=repo, capture_output=True, timeout=60)
        return "%s is version %s" % (tid, found.group(1))
    except Exception as e:   # the close must never fail because of the version
        return "version not given to %s: %s" % (tid, str(e)[:120])
