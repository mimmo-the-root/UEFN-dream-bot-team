#!/usr/bin/env python3
"""Tests for tools/pkg_split.py and tools/pkg_validate.py with temp lab dirs only."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)
import pkg_split
import pkg_validate

fails = []


def ok(condition, message):
    if not condition:
        fails.append(message)


def lab_with(rows):
    lab = tempfile.mkdtemp()
    os.makedirs(os.path.join(lab, "docs"))
    os.makedirs(os.path.join(lab, "relay", "later"))
    header = "| Task | Title | Status | Acceptance | Priority | Release | Kind | Note |\n"
    with open(os.path.join(lab, "docs", "ROADMAP.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(header + "\n".join(rows) + "\n")
    return lab


def row(tid, title, status="To do", release="P0-R13", accept=""):
    return "| T-%d | %s | %s - planned | %s | P1 | %s | feature | test |" % (tid, title, status, accept, release)


rows = [
    row(901, "Add tools/one.py and tests/test_one.py; run python tests/test_one.py", accept="python tests/test_one.py"),
    row(902, "Write docs/quick.md; run python tools/check_template.py docs/quick.md", accept="python tools/check_template.py docs/quick.md"),
    row(903, "Use tools/one.py to write tools/two.py and tests/test_two.py; run python tests/test_two.py", accept="python tests/test_two.py"),
    row(904, "Add tools/old.py; run python tests/run_all.py"),
    row(905, "Add tools/done.py; run python tests/run_all.py", status="Done"),
    row(906, "Add tools/next.py; run python tests/run_all.py", release="P0-R14"),
    row(907, "Explain the plan clearly to the owner", accept="no command given"),
    row(908, "Add tools/a.py, tools/b.py, tools/c.py, tools/d.py, tools/e.py, tools/f.py; run python tests/run_all.py"),
]
lab = lab_with(rows)
with open(os.path.join(lab, "relay", "later", "900-t-904-existing.md"), "w", encoding="utf-8") as fh:
    fh.write("id: pkg-900\n")

rep = pkg_split.generate(lab)
ok(rep["active"] == "P0-R13", "active release: %s" % rep["active"])
ok(rep["tasks"] == ["T-901", "T-902", "T-903", "T-907", "T-908"], "tasks split: %s" % rep["tasks"])
ok(len(rep["packages"]) == 5, "package count: %s" % len(rep["packages"]))
ok(rep["written"] is True, "packages were not written")
ok(len(rep["nofit"]) == 1 and "NOFIT: T-907" in rep["nofit"][0] and "SPLIT:" in rep["nofit"][0],
   "NOFIT missing: %s" % rep["nofit"])

by_task = {}
for p in rep["packages"]:
    by_task.setdefault(p["task"], []).append(p)
ok(len(by_task.get("T-901", [])) == 1 and len(by_task.get("T-902", [])) == 1, "independent tasks made one package each")
ok(len(by_task.get("T-908", [])) == 2, "six-file task should be split in two")
first = by_task["T-901"][0]
second = by_task["T-902"][0]
dep = by_task["T-903"][0]
for p in (first, second):
    ok(p["parallel"] == "yes" and p["after"] == [] and p["needs"] == [], "independent package not parallel: %s" % p)
ok(dep["parallel"] == "yes", "dependent package must still be parallel by default")
ok(dep["after"] == [first["id"].replace("pkg-", "")] or dep["after"] == ["%03d" % int(first["id"].split("-")[1])],
   "dependent after: %s" % dep["after"])
ok("tools/one.py" in dep["needs"], "dependent package does not name its artifact: %s" % dep["needs"])
ok("tools/one.py" in first["artifact"], "creator package does not name the artifact: %s" % first["artifact"])
for p in rep["packages"]:
    ok(len(p["files"]) <= 5, "too many files: %s" % p["id"])
    ok(len(p["acceptance"].splitlines()) == 1, "not one acceptance command: %s" % p["id"])
    path = os.path.join(lab, "relay", "later", os.path.basename(p["file"]))
    ok(os.path.isfile(path), "package not written: %s" % p["file"])
    if not os.path.isfile(path):
        continue
    text = open(path, encoding="utf-8").read()
    ok("\r" not in text, "CRLF in %s" % p["file"])
    ok(pkg_validate.validate(path), "validator rejected %s" % p["file"])

paths = [os.path.join(lab, "relay", "later", os.path.basename(p["file"])) for p in rep["packages"]]
proc = subprocess.run([sys.executable, os.path.join(TOOLS, "pkg_validate.py")] + paths,
                      capture_output=True, text=True, timeout=30)
ok(proc.returncode == 0 and proc.stdout.count("PASS ") == len(paths),
   "pkg_validate CLI: %s %s" % (proc.returncode, proc.stdout))

dry = lab_with(rows)
with open(os.path.join(dry, "relay", "later", "900-t-904-existing.md"), "w", encoding="utf-8") as fh:
    fh.write("id: pkg-900\n")
proc = subprocess.run([sys.executable, os.path.join(TOOLS, "pkg_split.py"), dry, "--dry-run", "--json"],
                      capture_output=True, text=True, timeout=30)
ok(proc.returncode == 0, "pkg_split CLI failed: %s" % (proc.stdout + proc.stderr))
data = json.loads(proc.stdout)
ok(len(data["packages"]) == 5, "dry-run package count: %s" % len(data["packages"]))
ok(os.listdir(os.path.join(dry, "relay", "later")) == ["900-t-904-existing.md"], "dry-run wrote files")

if fails:
    print("FAIL test_pkg_split")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg_split and pkg_validate")
