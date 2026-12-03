#!/usr/bin/env python3
"""pkg-505 / T-305: a tool call (PostToolUse or PostToolUseFailure) must move the lease cursor even without a commit.

The bug: relay_lease.renew_running() was called from the hook without cursor_moved=True, so the cursor only moved
when a NEW COMMIT appeared. A worker that only reads and writes files (no commit yet) looked frozen to the queue
keeper and its package was requeued while it was actually working.
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import relay_lease as rl  # noqa: E402

fails = []
NOW = 1000.0


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make_lab():
    lab = tempfile.mkdtemp(prefix="lease_cursor_")
    for d in ("inbox", "running", "outbox", "done", "lease"):
        os.makedirs(os.path.join(lab, "relay", d))
    os.makedirs(os.path.join(lab, "logs"))
    return lab


def put(lab, folder, name, worker="cod"):
    p = os.path.join(lab, "relay", folder, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: x\nworker: %s\ndo: x\n" % worker)
    return p


def cursor(lab, name):
    return rl.read_lease(lab, name).get("cursor", {})


# 1. a tool call without a commit moves the cursor (calls + moved_at)
lab = make_lab()
put(lab, "running", "300-a.md")
rl.claim(lab, "300-a.md", "cod", pid=1, now=NOW)
before = cursor(lab, "300-a.md")
rl.renew_running(lab, "cod", now=NOW + 10, cursor_moved=True)
after = cursor(lab, "300-a.md")
check("tool call without commit: cursor.calls grows", after["calls"] == before["calls"] + 1,
      "before=%s after=%s" % (before["calls"], after["calls"]))
check("tool call without commit: moved_at moves forward", after["moved_at"] > before["moved_at"],
      "before=%s after=%s" % (before["moved_at"], after["moved_at"]))
shutil.rmtree(lab, ignore_errors=True)

# 2. without cursor_moved=True the cursor must NOT move (the old behaviour, kept explicit)
lab = make_lab()
put(lab, "running", "300-a.md")
rl.claim(lab, "300-a.md", "cod", pid=1, now=NOW)
before = cursor(lab, "300-a.md")
rl.renew_running(lab, "cod", now=NOW + 10, cursor_moved=False)
after = cursor(lab, "300-a.md")
check("cursor_moved=False: cursor stays", after["calls"] == before["calls"], "before=%s after=%s" % (before["calls"], after["calls"]))
shutil.rmtree(lab, ignore_errors=True)

# 3. a new commit still moves the cursor even when cursor_moved is False
lab = make_lab()
put(lab, "running", "300-a.md")
rl.claim(lab, "300-a.md", "cod", pid=1, now=NOW)
before = cursor(lab, "300-a.md")
rl.renew_running(lab, "cod", now=NOW + 10, commit="abc1234", cursor_moved=False)
after = cursor(lab, "300-a.md")
check("a new commit moves the cursor", after["commit"] == "abc1234" and after["moved_at"] > before["moved_at"],
      "commit=%s" % after.get("commit"))
shutil.rmtree(lab, ignore_errors=True)

# 4. the lease stays alive when only tool calls happen (the case that used to look frozen)
lab = make_lab()
put(lab, "running", "300-a.md")
rl.claim(lab, "300-a.md", "cod", pid=1, now=NOW)
for i in range(3):
    rl.renew_running(lab, "cod", now=NOW + 100 * (i + 1), cursor_moved=True)
lease = rl.read_lease(lab, "300-a.md")
check("a working package with tool calls only stays alive", rl.is_alive(lease, NOW + 300 + 590),
      "moved_at=%s" % lease["cursor"]["moved_at"])
shutil.rmtree(lab, ignore_errors=True)

# 5. the hook passes cursor_moved=True for PostToolUse and PostToolUseFailure (and not for Stop)
hook = os.path.join(ROOT, "project-template", "Claude", "hooks", "cod_activity.py")
src = open(hook, encoding="utf-8").read()
check("the hook moves the cursor on a tool call", "cursor_moved=True" in src, "no cursor_moved=True in the hook")
check("the hook does not move the cursor on Stop", "cursor_moved=True" not in src.split("def screen_line")[0].split('"Stop"')[0][-200:]
      or '("PostToolUse", "PostToolUseFailure")' in src,
      "Stop must not renew the lease")

print("test_lease_cursor_moves: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
