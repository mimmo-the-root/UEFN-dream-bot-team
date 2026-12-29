#!/usr/bin/env python3
"""contrib_translation.py - check of one proposed translation fix (contributions/translations/<language>/<t-id>/<handle>.json).

CLI: contrib_translation.py <file>..., run from the folder that holds contributions/. The catalogs and manual pages it compares
with are those next to THIS script (in the pull request check: the base commit, never the pull request)."""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import translation_screen as T  # noqa: E402

MAX_BYTES = 20000


def load(path):
    if os.path.getsize(path) > MAX_BYTES:
        raise ValueError("file too large")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        rel = os.path.relpath(p, os.getcwd()).replace("\\", "/")
        try:
            e = T.validate(load(p), os.path.splitext(os.path.basename(p))[0], rel, ROOT)
        except (OSError, ValueError, RecursionError) as ex:
            e = ["file: %s" % ex]
        for m in e:
            print("%s: %s" % (rel, m))
        bad += bool(e)
    sys.exit(1 if bad else 0)
