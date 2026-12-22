#!/usr/bin/env python3
"""T-839 (planner part): a package whose work is committed is closed even when the commit has no T-NNN/pkg-NNN and there is no
result file (the 833 case), and a worker that made no call is requeued without counting an attempt. Temp dirs and a temp git repo only."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import relay_lease as rl  # noqa: E402

NOW = 1_800_000_000.0
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def git(repo, *args, when=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    if when:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = "%d +0000" % when
    subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, env=env)


def make(do_text, commit_files, commit_when, tracked_extra=()):
    lab = tempfile.mkdtemp(prefix="lease_ev_")
    repo = tempfile.mkdtemp(prefix="repo_ev_")
    for d in ("inbox", "running", "done", "outbox", "lease", "abandoned"):
        os.makedirs(os.path.join(lab, "relay", d))
    os.makedirs(os.path.join(lab, "plan"))
    git(repo, "init", "-q")
    for f in list(commit_files) + list(tracked_extra):
        os.makedirs(os.path.dirname(os.path.join(repo, f)) or repo, exist_ok=True)
        open(os.path.join(repo, f), "w").write("v0\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base", when=int(NOW - 10000))
    for f in commit_files:
        open(os.path.join(repo, f), "w").write("v1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Guard something (no id in this subject)", when=commit_when)
    name = "833-t-833-x.md"
    with open(os.path.join(lab, "relay", "running", name), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-833\nworker: cod\ndo: %s\n" % do_text)
    lease = {"worker": "cod", "pid": 1, "claimed_at": NOW - 3600, "lease_until": NOW - 2000, "attempt": 1,
             "cursor": {"calls": 3, "commit": "", "moved_at": NOW - 3000}, "state": "running", "pkg": name[:-3]}
    json.dump(lease, open(os.path.join(lab, "relay", "lease", "833.json"), "w"))
    os.environ["UEFN_KIT_REPO"] = repo
    return lab, name


# 1. every named tracked file committed after the claim, no id, no result -> closed, never restarted
lab, name = make("edit tools/a.py and tests/test_a.py then plan/ANSWERS.md", ["tools/a.py", "tests/test_a.py"], int(NOW - 1000))
check("evidence closed", rl.finish_state(lab, name) == "closed", rl.finish_state(lab, name))
out = rl.expire_leases(lab, NOW)
check("expired lease with evidence is closed, not requeued", any(o.startswith("closed ") for o in out) and
      os.path.isfile(os.path.join(lab, "relay", "done", name)), str(out))

# 2. only half of the named files committed -> held (no worker started), stays in running
lab, name = make("edit tools/a.py and tests/test_a.py", ["tools/a.py"], int(NOW - 1000), tracked_extra=["tests/test_a.py"])
check("half the files -> held", rl.finish_state(lab, name) == "held", rl.finish_state(lab, name))

# 3. the commit is older than the claim -> no evidence
lab, name = make("edit tools/a.py", ["tools/a.py"], int(NOW - 9000))
check("old commit is no evidence", rl.finish_state(lab, name) == "", rl.finish_state(lab, name))

# 3b. every named file committed after the claim, but the subject says (part) -> no evidence
lab, name = make("edit tools/a.py", ["other.py"], int(NOW - 9000), tracked_extra=["tools/a.py"])
repo = os.environ["UEFN_KIT_REPO"]
open(os.path.join(repo, "tools", "a.py"), "w").write("v1\n")
git(repo, "commit", "-q", "-am", "half of it (part)", when=int(NOW - 900))
check("(part) commit is no evidence", rl.finish_state(lab, name) == "", rl.finish_state(lab, name))

# 4. no named path in the repo -> no evidence
lab, name = make("edit plan/ANSWERS.md only", ["tools/a.py"], int(NOW - 1000))
check("no repo path named -> no evidence", rl.finish_state(lab, name) == "", rl.finish_state(lab, name))

# 5. worker made no call (calls 0, no commit): requeued without an attempt, up to 3 times, then counted
lab, name = make("edit tools/a.py", ["tools/a.py"], int(NOW - 9000))
lease = rl.read_lease(lab, name)
lease["attempt"] = 2
lease["cursor"] = {"calls": 0, "commit": "", "moved_at": NOW - 3000}
json.dump(lease, open(rl.lease_path(lab, name), "w"))
out = rl.expire_leases(lab, NOW)
check("never started: requeued", os.path.isfile(os.path.join(lab, "relay", "inbox", name)), str(out))
after = rl.read_lease(lab, name)
check("never started: attempt not counted", int(after.get("attempt")) == 1 and int(after.get("noop_requeues")) == 1, str(after))

# 6. worker that did work and has no evidence keeps the old behaviour (attempt counted, third attempt abandons)
lab, name = make("edit tools/a.py", ["tools/a.py"], int(NOW - 9000))
lease = rl.read_lease(lab, name)
lease["attempt"] = 3
json.dump(lease, open(rl.lease_path(lab, name), "w"))
out = rl.expire_leases(lab, NOW)
check("worked, no evidence, third attempt -> abandoned", os.path.isfile(os.path.join(lab, "relay", "abandoned", name)), str(out))

if fails:
    print("\nFAILED: %d" % len(fails))
    sys.exit(1)
print("\nall ok")
