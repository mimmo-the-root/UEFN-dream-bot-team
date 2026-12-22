#!/usr/bin/env python3
"""reconcile.py - T-839: the keeper, not the worker, finishes the paperwork of a package.

reconcile(lab) runs once per guardian cycle:
  1. a requeued package whose work is already done goes to relay/done/ (never claimed again);
  2. a task whose package just reached done/, or whose ROADMAP row says it waits for the reviewers gate, gets ONE gate package.
The packages already in done/ on the first run are only remembered: history gets no gates. Stdlib only."""
import json
import os
import re
import time

import relay_lease as rl

FOLDERS = ("inbox", "running", "later", "done", "abandoned", "outbox", "withdrawn", "archive")
OPEN_FOLDERS = ("inbox", "running", "later")
GATE_RE = re.compile(r"^kind:\s*gate\b", re.M | re.I)


def _names(lab, folder):
    try:
        return sorted(n for n in os.listdir(os.path.join(lab, "relay", folder)) if n.endswith(".md") and n != "README.md")
    except OSError:
        return []


def _text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write_atomic(path, text):
    """A reader sees the whole file or none: write beside it (not '.md', so no worker takes it), then rename."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def rows(lab):
    """{'T-NNN': status cell} from the ROADMAP table."""
    out = {}
    for ln in _text(os.path.join(lab, "docs", "ROADMAP.md")).splitlines():
        cells = [c.strip() for c in ln.split("|")]
        if len(cells) > 3 and re.match(r"T-\d+$", cells[1]):
            out[cells[1]] = cells[3]
    return out


def has_gate(lab, tid):
    for folder in OPEN_FOLDERS + ("done", "abandoned"):
        for n in _names(lab, folder):
            text = _text(os.path.join(lab, "relay", folder, n))
            if GATE_RE.search(text) and re.search(r"\b%s\b" % tid, text):
                return True
    return False


def next_number(lab):
    nums = [0]
    for folder in FOLDERS:
        nums += [int(m.group(0)) for m in (re.match(r"\d+", n) for n in _names(lab, folder)) if m]
    return max(nums) + 1


def make_gate(lab, tid, after, now=None):
    num = next_number(lab)
    name = "%d-t-%s-gate.md" % (num, tid[2:])
    body = ("id: pkg-%d\ntitle: [Cod] Gate for %s\nrisk: low\nneeds_owner: no\nneeds_mcp: no\n"
            "do: The work of %s is finished; do not redo it. TASK STATUS (mandatory): first python Claude/hooks/task_status.py %s \"In progress\" \"gate running\" --pct 90. Run its tests, then intent-reviewer and compliance-reviewer. "
            "If both PASS, planner-docs marks the ROADMAP row Done; if not, planner-docs writes the reason in the row.\n"
            "report: verdict, tests run, max 5 lines\napproved: yes\nparallel: no\n%sworker: cod\nexecutor: cod\nagent: coder\nkind: gate\n"
            % (num, tid, tid, tid, ("after: %s\n" % after) if after else ""))
    inbox = os.path.join(lab, "relay", "inbox")
    os.makedirs(inbox, exist_ok=True)
    write_atomic(os.path.join(inbox, name), body)
    rl._night_log(lab, name, "gate", "gate package queued for %s" % tid, now)
    return name


def ensure_gates(lab, now=None):
    state_path = os.path.join(lab, "logs", "reconcile-state.json")
    done = _names(lab, "done")
    try:
        with open(state_path, encoding="utf-8") as f:
            seen = set(json.load(f)["seen"])
    except (OSError, ValueError, KeyError, TypeError):
        seen = set(done)
    status = rows(lab)
    wanted = {}   # task id -> package number it waits for
    for n in done:
        if n not in seen and rl.task_id(n) and not GATE_RE.search(_text(os.path.join(lab, "relay", "done", n))):
            wanted[rl.task_id(n)] = rl.pkg_key(n)
    for tid, cell in status.items():
        if "waits for the reviewers gate" in cell.lower():
            wanted.setdefault(tid, "")
    open_tasks = {rl.task_id(n) for folder in OPEN_FOLDERS for n in _names(lab, folder)}
    made = []
    for tid, after in sorted(wanted.items()):
        cell = status.get(tid, "").lower()
        if not cell or cell.startswith(("done", "blocked")) or tid in open_tasks or has_gate(lab, tid):
            continue
        made.append(make_gate(lab, tid, after, now))
    write_atomic(state_path, json.dumps({"seen": done}))
    return made


def reconcile(lab, now=None):
    now = time.time() if now is None else now
    out = [m for m in (rl.close_if_done(lab, n, now) for folder in ("inbox", "later") for n in _names(lab, folder)) if m]
    return out + ["queued %s" % n for n in ensure_gates(lab, now)]
