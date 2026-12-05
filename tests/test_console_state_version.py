#!/usr/bin/env python3
"""T-603 (1): the console shows the baseline version = release tip + build from RELEASE-BUILD.json."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import console_state as cs

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


def lab(build=None, kit="1.124.60"):
    root = tempfile.mkdtemp(prefix="cs-ver-")
    claude = os.path.join(root, "Claude")
    os.makedirs(os.path.join(claude, "plan"))
    with open(os.path.join(claude, "KIT-VERSION"), "w", newline="\n") as f:
        f.write(kit + "\n")
    if build is not None:
        with open(os.path.join(claude, "plan", "RELEASE-BUILD.json"), "w", newline="\n") as f:
            f.write(build if isinstance(build, str) else json.dumps(build))
    return claude


b = cs.baseline_version(lab({"base": "1.124.60", "build": 9, "tip": "4c45ebf", "branch": "r1/pkg-473", "result": "skipped"}))
check("shows base + build + tip", b["text"] == "1.124.60 build 9 · tip 4c45ebf", b)
check("fields are separate", (b["base"], b["build"], b["tip"]) == ("1.124.60", 9, "4c45ebf"), b)
check("known", b["known"] is True, b)

b = cs.baseline_version(lab({"base": "1.124.60", "build": 9, "tip": "4c45ebf0123456789"}))
check("tip is shortened to 7", b["tip"] == "4c45ebf", b)

b = cs.baseline_version(lab())
check("missing file: falls back to the kit version, says tip unknown, not a fake tip", b["text"] == "1.124.60 · build and tip unknown" and b["known"] is False, b)

b = cs.baseline_version(lab("{broken json"))
check("broken file: same fallback, no crash", b["known"] is False and b["text"].startswith("1.124.60"), b)

b = cs.baseline_version(lab({"base": "1.124.60", "tip": "abc1234"}))
check("no build number: no 'build None'", "None" not in b["text"] and b["text"] == "1.124.60 · tip abc1234", b)

b = cs.baseline_version(os.path.join(tempfile.mkdtemp(prefix="cs-ver-empty-"), "Claude"))
check("no folder at all: unknown, no crash", b["known"] is False and "unknown" in b["text"], b)

print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
