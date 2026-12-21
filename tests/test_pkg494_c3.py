#!/usr/bin/env python3
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)

import relay_lease

fails = []
source = open(os.path.join(HOOKS, "relay_lease.py"), encoding="utf-8").read()
lines = source.splitlines()
start = next((i for i, ln in enumerate(lines) if ln.startswith("def _requeue(")), -1)
end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("def ")), len(lines)) if start >= 0 else -1
body = "\n".join(lines[start:end]) if start >= 0 else ""
outside = source.replace(body, "")
# T-808: close_package() moves a FINISHED package running/ -> done/ (never back to the queue); it is the only other mover
cstart = next((i for i, ln in enumerate(lines) if ln.startswith("def close_package(")), -1)
cend = next((i for i in range(cstart + 1, len(lines)) if lines[i].startswith("def ")), len(lines)) if cstart >= 0 else -1
outside = outside.replace("\n".join(lines[cstart:cend]), "") if cstart >= 0 else outside
needle = 'os.replace(os.path.join(relay, "running"'
if body.count(needle) < 1 or needle in outside:
    fails.append("running/ packages are moved outside relay_lease._requeue()")

with tempfile.TemporaryDirectory() as lab:
    relay = os.path.join(lab, "relay")
    os.makedirs(os.path.join(relay, "running"), exist_ok=True)
    os.makedirs(os.path.join(relay, "inbox"), exist_ok=True)
    os.makedirs(os.path.join(relay, "lease"), exist_ok=True)
    os.makedirs(os.path.join(relay, "abandoned"), exist_ok=True)
    os.makedirs(os.path.join(lab, "plan"), exist_ok=True)

    with open(os.path.join(relay, "running", "602-a.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("worker: cod\n")
    relay_lease._requeue(lab, "602-a.md", {"state": "running", "attempt": 1}, 1000.0, "test")
    if os.path.exists(os.path.join(relay, "running", "602-a.md")):
        fails.append("first requeue left the package in running/")
    if not os.path.exists(os.path.join(relay, "inbox", "602-a.md")):
        fails.append("first requeue did not return the package to inbox/")

    with open(os.path.join(relay, "running", "603-b.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("worker: cod\n")
    relay_lease._requeue(lab, "603-b.md", {"state": "running", "attempt": 3}, 1000.0, "test")
    if os.path.exists(os.path.join(relay, "running", "603-b.md")):
        fails.append("third requeue left the package in running/")
    if not os.path.exists(os.path.join(relay, "abandoned", "603-b.md")):
        fails.append("third requeue did not park the package in abandoned/")
    if not os.path.exists(os.path.join(relay, "abandoned", "603-b.reason.md")):
        fails.append("third requeue did not write the reason file")
    problems = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
    if not os.path.isfile(problems) or open(problems, encoding="utf-8").read().count("package 603-b") != 1:
        fails.append("third requeue did not write exactly one owner line")

if fails:
    print("FAIL test_pkg494_c3")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg-494 C3: _requeue is the sole mover out of running/")
