"""progress_probe: the planner's own check. It looks at OUTCOMES (new activity rows, new commits, new results, OpenCode log growth),
not at heartbeats or queue shape, and says STALLED when work is waiting but nothing moved for stall_min minutes."""
import json, os, subprocess, sys, tempfile
import json, os, subprocess, sys, tempfile, time
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "tools"))
import progress_probe as pp

def git(repo, *a):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), check=True, capture_output=True)

def mk():
    lab = tempfile.mkdtemp(); repo = tempfile.mkdtemp()
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/later", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    subprocess.run(["git", "init", "-q", repo], check=True)
    git(repo, "commit", "-q", "--allow-empty", "-m", "x")
    return lab, repo

def put(lab, sub, name="300-t-1.md"):
    open(os.path.join(lab, "relay", sub, name), "w").write("worker: cod\n")

lab, repo = mk(); put(lab, "inbox"); t0 = 1_000_000.0
r = pp.probe(lab, repo, now=t0, stall_min=10)
assert r["verdict"] == "OK" and r["waiting"] == 1, r
r = pp.probe(lab, repo, now=t0 + 12 * 60, stall_min=10)
assert r["verdict"] == "STALLED" and r["quiet_min"] >= 12, r
open(os.path.join(lab, "logs", "cod-activity.jsonl"), "a").write(json.dumps({"event": "PostToolUse"}) + "\n")
r = pp.probe(lab, repo, now=t0 + 13 * 60, stall_min=10)
assert r["verdict"] == "OK" and "cod_rows" in r["moved"], r
git(repo, "commit", "-q", "--allow-empty", "-m", "y"); git(repo, "branch", "r1/pkg-1")
r = pp.probe(lab, repo, now=t0 + 14 * 60, stall_min=10)
assert "git" in r["moved"], r   # reported, but not a worker's own movement
open(os.path.join(lab, "logs", "opencode-run.log"), "a").write("x" * 10)
r = pp.probe(lab, repo, now=t0 + 15 * 60, stall_min=10)
assert "oc_log" in r["moved"], r
lab2, repo2 = mk()
pp.probe(lab2, repo2, now=t0); r = pp.probe(lab2, repo2, now=t0 + 3600, stall_min=10)
assert r["verdict"] == "IDLE", r
lab3, repo3 = mk(); put(lab3, "running", "300-t-1.md"); put(lab3, "inbox", "303-t-2.md")
pp.probe(lab3, repo3, now=t0)
r = pp.probe(lab3, repo3, now=t0 + 900, stall_min=10, apply=True)
assert r["verdict"] == "STALLED" and r["requeued"] == ["300-t-1.md"], r
assert os.path.isfile(os.path.join(lab3, "relay", "inbox", "300-t-1.md")) and not os.listdir(os.path.join(lab3, "relay", "running"))
p = os.path.join(lab3, "plan", "PROBLEMS-FROM-COD.md")
assert open(p).read().count("probe") == 1
pp.probe(lab3, repo3, now=t0 + 960, stall_min=10, apply=True)
assert open(p).read().count("probe") == 1   # one owner line per stall, not one per cycle
# per worker: Cod moves, OpenCode does not -> OpenCode STALLED even though Cod and git/merges keep moving
def wr(path, text):
    open(path, "w").write(text)
lab4, repo4 = mk(); put(lab4, "running", "300-t-1.md")
wr(os.path.join(lab4, "relay", "running", "303-t-2.md"), "worker: opencode\n")
wr(os.path.join(lab4, "relay", "outbox", "HEARTBEAT-opencode.md"), "state: blocked\nlast_poll: 22:00\n")
pp.probe(lab4, repo4, now=t0)
for i in range(1, 4):
    open(os.path.join(lab4, "logs", "cod-activity.jsonl"), "a").write("{}\n")
    git(repo4, "commit", "-q", "--allow-empty", "-m", "m%d" % i)   # orchestrator merges: global movement
    wr(os.path.join(lab4, "relay", "outbox", "%d.result.md" % i), "Status: Done\n")
    r = pp.probe(lab4, repo4, now=t0 + i * 300, stall_min=10, apply=(i == 3))
assert r["workers"]["cod"]["verdict"] == "OK", r
assert r["workers"]["opencode"]["verdict"] == "STALLED", r
assert r["verdict"] == "STALLED" and r["requeued"] == ["303-t-2.md"], r
assert os.path.isfile(os.path.join(lab4, "relay", "running", "300-t-1.md"))   # Cod's package stays
# OpenCode heartbeat poll or log growth counts as its own movement
wr(os.path.join(lab4, "relay", "outbox", "HEARTBEAT-opencode.md"), "state: ok\nlast_poll: 22:50\n")
r = pp.probe(lab4, repo4, now=t0 + 1300, stall_min=10)
assert r["workers"]["opencode"]["moved"] == ["oc_poll"], r
# Cod stalls while OpenCode works
lab5, repo5 = mk(); put(lab5, "inbox", "300-t-1.md")
wr(os.path.join(lab5, "relay", "inbox", "305-t-3.md"), "worker: opencode\n")
pp.probe(lab5, repo5, now=t0)
open(os.path.join(lab5, "logs", "opencode-run.log"), "a").write("x")
r = pp.probe(lab5, repo5, now=t0 + 900, stall_min=10)
assert r["workers"]["cod"]["verdict"] == "STALLED" and r["workers"]["opencode"]["verdict"] == "OK", r
# HOT.md stale (>15 min) flagged once in PROBLEMS-FROM-COD.md
labh, repoh = mk(); put(labh, "inbox")
os.makedirs(os.path.join(labh, "plan"), exist_ok=True)
hot = os.path.join(labh, "plan", "HOT.md")
open(hot, "w", encoding="utf-8").write("# HOT\n")
old_mtime = t0 - 16 * 60
os.utime(hot, (old_mtime, old_mtime))
r = pp.probe(labh, repoh, now=t0, stall_min=10, apply=True)
assert r["hot_stale"] is True and r["hot_age_min"] >= 15, r
p_hot = os.path.join(labh, "plan", "PROBLEMS-FROM-COD.md")
assert os.path.exists(p_hot) and "HOT.md stale" in open(p_hot, encoding="utf-8").read()
pp.probe(labh, repoh, now=t0 + 60, stall_min=10, apply=True)
assert open(p_hot, encoding="utf-8").read().count("HOT.md stale") == 1
os.utime(hot, (t0 + 120, t0 + 120))
r = pp.probe(labh, repoh, now=t0 + 120, stall_min=10, apply=True)
assert r["hot_stale"] is False, r

print("test_progress_probe: ok")
# T-245: the probe names a crashing component instead of only saying STALLED
def wlog(lab, name, text):
    wr(os.path.join(lab, "logs", name), text)
lab5, repo5 = mk(); put(lab5, "inbox")
# case 3: no error
wlog(lab5, "watchdog.log", "cycle ok\nstarted 379\n")
r = pp.probe(lab5, repo5, now=t0)
assert r["errors"] == "", r
# case 1: error found (newest matching line of the last 40 lines)
wlog(lab5, "watchdog.log", "x\nSTART FAILED 379: name 'lab_dir' is not defined\ncycle ok\n")
r = pp.probe(lab5, repo5, now=t0 + 60)
assert "START FAILED 379" in r["errors"], r
wlog(lab5, "pipeline-guardian.log", "cycle 3 | watchdog | failed (rc=2)\ncycle 3 | x | ok\n")
os.utime(os.path.join(lab5, "logs", "pipeline-guardian.log"), (time.time() + 500, time.time() + 500))
r = pp.probe(lab5, repo5, now=t0 + 120)
assert "rc=2" in r["errors"], r
wlog(lab5, "pipeline-guardian.log", "cycle 4 | watchdog | failed (rc=0)\n")   # rc=0 is not an error
wlog(lab5, "watchdog.log", "Traceback (most recent call last):\n")
assert "Traceback" in pp._errors(lab5)
# an error older than the last 40 lines is not reported
wlog(lab5, "watchdog.log", "Error: old\n" + "fine\n" * 45); wlog(lab5, "pipeline-guardian.log", "")
assert pp._errors(lab5) == ""
# case 2: the same error on 2 cycles is written once to PROBLEMS-FROM-COD.md
lab6, repo6 = mk(); put(lab6, "inbox")
wlog(lab6, "watchdog.log", "START FAILED 379: boom\n")
p6 = os.path.join(lab6, "plan", "PROBLEMS-FROM-COD.md")
pp.probe(lab6, repo6, now=t0, apply=True)
assert not os.path.exists(p6) or "START FAILED" not in open(p6).read()   # first sighting: not yet
for i in range(1, 4):
    pp.probe(lab6, repo6, now=t0 + 60 * i, apply=True)
assert open(p6).read().count("START FAILED") == 1, open(p6).read()
wlog(lab6, "watchdog.log", "START FAILED 379: other\n")
for i in range(4, 7):
    pp.probe(lab6, repo6, now=t0 + 60 * i, apply=True)
assert open(p6).read().count("START FAILED") == 2
