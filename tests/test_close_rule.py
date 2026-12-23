#!/usr/bin/env python3
"""T-808: a package is finished only when its file is in relay/done. Result + commit -> closed, not restarted; result only -> held;
no result -> restarted as before. Temp lab and temp git repo only (never the real Lab)."""
import os
import subprocess
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
sys.path.insert(0, os.path.join(root, "tools"))
import relay_lease as rl  # noqa: E402
import watchdog  # noqa: E402

fails = []


def check(name, cond):
    print(("ok    " if cond else "FAIL  ") + name)
    if not cond:
        fails.append(name)


lab = tempfile.mkdtemp(prefix="closerule_")
repo = tempfile.mkdtemp(prefix="closerule_git_")
for d in ("inbox", "running", "done", "outbox", "lease"):
    os.makedirs(os.path.join(lab, "relay", d))
os.makedirs(os.path.join(lab, "plan"))
env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
subprocess.run(["git", "init", "-q", repo], check=True, env=env)
subprocess.run(["git", "-C", repo, "commit", "-q", "--allow-empty", "-m", "v0 - T-987651: the work"], check=True, env=env)
os.environ["UEFN_KIT_REPO"] = repo


def pkg(n, result=None):
    name = "%s-x.md" % n
    open(os.path.join(lab, "relay", "running", name), "w", newline="\n").write("id: pkg-%s\ndo: x\n" % n)
    open(os.path.join(lab, "relay", "lease", "%s.json" % n), "w").write('{"state": "running"}')
    if result:
        open(os.path.join(lab, "relay", "outbox", result % n), "w").write("done\nCheck: python tests/x.py\n1/1 steps passed\n")
    return name


a = pkg(987651, "%s-x.result.md")   # result + commit
b = pkg(987652, "%s-results.md")    # result only (other file name form)
c = pkg(987653)                     # no result
closed = watchdog.close_finished(lab)
check("result + commit: closed", closed == ["987651-x"] and os.path.isfile(os.path.join(lab, "relay", "done", a)))
check("result + commit: lease removed", not os.path.exists(os.path.join(lab, "relay", "lease", "987651.json")))
check("result only: held in running", os.path.isfile(os.path.join(lab, "relay", "running", b)))
log = open(os.path.join(lab, "plan", [n for n in os.listdir(os.path.join(lab, "plan")) if n.startswith("NIGHT-LOG")][0]), encoding="utf-8").read()
check("night log: close line", "pkg-987651 | close" in log)
check("night log: held line", "pkg-987652 | hold | ok | result exists, not closed" in log)
watchdog.close_finished(lab)
check("held line written once", open(os.path.join(lab, "plan", [n for n in os.listdir(os.path.join(lab, "plan")) if n.startswith("NIGHT-LOG")][0]), encoding="utf-8").read().count("pkg-987652 | hold") == 1)
check("no result: untouched by close", os.path.isfile(os.path.join(lab, "relay", "running", c)))
# the requeue path (lease frozen) must not restart finished work
check("requeue of a held package keeps it in running", rl._requeue(lab, b, None, 1_800_000_000.0, "frozen").startswith("held") and os.path.isfile(os.path.join(lab, "relay", "running", b)))
check("requeue of a package without result restarts it", rl._requeue(lab, c, None, 1_800_000_000.0, "frozen").startswith("requeued") and os.path.isfile(os.path.join(lab, "relay", "inbox", c)))
d = pkg(987651, "%s-x.result.md")
check("requeue of result + commit closes it", rl._requeue(lab, d, None, 1_800_000_000.0, "frozen").startswith("closed"))
sys.exit(1 if fails else 0)
