"""T-856: a run that died because no free model could answer is retried with a growing pause and never counts as an attempt."""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks"))
import relay_lease as rl  # noqa: E402

lab = tempfile.mkdtemp()
for d in ("relay/running", "relay/inbox", "logs"):
    os.makedirs(os.path.join(lab, d), exist_ok=True)
NAME = "350-busy.md"
BUSY = "API Error: 529 All free providers failed or are paused: kilo: paused.\n"


def log(*runs):
    with open(os.path.join(lab, "logs", "cod-run.log"), "w", encoding="utf-8") as f:
        for stamp, pkg, out in runs:
            f.write("\n--- 2026-12-22 %s %s free:x/y ---\n%s" % (stamp, pkg, out))


def requeue(attempt):
    with open(os.path.join(lab, "relay", "running", NAME), "w", encoding="utf-8") as f:
        f.write("id: pkg-350\nworker: cod\n")
    return rl._requeue(lab, NAME, {"worker": "cod", "attempt": attempt}, time.time(), "owner gone")


log(("10:00:00", "350-busy", BUSY), ("10:05:00", "351-other", "fine\n"), ("10:10:00", "350-busy", BUSY))
count, last = rl.busy_runs(lab, "350-busy")
assert count == 2 and time.strftime("%H:%M", time.localtime(last)) == "10:10", (count, last)
assert [rl.busy_wait_s(n) for n in (0, 1, 2, 3, 20)] == [0, 120, 240, 480, 1800]
out = requeue(rl.MAX_ATTEMPTS)
assert out.startswith("requeued") and os.path.isfile(os.path.join(lab, "relay", "inbox", NAME)), out

# another failure, or a text that only quotes the message, counts as before
os.remove(os.path.join(lab, "relay", "inbox", NAME))
log(("10:00:00", "350-busy", BUSY), ("10:10:00", "350-busy", "I saw 'All free providers failed or are paused' in a log\n"))
assert rl.busy_runs(lab, "350-busy")[0] == 0
assert requeue(rl.MAX_ATTEMPTS).startswith("abandoned")

print("test_busy_requeue: ok")

# the watchdog holds the same package while the pause runs, and starts it once the pause is over
import subprocess  # noqa: E402

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def watchdog(age_s):
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    with open(os.path.join(lab, "relay", "inbox", "301-a.md"), "w") as f:
        f.write("id: x\ntitle: t\ndo: job one\nrisk: low\n")
    at = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - age_s))
    with open(os.path.join(lab, "logs", "cod-run.log"), "w", encoding="utf-8") as f:
        f.write("\n--- %s 301-a free:x/y ---\n%s" % (at, BUSY))
    env = dict(os.environ, DREAM_ROUTER_HOME=os.path.join(os.path.dirname(lab), "router"),
               KIT_GLOBAL_SETTINGS=os.path.join(lab, "no-settings.json"))
    cmd = '"%s" -c "print(1)"' % sys.executable.replace("\\", "/")
    r = subprocess.run([sys.executable, os.path.join(root, "tools", "watchdog.py"), "--lab", lab, "--run-cmd", cmd,
                        "--free-cmd", cmd, "--oc-cmd", ""], capture_output=True, text=True, timeout=30, env=env)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(lab, "logs", "watchdog.log")) as f:
        return f.read(), os.path.isfile(os.path.join(lab, "relay", "inbox", "301-a.md"))


text, waiting = watchdog(10)
assert waiting and "free models busy (1 tries)" in text and "started 301-a" not in text, text
text, waiting = watchdog(600)
assert not waiting and "started 301-a" in text, text

print("test_busy_requeue (watchdog hold): ok")
