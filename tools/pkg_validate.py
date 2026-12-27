#!/usr/bin/env python3
"""Validate a package command file: template fields plus the small-package contract.

Usage: python tools/pkg_validate.py <file> [<file> ...]
Prints PASS <file> for an accepted package; prints the failures and exits 1 otherwise.
"""
import contextlib
import io
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from check_template import check as check_template
from validate_package import parse_fields

FILES_RE = re.compile(r"Files \(at most 5\):\s*(.*?)\.\s*Acceptance command:", re.I)
AFTER_RE = re.compile(r"^\d{3,}(?:\s*,\s*\d{3,})*$")


def validate(path):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ok = check_template(path)
    if not ok:
        print(buf.getvalue().strip())
        return False
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        print("FAIL %s: %s" % (path, e))
        return False
    fields = parse_fields(text)
    fails = []
    if fields.get("parallel") not in ("yes", "no"):
        fails.append("parallel must be yes or no")
    after = fields.get("after", "")
    if after and not AFTER_RE.match(after):
        fails.append("after must list package numbers only")
    if after and not fields.get("needs"):
        fails.append("a dependent package must name the artifact it needs")
    if fields.get("needs") and "Needs artifact:" not in fields.get("do", ""):
        fails.append("the needed artifact must also be named in do")
    if fields.get("do", "").count("Acceptance command:") != 1:
        fails.append("do must contain exactly one acceptance command")
    m = FILES_RE.search(fields.get("do", ""))
    if not m or not [p for p in m.group(1).split(",") if p.strip()]:
        fails.append("do must list the files of the package")
    elif len([p for p in m.group(1).split(",") if p.strip()]) > 5:
        fails.append("a package must not touch more than five files")
    if fails:
        print("FAIL %s" % path)
        for f in fails:
            print(" - %s" % f)
        return False
    print("PASS %s" % path)
    return True


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(_msg("pkg_validate.usage_python_tools_pkg_validate"))
        return 2
    return 0 if all(validate(p) for p in argv) else 1


if __name__ == "__main__":
    sys.exit(main())
