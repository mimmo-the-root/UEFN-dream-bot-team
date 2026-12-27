#!/usr/bin/env python3
"""T-1010: package and task numbers above 999 are read whole (after: 1014 is not 101)."""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import relay_after  # noqa: E402

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


fn = [f for n, f in vars(relay_after).items() if callable(f) and "after" in n and getattr(f, "__module__", "") == "relay_after"]
check("after: 1014, 062 is read whole", any(f("1014, 062") == ["1014", "062"] for f in fn))
# no hook or tool that reads T-, B- or after: ids may stop at three digits again
for base in (HOOKS, os.path.join(ROOT, "tools"), os.path.join(ROOT, "user-level-hooks")):
    for name in sorted(os.listdir(base)):
        if name.endswith((".py", ".html")):
            with open(os.path.join(base, name), encoding="utf-8", errors="replace") as fh:
                if re.search(r"\\d\{3\}", fh.read()):
                    check("%s has no exactly-three-digits pattern" % name, False)
print("OK test_ids_above_999" if not fails else "%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
