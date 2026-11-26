"""T-207: a release close creates one valid docs package and the standing rule reaches the planner."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
HEAD = "| ID | Task | Status | Acceptance | Prio | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


def make_lab():
    lab = tempfile.mkdtemp()
    os.makedirs(os.path.join(lab, "docs"))
    os.makedirs(os.path.join(lab, "plan"))
    for sub in ("inbox", "running", "later", "done", "outbox"):
        os.makedirs(os.path.join(lab, "relay", sub))
    rows = [
        "| T-001 | done one | Done | acc | P1 | P0-R1 | feature | src |\n",
        "| T-002 | done two | Done | acc | P1 | P0-R1 | feature | src |\n",
        "| T-003 | next task | To do | acc | P1 | P0-R2 | feature | src |\n",
    ]
    with open(os.path.join(lab, "docs", "ROADMAP.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(HEAD + "".join(rows))
    return lab


def run(lab, *extra):
    return subprocess.run([sys.executable, os.path.join(TOOLS, "orchestrate.py"), "--lab", lab,
                           "--repo", os.path.join(lab, "fake-repo"), "--integrate-cmd", "", *extra],
                          capture_output=True, text=True, cwd=ROOT, timeout=120)


def docs_packages(lab):
    return [n for n in os.listdir(os.path.join(lab, "relay", "inbox")) if "t-207" in n.lower() and "docs" in n.lower()]


lab = make_lab()
r = run(lab)
check("fake close: orchestrator exits 0", r.returncode == 0, r.stderr + r.stdout)
names = docs_packages(lab)
check("fake close: creates one docs package", len(names) == 1, str(names))
path = os.path.join(lab, "relay", "inbox", names[0]) if names else ""
text = open(path, encoding="utf-8").read() if path else ""
for field in ("worker: opencode", "executor: opencode", "agent: docs-librarian", "kind: docs", "release: P0-R1"):
    check("package field: %s" % field, field in text, text[:300])
check("package has five-line report", "report: max 5 lines:" in text, text[:400])
check("planner does not write release docs", "planner never writes release docs" in text, text[:400])
check("validator accepts docs package", os.path.isfile(path) and subprocess.run(
    [sys.executable, os.path.join(TOOLS, "pkg_validate.py"), path], capture_output=True, text=True).returncode == 0)
r = run(lab)
check("fake close: second run does not duplicate", len(docs_packages(lab)) == 1 and r.returncode == 0, str(docs_packages(lab)))
fb = open(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md"), encoding="utf-8").read()
check("release marker stays once", fb.count("RELEASE P0-R1 READY") == 1, fb[-300:])

prompt = open(os.path.join(ROOT, "user-level-agents", "planner-docs.md"), encoding="utf-8").read()
check("planner prompt carries the rule", "planner never writes release docs" in prompt and "five-line report" in prompt)
tocod = open(os.path.join(ROOT, "project-template", "Claude", "plan", "TO-COD.md"), encoding="utf-8").read()
check("TO-COD carries the standing rule", tocod.startswith("id:") and "## STANDING" in tocod and "planner only verifies the five-line report" in tocod)

r = subprocess.run([sys.executable, os.path.join(TOOLS, "pkg_split.py"), lab, "--docs-release", "P0-R2", "--dry-run", "--json"],
                   capture_output=True, text=True, cwd=ROOT, timeout=60)
data = json.loads(r.stdout) if r.returncode == 0 else {}
check("CLI dry run reports a docs package without writing", r.returncode == 0 and data.get("created") is False
      and data.get("release") == "P0-R2" and len(docs_packages(lab)) == 1, r.stdout + r.stderr)

print(("PASS " if not fails else "FAIL ") + "standalone docs package per release" + ("" if not fails else ": " + "; ".join(fails)))
sys.exit(1 if fails else 0)
