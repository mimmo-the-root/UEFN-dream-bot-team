"""The task Cod works on goes In progress and its % rises by itself (hook task_progress_auto.py); never Done, never down, max 2 in progress."""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "project-template", "Claude", "hooks")

def check(what, ok):
    print(("PASS " if ok else "FAIL ") + what)
    assert ok, what

lab = tempfile.mkdtemp()
hooks = os.path.join(lab, "Claude", "hooks"); docs = os.path.join(lab, "Claude", "docs")
os.makedirs(hooks); os.makedirs(docs)
for f in os.listdir(SRC):
    if f.endswith(".py"):
        shutil.copy(os.path.join(SRC, f), hooks)
ROAD = os.path.join(docs, "ROADMAP.md")
open(ROAD, "w", encoding="utf-8").write("""# ROADMAP

## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release |
|----|---------|--------|---------------------|----------|---------|
| T-001 | First | To do | works | MVP | P0-R1 |
| T-002 | Second | To do | works | MVP | P0-R1 |
| T-003 | Third | To do | works | MVP | P0-R1 |
""")

def fire(ev):
    ev.setdefault("hook_event_name", "PostToolUse")
    subprocess.run([sys.executable, os.path.join(hooks, "task_progress_auto.py")], input=json.dumps(ev), text=True, capture_output=True, timeout=60)
    t = open(ROAD, encoding="utf-8").read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^\|\s*(T-\d+)\s*\|[^|]*\|([^|]*)\|", t, re.M)}

st = fire({"tool_name": "Agent", "hook_event_name": "PreToolUse", "tool_input": {"description": "Implement HackingManager (T-001)"}})
check("dispatch naming T-001 -> In progress 10%", st["T-001"].startswith("In progress") and "10%" in st["T-001"])
check("active task file says T-001", open(os.path.join(docs, ".active-task")).read().strip() == "T-001")

st = fire({"tool_name": "Write", "tool_input": {"file_path": "C:\\p\\Content\\Scripts\\hacking_manager.verse"}})
check(".verse written -> 30%", "30%" in st["T-001"])
st = fire({"tool_name": "Bash", "tool_input": {"command": "echo hi"}, "tool_response": {}})
check("an unrelated command changes nothing", "30%" in st["T-001"])
st = fire({"tool_name": "Write", "tool_input": {"file_path": "x/test_hacking.verse"}})
check("test file written -> 60%", "60%" in st["T-001"])
st = fire({"tool_name": "Write", "tool_input": {"file_path": "x/other.verse"}})
check("the percentage never goes down", "60%" in st["T-001"])
st = fire({"tool_name": "Bash", "tool_input": {"command": "python tests/run_all.py"}, "tool_response": {}})
check("passing tests -> 80%", "80%" in st["T-001"])
check("never Done, never 100%", "Done" not in st["T-001"] and "100%" not in st["T-001"])
check("other tasks untouched", st["T-002"] == "To do" and st["T-003"] == "To do")

fire({"tool_name": "Agent", "hook_event_name": "PreToolUse", "tool_input": {"description": "Do T-002"}})
st = fire({"tool_name": "Agent", "hook_event_name": "PreToolUse", "tool_input": {"description": "Do T-003"}})
check("at most 2 tasks In progress", st["T-003"] == "To do" and st["T-002"].startswith("In progress"))
print("ok task_progress_auto")
