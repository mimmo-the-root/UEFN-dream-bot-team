#!/usr/bin/env python3
"""Closes a task when the gate the kit prescribes has really passed (1.124.65). A SubagentStop hook; never blocks, always exits 0. Stdlib only.

The gate (CLAUDE.md rule 13): intent-reviewer PASS, then compliance-reviewer PASS, then planner-docs marks Done. Nothing made sure the last step
happened (Cod went on to the next task and the finished one stayed In progress). This hook reads Claude/logs/agent-console.jsonl, where the
reviewers write their own "verdict" lines, and for every task that is not Done yet:
  * compliance-reviewer's latest verdict is pass, AND intent-reviewer ran for the task (a verdict, or a start/stop line naming it) and
    its latest verdict is not reject  ->  task_status.py T-nnn Done --gate-pass  (the same call planner-docs would make).
  * Reviewers that did not pass, or never ran, change nothing: the gate is not skipped, only the typing is automated.
Prints one {"systemMessage": ...} line when it closes a task. UEFN_TASK_AUTO=0 switches it off."""
import json
import os
import re
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import log_archive  # noqa: E402  (T-844: archived days + live file)

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "..", "logs", "agent-console.jsonl")
ROAD = os.path.join(HERE, "..", "docs", "ROADMAP.md")
TID = re.compile(r"\bT-\d{1,4}\b")
ROW = re.compile(r"^\|\s*(T-\d+)\s*\|([^|]*)\|([^|]*)\|", re.M)


def events():
    out = []
    for line in log_archive.lines(LOG):
        try:
            d = json.loads(line.lstrip("\ufeff"))
        except ValueError:
            continue
        if isinstance(d, dict):
            out.append(d)
    return out


def gated_tasks(evs):
    """{task: True} for tasks whose gate passed. Latest verdict per (agent, task) counts."""
    verdict, ran = {}, {}
    for d in evs:
        ag = d.get("agent")
        if ag not in ("intent-reviewer", "compliance-reviewer"):
            continue
        if d.get("event") == "verdict":
            t = str(d.get("task") or "")
            if TID.fullmatch(t):
                verdict[(ag, t)] = str(d.get("result") or "").lower()
                ran[(ag, t)] = True
        else:
            m = TID.search(str(d.get("desc") or ""))
            if m:
                ran[(ag, m.group(0))] = True
    tasks = {t for (_, t) in verdict} | {t for (_, t) in ran}
    ok = {}
    for t in tasks:
        comp = verdict.get(("compliance-reviewer", t))
        inte = verdict.get(("intent-reviewer", t))
        if comp == "pass" and ran.get(("intent-reviewer", t)) and inte != "reject":
            ok[t] = True
    return ok


def main():
    if os.environ.get("UEFN_TASK_AUTO") == "0" or not os.path.isfile(ROAD):
        return
    try:
        sys.stdin.read()
    except OSError:
        pass
    ok = gated_tasks(events())
    if not ok:
        return
    with open(ROAD, encoding="utf-8-sig") as f:
        text = f.read()
    closed = []
    for m in ROW.finditer(text):
        tid, cell = m.group(1), m.group(3).strip().lower()
        if tid in ok and not cell.startswith(("done", "out of scope", "withdrawn", "ritirat", "cancelled", "canceled", "dropped")):
            r = subprocess.run([sys.executable, os.path.join(HERE, "task_status.py"), tid, "Done", "gate passed (intent-reviewer, compliance-reviewer)", "--gate-pass"],
                               capture_output=True, text=True, timeout=30)
            if r.returncode == 0:
                closed.append(tid)
    if closed:
        print(json.dumps({"systemMessage": "Done: %s (both reviewers passed). Update STATUS.md through planner-docs." % ", ".join(closed)}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
