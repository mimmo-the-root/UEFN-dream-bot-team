#!/usr/bin/env python3
"""Automatic task progress (1.124.64): the owner sees WHICH task is running and HOW FAR it is, without relying on the model to remember.

A Claude Code hook (stdin = the hook JSON). It never blocks and always exits 0. Stdlib only. Switch off with UEFN_TASK_AUTO=0.
What it does, using Claude/hooks/task_status.py (the only writer of ROADMAP status cells):
  * A subagent dispatch whose description names a task ("... (T-001)")  -> that task is In progress, 10%, and becomes the active task.
  * Writing or editing a .verse file                                      -> 30%  (code written)
  * Writing or editing a test file (name has test/spec)                   -> 60%  (test written)
  * A passing test / verse-check command (Bash, exit ok)                  -> 80%  (test passing)
  * A dispatch whose description mentions the gate / review               -> 90%  (gate running)
Never sets 100% and never sets Done: that stays with the gate (task_status.py --gate-pass).
The percentage only goes up. At most 2 tasks are In progress at once. The active task is the one named by the dispatch, else the
one in Claude/docs/.active-task, else the only In progress row, else (nothing in progress yet) the first "To do" row of the table.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
ROAD = os.path.join(DOCS, "ROADMAP.md")
ACTIVE = os.path.join(DOCS, ".active-task")
TID = re.compile(r"\bT-\d{1,4}\b")
ROW = re.compile(r"^\|\s*(T-\d+)\s*\|([^|]*)\|([^|]*)\|", re.M)
MAX_IN_PROGRESS = 2


def rows(text):
    """[(id, status cell)] in table order."""
    return [(m.group(1), m.group(3).strip()) for m in ROW.finditer(text)]


def pct_of(cell):
    m = re.search(r"(\d{1,3})\s*%", cell)
    return int(m.group(1)) if m else 0


def is_prog(cell):
    return cell.lower().startswith("in progress")


def read(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return f.read()
    except OSError:
        return ""


def pick_task(rs, named):
    if named:
        return named
    cur = read(ACTIVE).strip()
    if TID.fullmatch(cur) and any(i == cur for i, _ in rs):
        return cur
    prog = [i for i, c in rs if is_prog(c)]
    if len(prog) == 1:
        return prog[0]
    if not prog:
        for i, c in rs:
            if c.lower().startswith("to do"):
                return i
    return ""


def classify(ev):
    """Returns (named task or '', milestone pct or None)."""
    tool = ev.get("tool_name") or ""
    ti = ev.get("tool_input") or {}
    if not isinstance(ti, dict):
        ti = {}
    if tool in ("Agent", "Task"):
        desc = "%s %s" % (ti.get("description") or "", (ti.get("prompt") or "")[:300])
        m = TID.search(desc)
        pct = 90 if re.search(r"\b(gate|review)\b", desc, re.I) else 10
        return (m.group(0) if m else ""), (pct if m else None)
    if tool in ("Write", "Edit", "MultiEdit"):
        p = str(ti.get("file_path") or "").replace("\\", "/").lower()
        base = p.rsplit("/", 1)[-1]
        if re.search(r"test|spec", base) and p.endswith((".verse", ".py", ".txt", ".md", ".json")):
            return "", 60
        if p.endswith(".verse"):
            return "", 30
        return "", None
    if tool == "Bash":
        cmd = str(ti.get("command") or "")
        resp = ev.get("tool_response")
        ok = True
        if isinstance(resp, dict):
            if resp.get("interrupted") or resp.get("is_error") or resp.get("error"):
                ok = False
        if ev.get("hook_event_name") == "PostToolUse" and ok and re.search(r"verse-check|run_all|pytest|test_\w+\.py|verse_check", cmd):
            return "", 80
    return "", None


def _warn_ungated(rs, named):
    """1.124.65: work starts on another task while a finished-looking one (80%+) never went through both reviewers: say so, close nothing."""
    try:
        import task_gate_auto
        ok = task_gate_auto.gated_tasks(task_gate_auto.events())
    except Exception:
        return
    late = [i for i, c in rs if i != named and is_prog(c) and pct_of(c) >= 80 and i not in ok]
    if late:
        print(json.dumps({"systemMessage": "%s is at 80%% or more but intent-reviewer and compliance-reviewer have not both passed for it: run them before starting %s (Done comes only after both PASS)." % (", ".join(late), named)}))


def main():
    if os.environ.get("UEFN_TASK_AUTO") == "0":
        return
    try:
        ev = json.load(sys.stdin)
    except (ValueError, OSError):
        return
    if not isinstance(ev, dict) or not os.path.isfile(ROAD):
        return
    named, pct = classify(ev)
    if pct is None:
        return
    rs = rows(read(ROAD))
    if named and ev.get("tool_name") in ("Agent", "Task"):
        _warn_ungated(rs, named)
    tid = pick_task(rs, named)
    if not tid:
        return
    cell = dict(rs).get(tid, "")
    if cell.lower().startswith(("done", "out of scope", "withdrawn", "ritirat", "cancelled", "canceled", "dropped", "blocked")):
        return
    cur = pct_of(cell) if is_prog(cell) else 0
    if is_prog(cell) and pct <= cur:
        return
    if not is_prog(cell) and sum(1 for _, c in rs if is_prog(c)) >= MAX_IN_PROGRESS:
        return
    note = "auto"
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "task_status.py"), tid, "In progress", note, "--pct", str(pct)],
                           capture_output=True, text=True, timeout=25)
        if r.returncode == 0:
            with open(ACTIVE, "w", encoding="utf-8") as f:
                f.write(tid)
    except (OSError, subprocess.SubprocessError):
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
