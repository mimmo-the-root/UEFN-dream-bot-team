#!/usr/bin/env python3
"""T-839: done-evidence by result file and by commit text, no-evidence requeue and abandon with one note, no re-run of finished work,
the gate package created once. Temp relay folders and a temp git repo only."""
import json
import os
import subprocess
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
sys.path.insert(0, os.path.join(root, "tools"))
import reconcile as rc  # noqa: E402
import relay_lease as rl  # noqa: E402
import watchdog  # noqa: E402

NOW = time.time()
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def make(commit="", result="", calls=3, attempt=1, age=3000, folder="running", state="running"):
    lab = tempfile.mkdtemp(prefix="reconcile_")
    repo = tempfile.mkdtemp(prefix="reconcile_git_")
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "init", "-q", repo], check=True, env=env)
    if commit:
        subprocess.run(["git", "-C", repo, "commit", "-q", "--allow-empty", "-m", commit], check=True, env=env)
    os.environ["UEFN_KIT_REPO"] = repo
    name = "910001-t-920001-x.md"
    write(os.path.join(lab, "relay", folder, name), "id: pkg-910001\nworker: cod\ndo: x\n")
    lease = {"worker": "cod", "pid": 1, "claimed_at": NOW - 3600, "attempt": attempt, "state": state,
             "cursor": {"calls": calls, "commit": "", "moved_at": NOW - age}}
    write(rl.lease_path(lab, name), json.dumps(lease))
    if result:
        write(os.path.join(lab, "relay", "outbox", "910001-t-920001-x.result.md"), result + "Check: python tests/x.py\n1/1 steps passed\n")
    return lab, name


def at(lab, folder, name):
    return os.path.isfile(os.path.join(lab, "relay", folder, name))


lab, name = make(result="done, tests ok\n")
watchdog.close_finished(lab)
check("result after the claim: closed", at(lab, "done", name))

lab, name = make(result="BLOCKED mcp\n")
watchdog.close_finished(lab)
check("blocked result: held", at(lab, "running", name))

lab, name = make(commit="T-920001 the work")
watchdog.close_finished(lab)
check("commit naming the task, frozen lease: closed", at(lab, "done", name))

lab, name = make(commit="pkg-910001 the work", age=10)
watchdog.close_finished(lab)
check("commit while the worker is alive: left running", at(lab, "running", name))

lab, name = make(commit="T-920001 (part) first half")
check("a (part) commit is no evidence", rl.finish_state(lab, name) == "", rl.finish_state(lab, name))

lab, name = make(commit="T-910001 another task")
check("the T-id equal to the package number is another task", rl.finish_state(lab, name) == "", rl.finish_state(lab, name))

lab, name = make(commit="T-920001 the work", result="BLOCKED mcp\n")
check("blocked result beats a task commit", rl.finish_state(lab, name) == "held", rl.finish_state(lab, name))

lab, name = make(commit="T-920001 (part) first half", result="half done\n", state="requeued")
os.utime(os.path.join(lab, "relay", "outbox", "910001-t-920001-x.result.md"), (NOW - 7200, NOW - 7200))
check("a (part) commit plus an old result: held", rl.finish_state(lab, name) == "held", rl.finish_state(lab, name))

lab, name = make(result="ran 5 tests, 0 failed\n")
check("'0 failed' in a result is not a failure", rl.finish_state(lab, name) == "closed", rl.finish_state(lab, name))

lab, name = make(calls=0, attempt=2)
rl.expire_leases(lab, NOW)
check("no evidence, no call: requeued without an attempt", at(lab, "inbox", name) and rl.read_lease(lab, name)["attempt"] == 1)

lab, name = make(attempt=3)
rl.expire_leases(lab, NOW)
rl.expire_leases(lab, NOW)
check("no evidence, calls: abandoned with a review note", at(lab, "abandoned", name) and
      os.path.isfile(os.path.join(lab, "relay", "outbox", "910001-t-920001-x.needs-review.md")))
check("one owner line only", len(read(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")).splitlines()) == 1)

lab, name = make(commit="T-920001 the work", attempt=3, folder="inbox", state="requeued")
rc.reconcile(lab, NOW)
check("evidence and 3 attempts in inbox: closed, not run again", at(lab, "done", name) and not at(lab, "inbox", name))

lab = tempfile.mkdtemp(prefix="reconcile_gate_")
write(os.path.join(lab, "docs", "ROADMAP.md"),
      "| T-1 | a | In progress - 90% | x |\n| T-2 | b | In progress - 95% - waits for the reviewers gate | x |\n| T-3 | c | Done | x |\n")
write(os.path.join(lab, "relay", "done", "100-t-3-old.md"), "id: pkg-100\n")
made = rc.ensure_gates(lab, NOW)
check("first run: only the waiting row gets a gate", made == ["101-t-2-gate.md"], made)
write(os.path.join(lab, "relay", "done", "102-t-1-new.md"), "id: pkg-102\n")
made = rc.ensure_gates(lab, NOW)
check("a package reaching done gets one gate", len(made) == 1 and made[0].endswith("-t-1-gate.md"), made)
text = read(os.path.join(lab, "relay", "inbox", made[0])) if made else ""
check("gate package: kind gate, worker cod, after", "kind: gate" in text and "worker: cod" in text and "after: 102" in text)
check("gate created once only", rc.ensure_gates(lab, NOW) == [])

if fails:
    print("\nFAILED: %d" % len(fails))
    sys.exit(1)
print("\nall ok")
