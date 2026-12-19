#!/usr/bin/env python3
"""pkg-438 / T-245: one plain decision line per worker per watchdog cycle, shown on the Architecture node.

Fake relay folders only. No live project, no network, no worker processes beyond a fake marker command.
"""
import json
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import watchdog as W  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fake_worker  # noqa: E402
fake_worker.with_cod()   # a runner has no Claude Code: the watchdog would hold every package as "cod: not installed"
import architecture_data as ad  # noqa: E402

PY = sys.executable.replace("\\", "/")
NOW = int(time.time())
MAX_BYTES = 2 * 1024 * 1024
DECISIONS = ("started", "busy", "quiet-wait", "no-ready", "limit")
FIELDS = {"ts", "worker", "inbox_count", "running_count", "ready_count", "decision", "reason"}
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(prefix="watch-decisions-"), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    os.makedirs(os.path.join(lab, "ocstore"))
    fake_worker.lab_worker(lab)
    return lab


def pkg(lab, folder, name, extra="", worker="cod"):
    with open(os.path.join(lab, "relay", folder, name), "w", newline="\n") as f:
        f.write("id: x\nworker: %s\nrisk: low\n%sdo: job %s\n" % (worker, extra, name))


def heartbeat(lab, minutes):
    p = os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")
    with open(p, "w", newline="\n") as f:
        f.write("state: idle\nlast_poll: now\n")
    t = time.time() - minutes * 60
    os.utime(p, (t, t))


def decision_rows(lab):
    p = os.path.join(lab, "logs", "watchdog-decisions.jsonl")
    if not os.path.isfile(p):
        return []
    out = []
    for ln in open(p, encoding="utf-8").read().splitlines():
        if ln.startswith("{"):
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
    return out


def last(lab, worker):
    hits = [r for r in decision_rows(lab) if r.get("worker") == worker]
    return hits[-1] if hits else {}


def marker_cmd(lab, name="marker.txt"):
    path = os.path.join(lab, name).replace("\\", "/")
    return '%s -c "import sys;open(sys.argv[1],\'w\').write(\'ran\')" %s' % (PY, path)


def cycle(lab, run_cmd=None, oc_cmd="", **kw):
    args = {"run_cmd": run_cmd or "pass", "oc_cmd": oc_cmd, "now": NOW, "oc_storage": os.path.join(lab, "ocstore")}
    args.update(kw)
    return W.run(lab, **args)


def shape(row):
    return set(row) == FIELDS and row.get("decision") in DECISIONS and isinstance(row.get("reason"), str) and bool(row["reason"].strip())


# 1. started: a ready Cod package is claimed and the decision says so in plain words
lab = mklab()
pkg(lab, "inbox", "500-a.md")
cycle(lab, marker_cmd(lab))
d = last(lab, "cod")
check("started: decision line has the agreed fields", shape(d), str(d))
check("started: ready count came from relay_plan before the claim", d.get("inbox_count") == 1 and d.get("running_count") == 0 and d.get("ready_count") == 1, str(d))
check("started: plain reason names the package", d.get("decision") == "started" and "500-a" in d.get("reason", ""), str(d))
check("started: the other worker gets a line too", shape(last(lab, "opencode")), str(last(lab, "opencode")))

# 2. busy: all parallel slots are taken, so the ready package waits
lab = mklab()
for i in range(5):
    pkg(lab, "running", "51%d-r.md" % i)
pkg(lab, "inbox", "520-b.md")
cycle(lab, marker_cmd(lab))
d = last(lab, "cod")
check("busy: decision is busy with a plain reason", d.get("decision") == "busy" and "slot" in d.get("reason", ""), str(d))
check("busy: counts show the queue and the full slots", d.get("inbox_count") == 1 and d.get("running_count") == 5, str(d))

# 3. quiet-wait: a start just happened, so the watchdog waits instead of starting two runs
lab = mklab()
pkg(lab, "inbox", "530-c.md")
state = os.path.join(lab, "logs", "watchdog-state.json")
with open(state, "w", newline="\n") as f:
    json.dump({"last_start": NOW - 60, "last_run": NOW - 300, "last_cod": "idle", "idle_minutes": 0}, f)
cycle(lab, marker_cmd(lab))
d = last(lab, "cod")
check("quiet-wait: decision is quiet-wait after a recent start", d.get("decision") == "quiet-wait" and "just started" in d.get("reason", ""), str(d))
check("quiet-wait: ready work is still counted", d.get("ready_count") == 1, str(d))

# 4. no-ready: relay_plan holds the package behind an unmet dependency
lab = mklab()
pkg(lab, "inbox", "540-d.md", "after: 999\n")
cycle(lab, marker_cmd(lab))
d = last(lab, "cod")
check("no-ready: decision is no-ready with the plan reason", d.get("decision") == "no-ready" and "after 999" in d.get("reason", ""), str(d))
check("no-ready: ready count is zero", d.get("ready_count") == 0, str(d))

# 5. limit: the budget governor holds a paid start and no free route is configured
lab = mklab()
pkg(lab, "inbox", "550-e.md")
# T-696: pkg-438 made model_route the route picker; budget_gate is only the fallback when model_route cannot be imported.
# The limit now comes from model_route.governor(), so that is what this case simulates (same answer: free mode, usage limit reached).
original = W.model_route.governor
W.model_route.governor = lambda _view, _project, _now, _func=None: ("free", "the usage limit was reached", NOW + 3600, "weekly_used_pct=99")
try:
    cycle(lab, marker_cmd(lab), free_cmd="")
finally:
    W.model_route.governor = original
d = last(lab, "cod")
check("limit: decision is limit with the reason in plain words", d.get("decision") == "limit" and "limit" in d.get("reason", ""), str(d))

# 6. OpenCode: its decisions use the same line, one per cycle
lab = mklab()
pkg(lab, "inbox", "560-f.md", worker="opencode")
heartbeat(lab, 25)
cycle(lab, oc_cmd=marker_cmd(lab, "oc.txt"))
d = last(lab, "opencode")
check("opencode started: a stale heartbeat with ready work wakes it", d.get("decision") == "started" and "OpenCode" in d.get("reason", ""), str(d))

lab = mklab()
pkg(lab, "inbox", "561-g.md", worker="opencode")
heartbeat(lab, 2)
# T-696: C2 (T-287) made the oc-wake lease cursor the freshness source for a wake; the heartbeat only names the reason. A fresh cursor
# (a wake that is still moving) is what holds a second wake.
os.makedirs(os.path.join(lab, "relay", "lease"), exist_ok=True)
with open(os.path.join(lab, "relay", "lease", "oc-wake.json"), "w") as f:
    json.dump({"worker": "opencode", "pid": 99999991, "session": "s", "log": "", "started_at": NOW - 120,
               "cursor": {"calls": 1, "commit": "", "moved_at": NOW - 120}, "state": "running"}, f)
cycle(lab, oc_cmd=marker_cmd(lab, "oc2.txt"))
d = last(lab, "opencode")
check("opencode quiet-wait: a fresh heartbeat holds the wake", d.get("decision") == "quiet-wait" and "heartbeat" in d.get("reason", ""), str(d))

lab = mklab()
pkg(lab, "inbox", "562-h.md", "after: 999\n", worker="opencode")
heartbeat(lab, 25)
cycle(lab, oc_cmd=marker_cmd(lab, "oc3.txt"))
d = last(lab, "opencode")
check("opencode no-ready: relay_plan holds the package", d.get("decision") == "no-ready" and "after 999" in d.get("reason", ""), str(d))

# 7. the decision file rolls instead of growing past 2 MB
lab = mklab()
p = os.path.join(lab, "logs", "watchdog-decisions.jsonl")
with open(p, "w", newline="\n") as f:
    f.write("{" + "x" * (MAX_BYTES + 100) + "}\n")
cycle(lab)
check("roll: file stays under 2 MB", os.path.getsize(p) <= MAX_BYTES, str(os.path.getsize(p)))
check("roll: the newest lines survive the roll", bool(last(lab, "cod")) and bool(last(lab, "opencode")))

# 8. the Architecture node shows the last line per worker
lab = mklab()
p = os.path.join(lab, "logs", "watchdog-decisions.jsonl")
with open(p, "w", newline="\n") as f:
    for row in ({"ts": NOW, "worker": "cod", "inbox_count": 1, "running_count": 0, "ready_count": 1, "decision": "started", "reason": "started 500-a, a slot was free"},
                {"ts": NOW + 1, "worker": "opencode", "inbox_count": 2, "running_count": 0, "ready_count": 1, "decision": "quiet-wait", "reason": "the heartbeat is fresh"}):
        f.write(json.dumps(row) + "\n")
_old_home = {k: os.environ.get(k) for k in ("HOME", "USERPROFILE")}
os.environ["HOME"] = os.environ["USERPROFILE"] = os.path.join(lab, "fakehome")
try:
    payload = ad.payload(lab, now=NOW + 2, since=60)
finally:
    for k, v in _old_home.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
seen = payload.get("nodes", {}).get("watchdog", {}).get("decisions", [])
check("page data: the last line of each worker is on the watchdog node", [r.get("worker") for r in seen] == ["cod", "opencode"] and [r.get("decision") for r in seen] == ["started", "quiet-wait"], str(seen))
m = json.load(open(os.path.join(ROOT, "project-template", "Claude", "hooks", "architecture.json"), encoding="utf-8"))
check("page map: the watchdog node exists once", sum(n["id"] == "watchdog" for n in m["nodes"]) == 1)
page = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-flow.html"), encoding="utf-8").read()
check("page renders the watchdog decision lines", 'n.id==="watchdog"' in page and "decisions" in page)

print("test_watchdog_decisions: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
