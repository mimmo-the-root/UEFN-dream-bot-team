#!/usr/bin/env python3
"""T-883: a bug closes with its task. Link = the task's Source names the bug, or the bug Status names the task."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
TODAY = time.strftime("%Y-%m-%d")

ROAD = """## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |
|---|---|---|---|---|---|---|---|
| T-001 | fix one | In progress - 50% | a | major | P0-R1 | bug | BUGS B-001 |
| T-002 | fix two a | To do | a | major | P0-R1 | bug | B-002 |
| T-003 | fix two b | To do | a | major | P0-R1 | bug | B-002 |
| T-004 | already fixed | Done - 100% | a | major | P0-R1 | bug | BUGS.md B-004 |
| T-005 | only the place it was seen | Done - 100% | a | major | P0-R1 | feature | playtest |
| T-000 | dropped idea | Withdrawn | a | minor | P0-R1 | bug | BUGS B-010 |
"""

BUGS = """## Backlog

| Title | Where | Severity | Probable cause | Status |
|---|---|---|---|---|
| B-001: one | map | major | x | Open |
| B-002: two | map | medium | x and y | Open |
| B-003: three | map | minor | x | Open - queued as T-004 |
| B-004: four | map | minor | x | In progress |
| B-005: five | seen in T-005 gate | minor | found during T-005 | Open |
| B-006: six | map | blocking | x | Open |
| B-007: seven | map | minor | x | Closed - by hand |
| B-009: nine | T-004, P0-R1 | minor | x | Open - seen twice |
| B-010: ten | map | minor | x | Open |
"""


def make(tmp):
    lab = os.path.join(tmp, "Claude")
    shutil.copytree(HOOKS, os.path.join(lab, "hooks"), ignore=shutil.ignore_patterns("*.html", "*.ps1", "__pycache__"))
    for d in ("docs", "logs", "relay/inbox", "relay/later", "relay/running", "relay/done", "relay/outbox"):
        os.makedirs(os.path.join(lab, d))
    write(tmp, "ROADMAP.md", ROAD)
    write(tmp, "BUGS.md", BUGS)


def write(tmp, name, text):
    with open(os.path.join(tmp, "Claude", "docs", name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(tmp, name):
    with open(os.path.join(tmp, "Claude", "docs", name), encoding="utf-8") as f:
        return f.read()


def row(tmp, name, rid):
    return next((l for l in read(tmp, name).split("\n") if l.startswith("| %s" % rid)), "")


def status_of(tmp, bid):
    return row(tmp, "BUGS.md", bid).rstrip().rstrip("|").split("|")[-1].strip()


def run(tmp, script, *args):
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    r = subprocess.run([sys.executable, os.path.join(tmp, "Claude", "hooks", script)] + list(args), capture_output=True, text=True, timeout=90, env=env, cwd=tmp)
    return r.returncode, r.stdout + r.stderr


FAILS = []


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


def main():
    tmp = tempfile.mkdtemp()
    try:
        make(tmp)
        rc, out = run(tmp, "task_status.py", "T-001", "Done", "ok", "--gate-pass")
        check(rc == 0, "task_status Done exits 0: " + out)
        check(status_of(tmp, "B-001") == "Fixed - %s, T-001" % TODAY, "Done with gate marks the linked bug: " + status_of(tmp, "B-001"))
        check(status_of(tmp, "B-003") == "Fixed - %s, T-004; was: Open - queued as T-004" % TODAY, "old bug linked in Status, task already Done, is closed")
        check(status_of(tmp, "B-004") == "Fixed - %s, T-004" % TODAY, "old bug linked by Source, task already Done, is closed")
        check(status_of(tmp, "B-005") == "Open", "a task id inside a text in Where or Cause is not a link")
        check(status_of(tmp, "B-009") == "Fixed - %s, T-004; was: Open - seen twice" % TODAY, "Where holding only task and release is the link, the note stays: " + status_of(tmp, "B-009"))
        check(status_of(tmp, "B-010") == "Open", "a withdrawn task closes nothing")
        check(status_of(tmp, "B-007") == "Closed - by hand", "a closed bug is left alone")
        kept = os.listdir(os.path.join(tmp, "Claude", "backup"))
        check(any(f.startswith("BUGS-before-sweep-") for f in kept), "BUGS.md is copied to Claude/backup before it is rewritten: %s" % kept)
        check("x and y" in row(tmp, "BUGS.md", "B-002"), "other cells are untouched")

        run(tmp, "task_status.py", "T-002", "Done", "ok", "--gate-pass")
        check(status_of(tmp, "B-002") == "Open", "one of two linked tasks Done is not enough")
        batch = os.path.join(tmp, "batch.txt")
        with open(batch, "w", encoding="utf-8") as f:
            f.write("T-003|Done|ok||1\n")
        rc, out = run(tmp, "task_status.py", "--batch", batch)
        check(status_of(tmp, "B-002") == "Fixed - %s, T-002, T-003" % TODAY, "batch mode closes too: " + out)

        # reopened by the owner: the same finished task does not close it a second time
        write(tmp, "BUGS.md", read(tmp, "BUGS.md").replace("| x | Fixed - %s, T-001 |" % TODAY, "| x | Open |"))
        rc, out = run(tmp, "fix_request.py", tmp, "--status")
        check(rc == 0 and status_of(tmp, "B-001") == "Open", "a reopened bug stays open: " + out)

        # the console state: links for the table, and old bugs are closed by it as well
        write(tmp, "BUGS.md", read(tmp, "BUGS.md") + "| B-008: eight | map | minor | x | Open - task T-005 |\n")
        sys.path.insert(0, os.path.join(tmp, "Claude", "hooks"))
        import fix_request
        st = fix_request.state(tmp)
        check(status_of(tmp, "B-008") == "Fixed - %s, T-005; was: Open - task T-005" % TODAY, "the console state closes a bug whose task is Done")
        check(st["bugs"].get("B-001") == ["T-001"] and st["bugs"].get("B-006") == [] and st["bugs"].get("B-010") == [], "state gives the task of each bug: %s" % st.get("bugs"))

        # Fix all: a bug with no task gets one, with the link written on both sides
        before = read(tmp, "ROADMAP.md"), read(tmp, "BUGS.md")
        dry = fix_request.bulk(tmp, [], True, move=True, dry=True, bugs=True)
        check(dry["ok"] and [c["bug"] for c in dry["created"]] == ["B-005", "B-006", "B-010"], "dry run lists the bugs with no task: %s" % dry)
        check((read(tmp, "ROADMAP.md"), read(tmp, "BUGS.md")) == before, "dry run writes nothing")
        r = fix_request.bulk(tmp, [], True, move=True, bugs=True)
        ids = {c["bug"]: c["id"] for c in r.get("created", [])}
        check(r["ok"] and sorted(r["done"]) == sorted(ids.values()), "the new tasks are queued: %s" % r)
        for bid, tid in ids.items():
            check("BUGS %s" % bid in row(tmp, "ROADMAP.md", tid), "task %s names %s" % (tid, bid))
            check(status_of(tmp, bid) == "Open - task %s" % tid, "bug %s names its task" % bid)
        check(ids.get("B-005") == "T-006" and ids.get("B-006") == "T-007", "new ids follow the last one: %s" % ids)
        again = fix_request.bulk(tmp, sorted(ids.values()), True, move=True, bugs=True)
        check(again["ok"] and again["created"] == [], "a second Fix all creates nothing: %s" % again)
        rc, out = run(tmp, "docs_lint.py")
        check(rc == 0, "docs stay in format: " + out)
        check(fix_request.bulk(tmp, [], True)["ok"] is False, "no ids and no bugs is still refused")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("%d failure(s)" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
