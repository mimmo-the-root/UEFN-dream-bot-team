#!/usr/bin/env python3
"""The 'Planned' roadmap status: package queued in the relay, waiting for a slot (accepted by lint, task_status, open_tasks)."""
import os, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)
import docs_lint, task_status, open_tasks
assert docs_lint.TASK_OK.match("Planned - package 345 queued"), "docs_lint rejects Planned"
assert "Planned" in task_status.OK and task_status.RANK["In progress"] < task_status.RANK["Planned"] < task_status.RANK["To do"] < task_status.RANK["Done"]
assert task_status.bucket("Planned - package in relay/later") == "Planned"
assert "Planned" in open_tasks.OPEN
src = open(os.path.join(root, "tools", "orchestrate.py"), encoding="utf-8").read()
assert '("to do", "planned")' in src and '"Planned": 0' in src
print("test_planned_status: ok")
