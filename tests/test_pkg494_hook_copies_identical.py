#!/usr/bin/env python3
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATE = os.path.join(ROOT, "project-template", "Claude", "hooks")
LAB = os.environ.get("UEFN_LAB")
FILES = ("relay_plan.py", "relay_lease.py", "cod_activity.py")

fails = []
if not LAB or not os.path.isdir(os.path.join(LAB, "hooks")):
    print("SKIP pkg-494 hook copies: UEFN_LAB with hooks/ is not set")
    sys.exit(0)
for name in FILES:
    a = os.path.join(TEMPLATE, name)
    b = os.path.join(LAB, "hooks", name)
    if not os.path.isfile(a) or not os.path.isfile(b):
        fails.append("missing copy: " + name)
    elif open(a, "rb").read() != open(b, "rb").read():
        fails.append("template and lab copies differ: " + name)

if fails:
    print("FAIL test_pkg494_hook_copies_identical")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg-494 hook copies are byte-identical")
