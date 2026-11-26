"""T-219: one package track runs planner > orchestrator > relay > worker > provider > gate > integration > release."""
import json
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import architecture_data as ad
import package_events as pe

checks = []
tmp = tempfile.mkdtemp()
old = {k: os.environ.get(k) for k in ("HOME", "USERPROFILE", "DREAM_ROUTER_HOME", "DREAM_ROUTER_CALLS")}
os.environ["HOME"] = os.environ["USERPROFILE"] = os.environ["DREAM_ROUTER_HOME"] = os.path.join(tmp, "home")
os.environ.pop("DREAM_ROUTER_CALLS", None)
try:
    cd = os.path.join(tmp, "Claude")
    for sub in ("logs", "relay/running", "relay/outbox", "relay/done", "plan/telemetry", "docs"):
        os.makedirs(os.path.join(cd, sub))
    now = int(time.time())
    iso = lambda dt: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - dt))
    open(os.path.join(cd, "relay", "running", "395-t-219-e2e.md"), "w").write("id: pkg-395\nworker: cod\n")
    os.utime(os.path.join(cd, "relay", "running", "395-t-219-e2e.md"), (now - 50, now - 50))
    ev = os.path.join(cd, "plan", "telemetry", "events.jsonl")
    rows = [
        {"event": "assigned", "pkg": "395", "worker": "cod", "ts": iso(50)},
        {"event": "worker_heartbeat", "worker": "cod", "cmd": "395", "provider": "nvidia", "model": "minimax-m3.1", "free": True, "ts": iso(40)},
        {"event": "worker_heartbeat", "worker": "cod", "cmd": "395", "provider": "router", "model": "claude-plan/claude", "free": False, "ts": iso(35)},
        {"event": "gate", "pkg": "395", "worker": "cod", "ts": iso(20)},
        {"event": "integration", "pkg": "395", "sha": "abc1234", "ts": iso(10)},
        {"event": "release", "pkg": "395", "sha": "abc1234", "ts": iso(5)},
    ]
    open(ev, "w").write("".join(json.dumps(r) + "\n" for r in rows))
    open(os.path.join(cd, "logs", "router-calls.jsonl"), "w").write(
        json.dumps({"ts": iso(30), "event": "router_call", "track": "cmd-395", "model": "ok/m", "agent": "coder"}) + "\n")
    p = ad.payload(cd, since=3600, now=now, map_path=os.path.join(HOOKS, "architecture.json"))
    t = {x["id"]: x for x in p["tracks"]}["cmd-395"]
    path = t["path"]
    want = ["planner", "orchestrator", "relay", "cod"]
    checks.append(("path starts planner>orchestrator>relay>worker", path[:4] == want))
    for a, b in (("cod", "free"), ("cod", "router"), ("router", "paid"), ("gate", "integ"), ("integ", "release_notes")):
        checks.append(("path has hop %s>%s" % (a, b), any(path[i] == a and path[i + 1] == b for i in range(len(path) - 1))))
    checks.append(("path ends at the release", path[-1] == "release_notes" and path.index("gate") > path.index("cod")))
    checks.append(("release event carries the merged sha", any("abc1234" in e["text"] for e in t["events"] if e["node"] == "release_notes")))
    checks.append(("router call with agent stays on the package", t["router_calls"] >= 1 and any(e["node"] == "router" and "coder" in e["text"] for e in t["events"])))
    checks.append(("every path node exists in the map", all(n in {x["id"] for x in json.load(open(os.path.join(HOOKS, "architecture.json")))["nodes"]} for n in path)))
    # writer: assigned once
    cd2 = os.path.join(tmp, "Claude2")
    checks.append(("emit writes assigned", pe.emit(cd2, "assigned", "400", "opencode")))
    checks.append(("emit assigned is idempotent", not pe.emit(cd2, "assigned", "400", "opencode")))
    checks.append(("emit refuses unknown event", not pe.emit(cd2, "nope", "400")))
    # old tracks still render
    open(os.path.join(cd, "logs", "router-calls.jsonl"), "a").write(json.dumps({"ts": iso(3), "event": "router_call", "track": "session", "model": "x", "agent": ""}) + "\n")
    p2 = ad.payload(cd, since=3600, now=now, map_path=os.path.join(HOOKS, "architecture.json"))
    checks.append(("old session track still renders", "session" in {x["id"] for x in p2["tracks"]}))
    # router: env var names the package
    sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
    import dream_router as dr
    os.environ["DREAM_PACKAGE_ID"] = "pkg-395"
    checks.append(("router call without header takes the package env var", dr._call_track({}, {}) == "cmd-395"))
    os.environ.pop("DREAM_PACKAGE_ID")
    checks.append(("router call without env stays session", dr._call_track({}, {}) == "session"))
finally:
    for k, v in old.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(tmp, ignore_errors=True)
bad = [n for n, ok in checks if not ok]
for n in bad:
    print("FAIL:", n)
print("architecture e2e ok (%d checks)" % len(checks) if not bad else "architecture e2e FAILED (%d of %d)" % (len(bad), len(checks)))
sys.exit(1 if bad else 0)
