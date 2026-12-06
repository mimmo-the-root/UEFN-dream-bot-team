"""Done comes only after BOTH reviewers passed (hook task_gate_auto.py); a warning when a task at 80%+ was left without them."""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "project-template", "Claude", "hooks")

def check(what, ok):
    print(("PASS " if ok else "FAIL ") + what)
    assert ok, what

lab = tempfile.mkdtemp()
hooks = os.path.join(lab, "Claude", "hooks"); docs = os.path.join(lab, "Claude", "docs"); logs = os.path.join(lab, "Claude", "logs")
for d in (hooks, docs, logs): os.makedirs(d)
for f in os.listdir(SRC):
    if f.endswith(".py"): shutil.copy(os.path.join(SRC, f), hooks)
ROAD = os.path.join(docs, "ROADMAP.md"); LOG = os.path.join(logs, "agent-console.jsonl")
open(ROAD, "w", encoding="utf-8").write("""# ROADMAP

## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release |
|----|---------|--------|---------------------|----------|---------|
| T-001 | First | In progress - 80% - auto | works | MVP | P0-R1 |
| T-002 | Second | To do | works | MVP | P0-R1 |
""")

def status():
    t = open(ROAD, encoding="utf-8").read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^\|\s*(T-\d+)\s*\|[^|]*\|([^|]*)\|", t, re.M)}

def log(*rows):
    with open(LOG, "a", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r) + "\n")

def gate():
    return subprocess.run([sys.executable, os.path.join(hooks, "task_gate_auto.py")], input="{}", text=True, capture_output=True, timeout=60)

gate(); check("no reviewer lines: nothing changes", status()["T-001"].startswith("In progress"))
log({"agent": "compliance-reviewer", "event": "verdict", "result": "pass", "task": "T-001"})
gate(); check("compliance pass alone does not close the task", status()["T-001"].startswith("In progress"))
log({"agent": "intent-reviewer", "event": "stop", "desc": "intent-review T-001 HackingManager"}, {"agent": "intent-reviewer", "event": "verdict", "result": "reject", "task": "T-001"})
gate(); check("an intent-reviewer reject keeps it open", status()["T-001"].startswith("In progress"))
log({"agent": "intent-reviewer", "event": "verdict", "result": "pass", "task": "T-001"})
r = gate()
check("both reviewers passed -> Done", status()["T-001"].startswith("Done"))
check("the owner is told", "T-001" in r.stdout and "systemMessage" in r.stdout)
check("another task is untouched", status()["T-002"] == "To do")

# warning when work starts elsewhere with an ungated 80% task
open(ROAD, "w", encoding="utf-8").write("""# ROADMAP

## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release |
|----|---------|--------|---------------------|----------|---------|
| T-002 | Second | In progress - 85% - auto | works | MVP | P0-R1 |
| T-003 | Third | To do | works | MVP | P0-R1 |
""")
open(LOG, "w").write("")
ev = {"tool_name": "Agent", "hook_event_name": "PreToolUse", "tool_input": {"description": "Implement T-003"}}
r = subprocess.run([sys.executable, os.path.join(hooks, "task_progress_auto.py")], input=json.dumps(ev), text=True, capture_output=True, timeout=60)
check("starting T-003 while T-002 is at 85% without reviewers warns", "T-002" in r.stdout and "reviewer" in r.stdout)
print("ok task_gate_auto")
