#!/usr/bin/env python3
"""T-1050: closing a task as Done gives it a kit version by itself. A stand-in kit folder, never the real one."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")

BUMP = '''import os, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
if os.path.exists(os.path.join(root, "FAIL")):
    print("bump_version: broken on purpose"); sys.exit(2)
a = sys.argv[1:]; task = a[a.index("--task") + 1]; title = a[a.index("--title") + 1]
open(os.path.join(root, "calls.txt"), "a").write(task + "\\n")
p = os.path.join(root, "CHANGELOG.md")
c = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(c.replace("# Changelog\\n\\n", "# Changelog\\n\\n## v1.2.3 - %s\\n\\n- [other] **Notes to write.** Replace this line.\\n\\n" % title))
print("version 1.2.2 -> 1.2.3 in 1 file(s)")
'''
ROADMAP = """# Roadmap

| ID | Task | Status | Acceptance | Priority | Release | Kind | Source |
|---|---|---|---|---|---|---|---|
| T-001 | [R1][Cod] The kit says hello | To do | Done-when: it does | P0 | P0-R1 | feature | Owner |
| T-002 | [R1][Cod] A crash is gone | To do | Done-when: it is | P0 | P0-R1 | bug | Owner |
"""
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make():
    tmp = tempfile.mkdtemp(prefix="t1050-")
    kit = os.path.join(tmp, "kit")
    os.makedirs(os.path.join(kit, "tools"))
    open(os.path.join(kit, "tools", "bump_version.py"), "w").write(BUMP)
    open(os.path.join(kit, "CHANGELOG.md"), "w", encoding="utf-8").write("# Changelog\n\n")
    lab = os.path.join(tmp, "Claude")
    shutil.copytree(HOOKS, os.path.join(lab, "hooks"), ignore=shutil.ignore_patterns("__pycache__", "_bak*"))
    os.makedirs(os.path.join(lab, "docs"))
    os.makedirs(os.path.join(lab, "logs"))
    open(os.path.join(lab, "docs", "ROADMAP.md"), "w", encoding="utf-8").write(ROADMAP)
    return tmp, kit, lab


def close(kit, lab, tid):
    env = dict(os.environ, UEFN_KIT_REPO=kit)
    r = subprocess.run([sys.executable, os.path.join(lab, "hooks", "task_status.py"), tid, "Done", "ok", "--gate-pass"],
                       capture_output=True, text=True, env=env, timeout=120)
    return r.stdout + r.stderr


def read(*p):
    path = os.path.join(*p)
    return open(path, encoding="utf-8").read() if os.path.isfile(path) else ""


# a game project (no lab marker) never touches the kit
tmp, kit, lab = make()
close(kit, lab, "T-001")
check("a project that is not the kit's lab does not bump", read(kit, "calls.txt") == "")

tmp, kit, lab = make()
open(os.path.join(lab, "LAB-PROJECT.txt"), "w").write("lab")
out = close(kit, lab, "T-001")
log = read(kit, "CHANGELOG.md")
check("closing a task bumps once", read(kit, "calls.txt") == "T-001\n", out)
check("the bullet comes from the task, no placeholder", "- [feature] The kit says hello" in log and "Notes to write" not in log, log)
close(kit, lab, "T-001")
check("a second close does not bump again", read(kit, "calls.txt") == "T-001\n")
close(kit, lab, "T-002")
check("a bug is written as a fix", "- [fix] A crash is gone" in read(kit, "CHANGELOG.md"))

tmp, kit, lab = make()
open(os.path.join(lab, "LAB-PROJECT.txt"), "w").write("lab")
open(os.path.join(kit, "FAIL"), "w").write("")
out = close(kit, lab, "T-001")
check("a failed bump still closes the task and says why",
      "| Done" in read(lab, "docs", "ROADMAP.md") and "broken on purpose" in out, out)

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
