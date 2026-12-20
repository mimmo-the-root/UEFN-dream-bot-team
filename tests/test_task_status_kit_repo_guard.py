#!/usr/bin/env python3
"""T-guard: task_status.py refuses to run from inside the kit repository (a copy in <kit repo>/Claude/hooks wrote
<kit repo>/Claude/docs/ROADMAP.md) and still works in a normal lab. Temp folders only; the real repo is never touched."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, "project-template", "Claude", "hooks", "task_status.py")
fails = []


def check(name, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + name + ((" | " + str(detail)) if not ok and detail else ""))
    if not ok:
        fails.append(name)


def make(root, repo_markers):
    hooks = os.path.join(root, "Claude", "hooks")
    os.makedirs(hooks)
    for n in ("task_status.py", "docs_lint.py", "status_words.py"):
        shutil.copy(os.path.join(os.path.dirname(SRC), n), os.path.join(hooks, n))
    if repo_markers:
        os.makedirs(os.path.join(root, "project-template"))
        os.makedirs(os.path.join(root, "tools"))
        open(os.path.join(root, "tools", "pipeline_guardian.py"), "w").write("# marker\n")
    return os.path.join(hooks, "task_status.py")


def run(script):
    return subprocess.run([sys.executable, script, "T-001", "In progress", "n", "--pct", "10"], capture_output=True, text=True, timeout=60, cwd=os.path.dirname(script))


# 1. a copy inside a folder with the kit repo markers: refused, nothing is created
repo = tempfile.mkdtemp(prefix="tsguard_repo_")
r = run(make(repo, True))
check("copy inside the kit repo is refused (exit 3)", r.returncode == 3 and "kit repository" in r.stdout, r.stdout + r.stderr)
check("no docs folder and no ROADMAP.md created in the repo", not os.path.exists(os.path.join(repo, "Claude", "docs")))
check("no logs created in the repo", not os.path.exists(os.path.join(repo, "Claude", "logs")))

# 2. a normal lab still works
lab = tempfile.mkdtemp(prefix="tsguard_lab_")
script = make(lab, False)
os.makedirs(os.path.join(lab, "Claude", "docs"))
with open(os.path.join(lab, "Claude", "docs", "ROADMAP.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# Roadmap\n\n| ID | Task | Status |\n|---|---|---|\n| T-001 | fake | To do |\n")
r = run(script)
txt = open(os.path.join(lab, "Claude", "docs", "ROADMAP.md"), encoding="utf-8").read()
check("a normal lab flips the row", r.returncode == 0 and "In progress" in txt, r.stdout + r.stderr)

# 3. the template copy itself still runs where it is (project-template/Claude/hooks has no repo markers above it)
check("the template path is not mistaken for the repo", not os.path.isfile(os.path.join(ROOT, "project-template", "tools", "pipeline_guardian.py")))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
