#!/usr/bin/env python3
"""Tests for tools/watchdog.py with fake relay folders. The run command is a fake that only writes a marker file."""
import json, os, subprocess, sys, tempfile, time
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
wd = os.path.join(root, "tools", "watchdog.py")


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, do="do the thing", parallel=False):
    # T-696: relay_plan (pkg-494) starts a second Cod package next to a running one only when BOTH say `parallel: yes`;
    # without it a package is serial (one at a time). Tests that check a parallel start pass parallel=True.
    open(os.path.join(lab, "relay", folder, name), "w").write("id: x\ntitle: t\ndo: %s\nrisk: low\nworker: cod\n%s" % (do, "parallel: yes\n" if parallel else ""))


def old(p, minutes=60):
    t = time.time() - minutes * 60
    os.utime(p, (t, t))


def watchdog(lab, marker, result=None):
    # T-318 (pkg-518): the fake run is a script, not an inline 'python -c "..."'.
    # watchdog.start_run() splits the command with shlex.split(), which mangles the
    # quotes of an inline -c command on Windows (the run then dies with WinError 2).
    fake = '%s "%s" "%s" {do}' % (sys.executable, os.path.join(root, "tests", "fake_run.py"), marker)
    if result is not None:
        fake = '%s "%s" "%s" {do} "%s" "done"' % (sys.executable, os.path.join(root, "tests", "fake_run.py"), marker, result)
    r = subprocess.run([sys.executable, wd, "--lab", lab, "--run-cmd", fake], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return r.stdout


def wait_marker(m):
    for _ in range(50):
        if os.path.exists(m) and os.path.getsize(m) > 0:  # the file can exist a moment before its text is written
            return True
        time.sleep(0.1)
    return False


def log(lab):
    return open(os.path.join(lab, "logs", "watchdog.log")).read()


# 1. idle with work: starts exactly ONE run for the oldest package
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "246-b.md", "second"); pkg(lab, "inbox", "245-a.md", "first job")
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "first job", "run not started for oldest package"
assert "started 245-a" in log(lab), log(lab)
os.remove(m)
watchdog(lab, m)  # second call right after: own start guard, no second run
time.sleep(0.5)
assert not os.path.exists(m), "second run started"
assert log(lab).count("started") == 1
st = open(os.path.join(lab, "plan", "STATUS.md")).read()
assert len(st.splitlines()) <= 15 and "cod:" in st

# 2. busy (all max_parallel slots in running): does nothing. T-214: with a free slot a ready package now starts at once
# (this case used to assert 'something in running: does nothing', i.e. the 60-minute gate; adapted on purpose)
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "250-a.md")
for i in range(5):
    pkg(lab, "running", "24%d-r.md" % i)
watchdog(lab, m); time.sleep(0.5)
assert not os.path.exists(m) and "none (Cod busy)" in log(lab)
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "250-a.md", parallel=True); pkg(lab, "running", "249-r.md", parallel=True)
watchdog(lab, m)
assert wait_marker(m) and "free slot, 2 running of 5" in log(lab), log(lab)

# 3. T-838: recent interactive activity no longer blocks: it starts (separate lanes); old activity: starts too
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "250-a.md")
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "pkg": "250-a", "ok": True, "blocked": False}) + "\n")
watchdog(lab, m)
assert wait_marker(m), log(lab)
open(act, "w").write(json.dumps({"ts": int(time.time()) - 3600, "event": "Stop", "pkg": "250-a", "ok": True, "blocked": False}) + "\n")
old(act)
os.remove(os.path.join(lab, "logs", "watchdog.log")) if os.path.exists(os.path.join(lab, "logs", "watchdog.log")) else None
watchdog(lab, m)
assert wait_marker(m)

# 4. empty inbox: logs IDLE, writes STATUS with last COMMITTED and the current route
lab = mklab(); m = os.path.join(lab, "marker.txt")
open(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md"), "w").write("# h\nCOMMITTED 224 r1/t063 abc\n")
old(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md"))
open(os.path.join(lab, "logs", "routing.json"), "w").write('{"mode": "free"}')
out = watchdog(lab, m)
assert "IDLE" in log(lab) and not os.path.exists(m)
st = open(os.path.join(lab, "plan", "STATUS.md")).read()
assert "COMMITTED 224" in st and "current route:" in st and "mode=free" in st and "cod: idle" in st, st

# 5. 3 blocks in one hour: one line in PROBLEMS-FROM-COD.md, only once
lab = mklab(); m = os.path.join(lab, "marker.txt")
now = int(time.time())
with open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w") as f:
    for i in range(3):
        f.write(json.dumps({"ts": now - 1500 - i, "event": "PermissionDenied", "pkg": "250-a", "ok": False, "blocked": True}) + "\n")
watchdog(lab, m); watchdog(lab, m)
pr = open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")).read()
assert pr.count("watchdog |") == 1 and "3 classifier" in pr, pr

# 6. a real result closes the running package; inbox falls to 0 and no second run starts
# T-808: a package is closed only when its result AND a commit naming it (T-NNN / pkg-NNN) exist. Give the test its own repo with that
# commit, so the result does not depend on the history of the checkout (a CI clone is shallow and has no T-300 commit).
_repo = tempfile.mkdtemp(prefix="wd-repo-")
_genv = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
subprocess.run(["git", "-C", _repo, "init", "-q"], check=True, capture_output=True, env=_genv)
subprocess.run(["git", "-C", _repo, "commit", "-q", "--allow-empty", "-m", "T-300: the job"], check=True, capture_output=True, env=_genv)
os.environ["UEFN_KIT_REPO"] = _repo
lab = mklab(); m = os.path.join(lab, "marker.txt"); result = os.path.join(lab, "relay", "outbox", "300-a.result.md")
pkg(lab, "inbox", "300-a.md", "do the job")
watchdog(lab, m, result)
assert wait_marker(m), "run not started for the queued package"
assert "started 300-a" in log(lab) and "inbox=0" in log(lab), log(lab)
assert os.path.isfile(result) and not os.listdir(os.path.join(lab, "relay", "inbox"))
open(result, "w").write("Check: python tests/x.py\n1/1 steps passed\n")   # T-818: only a result with its check output closes a package
watchdog(lab, m)
assert "closed 300-a" in log(lab), log(lab)
assert os.path.isfile(os.path.join(lab, "relay", "done", "300-a.md"))
assert not os.path.exists(os.path.join(lab, "relay", "running", "300-a.md"))
os.environ.pop("UEFN_KIT_REPO", None)
assert all("inbox=0" in ln for ln in log(lab).splitlines() if "|" in ln and " | workers (" not in ln), log(lab)   # T-796: worker state lines are not cycle lines

# 7. running empty but own start guard active: reports idle, does not start a second run
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "inbox", "400-a.md")
state = os.path.join(lab, "logs", "watchdog-state.json")
json.dump({"last_start": time.time(), "last_run": time.time() - 300, "last_cod": "idle", "idle_minutes": 0},
          open(state, "w"))
watchdog(lab, m); time.sleep(0.2)
assert not os.path.exists(m), "start guard did not hold"
lines = [ln for ln in log(lab).splitlines() if "|" in ln]
assert "cod=idle" in lines[-1] and "start guard" in lines[-1] and "running=0" in lines[-1], log(lab)
# slow package: running/ holds a Cod package with no activity for hours -> it stays in running/ and the NEXT package starts in parallel;
# OpenCode packages are ignored
lab = mklab(); m = os.path.join(lab, "marker.txt")
pkg(lab, "running", "317-stuck.md", "slow one", parallel=True); pkg(lab, "inbox", "318-next.md", "next job", parallel=True)
open(os.path.join(lab, "relay", "running", "331-oc.md"), "w").write("id: 331\nworker: opencode\ndo: not for cod\n")
open(os.path.join(lab, "relay", "inbox", "336-oc.md"), "w").write("id: 336\nworker: opencode\ndo: not for cod\n")
open(os.path.join(lab, "logs", "agent-console-session.json"), "w").write("{}"); old(os.path.join(lab, "logs", "agent-console-session.json"), 400)
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "next job", "next package was not started in parallel"
assert "SLOW 317-stuck" in log(lab), log(lab)
assert os.path.isfile(os.path.join(lab, "relay", "running", "317-stuck.md")), "slow package was moved"
assert os.path.isfile(os.path.join(lab, "relay", "running", "331-oc.md")) and os.path.isfile(os.path.join(lab, "relay", "inbox", "336-oc.md")), "opencode packages touched"
os.remove(m)
watchdog(lab, m); time.sleep(0.3)
assert not os.path.exists(m), "second parallel start right after the first"
print("test_watchdog slow: ok")
# outbox files of an OpenCode package are not Cod activity
lab = mklab()
open(os.path.join(lab, "relay", "running", "317-c.md"), "w").write("id: 317\ndo: x\n")
open(os.path.join(lab, "relay", "done", "331-oc.md"), "w").write("id: 331\nworker: opencode\ndo: y\n") if os.path.isdir(os.path.join(lab, "relay", "done")) else None
open(os.path.join(lab, "relay", "outbox", "331-oc.result.md"), "w").write("Status: done\n")
open(os.path.join(lab, "logs", "agent-console-session.json"), "w").write("{}"); old(os.path.join(lab, "logs", "agent-console-session.json"), 300)
# T-270: hb is fallback only when activity log is missing or has no row in 24h; recent OpenCode-only rows must not count as Cod.
open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "pkg": "331-oc"}) + "\n")
watchdog(lab, os.path.join(lab, "m.txt"))
import re as _re
assert int(_re.search(r"quiet_min=(\d+)", log(lab)).group(1)) >= 250, log(lab)
# 9. owner 2026-11-25: Cod stopped on its package (Stop event, no result file) and the next package waited 60 minutes because
#    the package was still in running/. A Stop event older than the idle time frees Cod: the next package starts in a new run.
lab = mklab(); m = os.path.join(lab, "m9.txt")
pkg(lab, "running", "356-t-156-a.md", parallel=True); pkg(lab, "inbox", "359-t-172-b.md", "next job", parallel=True)
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": time.time() - 15 * 60, "event": "Stop", "pkg": "356-t-156-a", "blocked": False}) + "\n"); old(act, 15)
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    open(os.path.join(lab, "logs", n), "w").write("{}"); old(os.path.join(lab, "logs", n), 15)
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "next job", "Cod stopped on its package: the next one must start: " + log(lab)

# 10. a Stop event that is only 2 minutes old is not enough: the session may be about to continue
lab = mklab(); m = os.path.join(lab, "m10.txt")
pkg(lab, "running", "356-t-156-a.md", parallel=True); pkg(lab, "inbox", "359-t-172-b.md", "next job", parallel=True)
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": time.time() - 120, "event": "Stop", "pkg": "356-t-156-a", "blocked": False}) + "\n")
watchdog(lab, m); time.sleep(0.5)
assert not os.path.exists(m), "started too early after a fresh Stop"

# 11. owner 2026-11-25: a Stop of 4 minutes is enough to wake Cod (it used to wait 10 minutes)
lab = mklab(); m = os.path.join(lab, "m11.txt")
pkg(lab, "running", "356-t-156-a.md", parallel=True); pkg(lab, "inbox", "359-t-172-b.md", "next job", parallel=True)
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": time.time() - 4 * 60, "event": "Stop", "pkg": "356-t-156-a", "blocked": False}) + "\n"); old(act, 4)
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    open(os.path.join(lab, "logs", n), "w").write("{}"); old(os.path.join(lab, "logs", n), 4)
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "next job", "Stop 4 min old must wake Cod: " + log(lab)


# 11b. owner 2026-11-25 16:35: the LAST event being a SubagentStop (Cod went quiet after its sub-agent finished) counts as waiting too
lab = mklab(); m = os.path.join(lab, "m11b.txt")
pkg(lab, "running", "353-t-198-a.md", parallel=True); pkg(lab, "inbox", "356-t-156-b.md", "next job b", parallel=True)
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": time.time() - 4 * 60, "event": "SubagentStop", "pkg": "353-t-198-a", "blocked": False}) + "\n"); old(act, 4)
for n_ in ("agent-console-session.json", "agent-console-tokens.json"):
    open(os.path.join(lab, "logs", n_), "w").write("{}"); old(os.path.join(lab, "logs", n_), 4)
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "next job b", "SubagentStop 4 min old must wake Cod: " + log(lab)

# 11c. a run started 4 minutes ago that already ended (nothing running, Cod quiet) must not block the next start for 10 minutes
lab = mklab(); m = os.path.join(lab, "m11c.txt")
pkg(lab, "inbox", "360-t-177-mcp.md", "mcp job")
json.dump({"last_start": time.time() - 4 * 60, "last_pkg": "356-t-156", "last_run": time.time() - 300}, open(os.path.join(lab, "logs", "watchdog-state.json"), "w"))
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": time.time() - 4 * 60, "event": "Stop", "pkg": "356-t-156", "blocked": False}) + "\n"); old(act, 4)
for n_ in ("agent-console-session.json", "agent-console-tokens.json"):
    open(os.path.join(lab, "logs", n_), "w").write("{}"); old(os.path.join(lab, "logs", n_), 4)
watchdog(lab, m)
assert wait_marker(m) and open(m).read() == "mcp job", "run ended 4 min ago: the next package must start: " + log(lab)

# 12-15. OpenCode is woken the same way: packages for it wait in inbox, its wake cursor is stale -> one non-interactive `opencode run`
def oc_pkg(lab, name="352-t-194.md"):
    open(os.path.join(lab, "relay", "inbox", name), "w").write("id: x\nworker: opencode\nneeds_mcp: no\ndo: oc job\n")


def oc_heartbeat(lab, minutes):
    hb = os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")
    open(hb, "w").write("state: idle\nlast_poll: 2026-11-25 15:47:44\n"); old(hb, minutes)


def oc_cursor(lab, minutes):
    d = os.path.join(lab, "relay", "lease")
    os.makedirs(d, exist_ok=True)
    moved = time.time() - minutes * 60
    json.dump({"worker": "opencode", "pid": 99999991, "session": "s", "log": "", "started_at": moved,
               "cursor": {"calls": 1, "commit": "", "moved_at": moved}, "state": "running"},
              open(os.path.join(d, "oc-wake.json"), "w", newline="\n"))


def watchdog_oc(lab, marker):
    fake = '%s "%s" "%s" {do}' % (sys.executable, os.path.join(root, "tests", "fake_run.py"), marker)
    r = subprocess.run([sys.executable, wd, "--lab", lab, "--oc-cmd", fake, "--run-cmd", "true"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr


lab = mklab(); m = os.path.join(lab, "oc.txt")
oc_pkg(lab); oc_cursor(lab, 25)
watchdog_oc(lab, m)
assert wait_marker(m) and "OPENCODE-WORKER" in open(m).read(), "OpenCode asleep with work in inbox must be woken: " + log(lab)
assert "woke opencode" in log(lab), log(lab)
assert os.path.isfile(os.path.join(lab, "logs", "opencode-run.log")), "the wake must write its output to logs/opencode-run.log (no console window, errors stay readable)"
os.remove(m); watchdog_oc(lab, m); time.sleep(0.5)
assert not os.path.exists(m), "second wake right after the first (start guard)"

lab = mklab(); m = os.path.join(lab, "oc2.txt")
oc_pkg(lab); oc_cursor(lab, 2)
watchdog_oc(lab, m); time.sleep(0.5)
assert not os.path.exists(m), "OpenCode with a moving wake cursor must not be woken"

lab = mklab(); m = os.path.join(lab, "oc3.txt")
pkg(lab, "inbox", "353-t-198-a.md"); oc_heartbeat(lab, 25)
watchdog_oc(lab, m); time.sleep(0.5)
assert not os.path.exists(m), "a package for Cod does not wake OpenCode"


# 16-17. the watchdog writes OpenCode's heartbeat (provider, model, tokens) while OpenCode has a package running
import sqlite3
sys.path.insert(0, os.path.dirname(wd)); import watchdog as wdmod
def oc_storage(lab):
    dd = os.path.join(lab, "ocstore"); os.makedirs(dd)
    c = sqlite3.connect(os.path.join(dd, "opencode.db")); c.execute("create table message (id text, session_id text, time_created integer, data text)")
    c.execute("insert into message values ('m','s1',1,?)", (json.dumps({"role": "assistant", "providerID": "nvidia", "modelID": "minimax-m3.1", "tokens": {"input": 7, "output": 3, "reasoning": 0, "cache": {"read": 0, "write": 0}}}),))
    c.commit(); c.close(); return dd

def watchdog_store(lab, store):
    r = subprocess.run([sys.executable, wd, "--lab", lab, "--oc-cmd", "", "--run-cmd", "true", "--oc-storage", store], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr

lab = mklab(); store = oc_storage(lab)
open(os.path.join(lab, "relay", "running", "352-t-194.md"), "w").write("worker: opencode\ndo: x\n")
watchdog_store(lab, store)
ev = os.path.join(lab, "plan", "telemetry", "events.jsonl")
rows = [json.loads(x) for x in open(ev).read().splitlines()] if os.path.exists(ev) else []
assert len(rows) == 1 and rows[0]["event"] == "worker_heartbeat" and rows[0]["model"] == "minimax-m3.1" and rows[0]["cmd"] == "352-t-194" and rows[0]["tokens_in"] == 7, rows
lab = mklab(); store = oc_storage(lab)
pkg(lab, "running", "353-t-198-a.md")   # a package for Cod, not OpenCode
watchdog_store(lab, store)
assert not os.path.exists(os.path.join(lab, "plan", "telemetry", "events.jsonl")), "no OpenCode package running: no heartbeat"

# 18-21. abandoned packages (owner 2026-11-25 18:45: three Cod packages sat in running/ for 35 minutes, nobody working on them, queue 'busy')
def quiet_cod(lab, minutes, event="Stop"):
    act = os.path.join(lab, "logs", "cod-activity.jsonl")
    open(act, "w").write(json.dumps({"ts": time.time() - minutes * 60, "event": event, "pkg": "x", "blocked": False}) + "\n"); old(act, minutes)
    for n_ in ("agent-console-session.json", "agent-console-tokens.json"):
        open(os.path.join(lab, "logs", n_), "w").write("{}"); old(os.path.join(lab, "logs", n_), minutes)

lab = mklab(); m = os.path.join(lab, "m18.txt")
for n_ in ("356-t-156-a.md", "360-t-177-b.md", "362-t-186-c.md"):
    pkg(lab, "running", n_, "job " + n_[:3])
quiet_cod(lab, 20)
watchdog(lab, m)
assert "requeued" in log(lab) and wait_marker(m), "abandoned running packages must go back and start again: " + log(lab)
assert open(m).read().startswith("job 356"), open(m).read()

lab = mklab(); m = os.path.join(lab, "m19.txt")
pkg(lab, "running", "356-t-156-a.md", "job")
quiet_cod(lab, 5)
watchdog(lab, m); time.sleep(0.3)
assert "requeued" not in log(lab), "Cod stopped only 5 minutes ago: not abandoned"

lab = mklab(); m = os.path.join(lab, "m20.txt")
pkg(lab, "running", "356-t-156-a.md", "job")
quiet_cod(lab, 20)
json.dump({"requeues": {"356-t-156-a.md": 3}}, open(os.path.join(lab, "logs", "watchdog-state.json"), "w"))
watchdog(lab, m); time.sleep(0.3)
assert "gave up" in log(lab) and os.path.isfile(os.path.join(lab, "relay", "running", "356-t-156-a.md")), "after 3 requeues stop looping: " + log(lab)

# OpenCode: a package in running/ with its heartbeat untouched for an hour goes back to inbox and OpenCode is woken
lab = mklab(); m = os.path.join(lab, "oc20.txt")
open(os.path.join(lab, "relay", "running", "364-t-219.md"), "w").write("id: x\nworker: opencode\ndo: oc job\n")
oc_heartbeat(lab, 60)
watchdog_oc(lab, m)
assert "requeued 364-t-219" in log(lab) and wait_marker(m), "stuck OpenCode package must be requeued and OpenCode woken: " + log(lab)
lab = mklab(); m = os.path.join(lab, "oc21.txt")
open(os.path.join(lab, "relay", "running", "364-t-219.md"), "w").write("id: x\nworker: opencode\ndo: oc job\n")
oc_heartbeat(lab, 20)
watchdog_oc(lab, m); time.sleep(0.3)
assert "requeued" not in log(lab) and not os.path.exists(m), "OpenCode quiet 20 min inside a package: leave it"

# 22. two watchdog processes at the same moment (the guardian and another caller both ran at 18:47 and the second one requeued what the first had just started)
lab = mklab(); m = os.path.join(lab, "m22.txt")
pkg(lab, "inbox", "356-t-156-a.md", "job")
open(os.path.join(lab, "logs", "watchdog.lock"), "w").write(str(time.time()))   # another run is in progress
watchdog(lab, m); time.sleep(0.3)
assert not os.path.exists(m) and not os.path.exists(os.path.join(lab, "logs", "watchdog.log")), "a second concurrent run must do nothing"
os.utime(os.path.join(lab, "logs", "watchdog.lock"), (time.time() - 600, time.time() - 600))   # a stale lock (crashed run) is taken over
watchdog(lab, m)
assert wait_marker(m), "stale lock must not block: " + log(lab)

# 23-24. OpenCode working in an interactive session (no package in running/): its newest message in its own storage still proves it is alive
def oc_storage_at(lab, ts_ms):
    dd = os.path.join(lab, "ocstore2"); os.makedirs(dd)
    c = sqlite3.connect(os.path.join(dd, "opencode.db")); c.execute("create table message (id text, session_id text, time_created integer, data text)")
    c.execute("insert into message values ('m','s1',?,?)", (ts_ms, json.dumps({"role": "assistant", "providerID": "nvidia", "modelID": "minimax-m3.1", "tokens": {"input": 7, "output": 3, "reasoning": 0, "cache": {"read": 0, "write": 0}}})))
    c.commit(); c.close(); return dd

lab = mklab(); store = oc_storage_at(lab, int((time.time() - 120) * 1000))
watchdog_store(lab, store)
ev = os.path.join(lab, "plan", "telemetry", "events.jsonl")
rows = [json.loads(x) for x in open(ev).read().splitlines()] if os.path.exists(ev) else []
assert len(rows) == 1 and rows[0]["event"] == "worker_heartbeat" and rows[0]["last_msg_ts"] > time.time() - 200, rows
lab = mklab(); store = oc_storage_at(lab, int((time.time() - 3 * 3600) * 1000))
watchdog_store(lab, store)
assert not os.path.exists(os.path.join(lab, "plan", "telemetry", "events.jsonl")), "OpenCode silent for 3 hours and no package: no heartbeat"

# 25. the default headless Cod run is a loop: its prompt tells it to ask relay_plan for the next package until nothing is left
assert "{loop}" in wdmod.DEFAULT_RUN_CMD and "relay_plan.py" in wdmod.LOOP_SUFFIX and "nothing is left" in wdmod.LOOP_SUFFIX, (wdmod.DEFAULT_RUN_CMD, wdmod.LOOP_SUFFIX)

# 26. OpenCode's tool events are not Cod activity: a fresh OpenCode row must not block a ready Cod package
lab = mklab(); m = os.path.join(lab, "m26.txt")
open(os.path.join(lab, "relay", "running", "410-t-222.md"), "w").write("id: x\nworker: opencode\ndo: oc job\n")
pkg(lab, "inbox", "411-cod.md", "cod job")
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "pkg": "410-t-222"}) + "\n")
watchdog(lab, m)
assert wait_marker(m) and "started 411-cod" in log(lab), "OpenCode activity must not keep Cod busy: " + log(lab)

# 27. T-838: a recent interactive Cod row is another lane: it does NOT hold the pipeline any more
lab = mklab(); m = os.path.join(lab, "m27.txt")
pkg(lab, "inbox", "412-cod.md", "cod job")
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "pkg": "412-cod.md"}) + "\n")
watchdog(lab, m)
assert wait_marker(m) and "started 412-cod" in log(lab), "recent interactive Cod activity must not block a headless start: " + log(lab)
print("test_watchdog: ok")

# 28. T-270: OpenCode-only activity (hb fresh, no Cod rows) must not make Cod look busy
lab = mklab(); m = os.path.join(lab, "m28.txt")
pkg(lab, "inbox", "468-cod.md", "cod job")
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    pth = os.path.join(lab, "logs", n); open(pth, "w").write("{}")  # fresh shared hb
# cod-activity has recent rows but only for OpenCode-owned pkg
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "pkg": "467-oc"}) + "\n")
open(os.path.join(lab, "relay", "running", "467-oc.md"), "w").write("id: 467\nworker: opencode\ndo: oc\n")
watchdog(lab, m)
assert wait_marker(m) and "started 468-cod" in log(lab), "fresh hb from OpenCode-only rows must not block Cod: " + log(lab)
assert "reason=OpenCode_or_unattributed_activity_ignored" in log(lab), "start decision must say why: " + log(lab)

# 29. T-270: interactive Cod idle (no tool call for >5 min) is idle even if window/session exists
lab = mklab(); m = os.path.join(lab, "m29.txt")
pkg(lab, "inbox", "469-cod.md", "cod job")
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()) - 6*60, "event": "PostToolUse", "pkg": "469-prev", "blocked": False}) + "\n")
old(act, 6)
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    pth = os.path.join(lab, "logs", n); open(pth, "w").write("{}"); old(pth, 6)
watchdog(lab, m)
assert wait_marker(m) and "started 469-cod" in log(lab), "interactive Cod idle 6 min must start: " + log(lab)
assert "reason=Cod_idle_6min_no_tool_call" in log(lab), "start decision must say why: " + log(lab)

# 30. T-838: real recent interactive Cod activity, with nothing in running/, no longer blocks
lab = mklab(); m = os.path.join(lab, "m30.txt")
pkg(lab, "inbox", "470-cod.md", "cod job")
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()) - 30, "event": "PostToolUse", "pkg": "470-prev", "blocked": False}) + "\n")
watchdog(lab, m)
assert wait_marker(m) and "started 470-cod" in log(lab), "interactive activity must not block a headless start: " + log(lab)
assert "Cod busy" not in log(lab), "no busy decision for interactive activity: " + log(lab)

# 31. T-270: two starts in a row - second start guard blocks immediate second run
lab = mklab(); m = os.path.join(lab, "m31.txt")
pkg(lab, "inbox", "471-a.md", "first"); pkg(lab, "inbox", "472-b.md", "second")
watchdog(lab, m)
assert wait_marker(m), "first start missing"
os.remove(m)
watchdog(lab, m); time.sleep(0.5)
assert not os.path.exists(m), "second start must be blocked by guard"
assert log(lab).count("started 471-a") == 1, log(lab)

# 32. T-270: OpenCode stale heartbeat >10 min, startable packages, no live pid -> restarted
lab = mklab(); m = os.path.join(lab, "m32.txt")
oc_pkg(lab, "473-oc.md"); oc_heartbeat(lab, 20)
# force stale oc_last_start but no live pid
stp = os.path.join(lab, "logs", "watchdog-state.json")
json.dump({"oc_last_start": time.time() - 3600, "oc_wake": {"worker":"opencode","pid": 99999999, "session":"s","cursor":{"moved_at": time.time()-3600}}}, open(stp, "w"))
watchdog_oc(lab, m)
assert wait_marker(m) or "woke opencode" in log(lab) or "replaced frozen opencode" in log(lab), "stale OpenCode heartbeat with dead pid must restart: " + log(lab)

# 33. T-270: a fresh row without pkg cannot be attributed to Cod, so it must not keep Cod busy
lab = mklab(); m = os.path.join(lab, "m33.txt")
pkg(lab, "inbox", "474-cod.md", "cod job")
for n in ("agent-console-session.json", "agent-console-tokens.json"):
    pth = os.path.join(lab, "logs", n); open(pth, "w").write("{}")  # fresh shared hb
act = os.path.join(lab, "logs", "cod-activity.jsonl")
open(act, "w").write(json.dumps({"ts": int(time.time()), "event": "PostToolUse", "blocked": False}) + "\n")
watchdog(lab, m)
assert wait_marker(m) and "started 474-cod" in log(lab), "no-pkg rows are not Cod activity: " + log(lab)
assert int(_re.search(r"quiet_min=(\d+)", log(lab)).group(1)) >= 250, log(lab)

# 34. T-270: the OpenCode wake threshold stays 10 min even when the watchdog idle window is shorter
lab = mklab(); m = os.path.join(lab, "m34.txt")
oc_pkg(lab, "475-oc.md"); oc_heartbeat(lab, 12)
r = subprocess.run([sys.executable, wd, "--lab", lab, "--oc-cmd", '"%s" -c "pass"' % sys.executable.replace("\\", "/"), "--run-cmd", "true", "--idle-min", "5"], capture_output=True, text=True, timeout=30)
assert r.returncode == 0, r.stderr
assert "woke opencode" in r.stdout, "12-min stale heartbeat must wake even with idle-min 5: " + r.stdout
print("test_watchdog T-270: ok")

# 35. C1 (T-305): relay_plan.start_decision(worker) is the ONLY 'may run now' decider.
# The watchdog must ask that function and execute what it says - it must not decide on its own.
HOOKS = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import relay_plan as rp_c1
# T-696: T-318 (pkg-518) split the decider in two: start_decision(relay_dir, ...) takes the relay folder and returns run_now/start/
# blocked_reason; start_decision_lab(lab, ...) takes the LAB folder and returns {action, name, reason, ...}. The watchdog uses the lab one.
assert hasattr(rp_c1, "start_decision_lab"), "relay_plan.start_decision_lab(lab, worker) is missing"

_lab = mklab()
pkg(_lab, "inbox", "900-c1.md", "c1 job")
_dec = rp_c1.start_decision_lab(_lab, worker="cod", quiet_min=10)
assert isinstance(_dec, dict), "start_decision must return a decision dict: %r" % (_dec,)
assert "action" in _dec and "name" in _dec and "reason" in _dec, "decision must have action/name/reason: %r" % (_dec,)
assert _dec["action"] == "start" and _dec["name"] == "900-c1.md", "should start the claimable package: %r" % (_dec,)

# The watchdog's own plan reader must go through start_decision, not through plan() alone.
_src = open(wd, encoding="utf-8").read()
assert "relay_plan.start_decision_lab(" in _src, "watchdog must call relay_plan.start_decision(): it is the only 'may run now' decider"
assert "relay_plan.plan(" not in _src, "watchdog must not read the verdict through relay_plan.plan(): start_decision owns that"

# C1 requires the lab hooks copy and the project-template copy to be byte-identical.
LAB_COPY = os.path.join(root, "Claude", "hooks", "relay_plan.py")
TEMPLATE_COPY = os.path.join(root, "project-template", "Claude", "hooks", "relay_plan.py")
assert os.path.isfile(TEMPLATE_COPY), "template copy missing: %s" % TEMPLATE_COPY
if os.path.isfile(LAB_COPY):
    assert open(LAB_COPY, "rb").read() == open(TEMPLATE_COPY, "rb").read(), (
        "lab relay_plan.py and template relay_plan.py must be byte-identical")
print("test_watchdog C1: ok")
