"""T-300: progress_probe movement signal, claim grace and single mover. Temp labs only."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "tools"))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import progress_probe as pp  # noqa: E402
import relay_lease as rl  # noqa: E402

NOW = 2_000_000_000.0
NAME = "499-t-300.md"


def git(repo, *args):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(args),
                   check=True, capture_output=True)


def mk():
    lab = tempfile.mkdtemp(prefix="probe499_")
    repo = tempfile.mkdtemp(prefix="probe499repo_")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/lease", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    subprocess.run(["git", "init", "-q", repo], check=True, capture_output=True)
    git(repo, "commit", "-q", "--allow-empty", "-m", "x")
    return lab, repo


def put(lab, sub, worker="cod"):
    with open(os.path.join(lab, "relay", sub, NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-499\nworker: %s\n" % worker)


def seed(lab, repo, last_move):
    st = {"fp": pp.fingerprint(lab, repo),
          "workers": {w: {"last_move": last_move, "alerted": False} for w in pp.WORKERS}}
    with open(os.path.join(lab, "logs", "probe-state.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f)


def row(ts):
    return json.dumps({"ts": ts, "event": "PostToolUse", "pkg": "499-t-300"}) + "\n"


def running(lab):
    return os.path.isfile(os.path.join(lab, "relay", "running", NAME))


def test_capped_file_with_new_rows_keeps_package_running():
    lab, repo = mk()
    put(lab, "running")
    activity = os.path.join(lab, "logs", "cod-activity.jsonl")
    with open(activity, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(row(NOW - 2000 + i) for i in range(2000))
    seed(lab, repo, NOW - 3600)
    lines = open(activity, encoding="utf-8").readlines()
    assert len(lines) == 2000
    with open(activity, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(lines[1:] + [row(NOW + 60)])   # capped: one row in, one oldest row out
    r = pp.probe(lab, repo, now=NOW, stall_min=10, apply=True)
    assert "cod_rows" in r["moved"], r
    assert r["requeued"] == [] and running(lab), r


def test_frozen_cursor_requeues_once_through_the_lease_owner():
    lab, repo = mk()
    put(lab, "running")
    rl.claim(lab, NAME, "cod", pid=1, now=NOW - 900)
    seed(lab, repo, NOW - 900)
    original = pp.shutil.move

    def forbidden(*args, **kwargs):
        raise AssertionError("probe called shutil.move instead of relay_lease._requeue")

    pp.shutil.move = forbidden
    try:
        r = pp.probe(lab, repo, now=NOW, stall_min=10, apply=True)
    finally:
        pp.shutil.move = original
    assert r["verdict"] == "STALLED" and r["requeued"] == [NAME], r
    assert not running(lab) and os.path.isfile(os.path.join(lab, "relay", "inbox", NAME))
    lease = rl.read_lease(lab, NAME)
    assert lease.get("state") == "requeued" and lease.get("attempt") == 1, lease
    r2 = pp.probe(lab, repo, now=NOW + 60, stall_min=10, apply=True)
    assert r2["requeued"] == [], r2


def test_package_claimed_30_seconds_ago_is_not_requeued():
    lab, repo = mk()
    put(lab, "running")
    rl.claim(lab, NAME, "cod", pid=1, now=NOW - 30)
    seed(lab, repo, NOW - 3600)
    r = pp.probe(lab, repo, now=NOW, stall_min=10, apply=True)
    assert r["verdict"] == "STALLED", r
    assert r["requeued"] == [] and running(lab), r


TESTS = (test_capped_file_with_new_rows_keeps_package_running,
         test_frozen_cursor_requeues_once_through_the_lease_owner,
         test_package_claimed_30_seconds_ago_is_not_requeued)
only = sys.argv[1] if len(sys.argv) > 1 else ""
for fn in TESTS:
    if only and only not in fn.__name__:
        continue
    fn()
    print("ok    " + fn.__name__)
print("test_progress_probe_movement: ok")
