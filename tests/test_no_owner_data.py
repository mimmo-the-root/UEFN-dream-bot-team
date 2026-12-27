#!/usr/bin/env python3
"""T-897: the public repo holds no owner data.

1. The owner's internal folders (plan/, Claude/, "Claude outputs/") are never tracked.
2. No tracked file (content or path) holds a forbidden name. The names are NOT written here: they are read from the git-ignored
   file .owner-names (one literal per line, '#' comments), in this checkout or in the main checkout of a worktree.
   Without that file (a fresh clone, CI) only check 1 runs.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def git(*args):
    return subprocess.check_output(["git"] + list(args), cwd=ROOT).decode("utf-8", "replace")


def norm(text):
    return re.sub(r"\\+", "/", text).lower()


def names_file():
    common = os.path.abspath(os.path.join(ROOT, git("rev-parse", "--git-common-dir").strip()))
    for base in (ROOT, os.path.dirname(common)):
        p = os.path.join(base, ".owner-names")
        if os.path.isfile(p):
            return p
    return ""


def main():
    if not os.path.exists(os.path.join(ROOT, ".git")):
        print("SKIP test_no_owner_data: not a git checkout")
        return 0
    tracked = [f for f in git("ls-files", "-z").split("\0") if f]
    bad = ["%s: internal folder, must not be tracked" % f for f in tracked if f.startswith(("plan/", "Claude/", "Claude outputs/"))]
    path = names_file()
    if path:
        with open(path, encoding="utf-8") as fh:
            names = [norm(x.strip()) for x in fh if x.strip() and not x.startswith("#")]
        for f in tracked:
            full = os.path.join(ROOT, f)
            text = norm(f)
            if os.path.isfile(full):
                with open(full, "rb") as fh:
                    text += "\n" + norm(fh.read().decode("utf-8", "replace"))
            # the value is never printed: only the file and the line number of the local list
            bad += ["%s: holds name #%d of .owner-names" % (f, i + 1) for i, n in enumerate(names) if n in text]
    else:
        print("note: no .owner-names here, names not checked")
    if bad:
        print("FAIL test_no_owner_data: %d finding(s)" % len(bad))
        for line in bad[:40]:
            print("  " + line)
        return 1
    print("OK test_no_owner_data")
    return 0


if __name__ == "__main__":
    sys.exit(main())
