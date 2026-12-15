"""Architecture page: the map file is consistent, the live data is rebuilt from the logs, the page and the server route exist."""
import json
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import architecture_data as ad

checks = []
m = json.load(open(os.path.join(HOOKS, "architecture.json"), encoding="utf-8"))
ids = [n["id"] for n in m["nodes"]]
checks.append(("node ids are unique", len(ids) == len(set(ids))))
checks.append(("every node sits inside the grid", all(0 <= n["col"] < len(m["columns"]) and 0 <= n["row"] < m["rows"] for n in m["nodes"])))
checks.append(("no two nodes share a cell", len({(n["col"], n["row"]) for n in m["nodes"]}) == len(ids)))
checks.append(("every flow step is a known node", all(s in ids for f in m["flows"] for s in f["steps"])))
checks.append(("every flow has at least 3 steps", all(len(f["steps"]) >= 3 for f in m["flows"])))
for need in ("brain", "brain_agents", "hook_session", "hook_pre", "agents", "skills", "router", "mcp", "toolsets", "relay", "gate", "opencode", "cod", "planner"):
    checks.append(("map has node " + need, need in ids))
checks.append(("a second brain flow exists", any(f["id"] == "brain" for f in m["flows"])))

# live data from a synthetic project
tmp = tempfile.mkdtemp()
_old_home = {k: os.environ.get(k) for k in ("HOME", "USERPROFILE")}
os.environ["HOME"] = os.environ["USERPROFILE"] = os.path.join(tmp, "home")  # the user-level folders must not leak into the test
try:
    cd = os.path.join(tmp, "Claude")
    for sub in ("logs", "relay/inbox", "relay/running", "relay/done", "relay/outbox", "docs"):
        os.makedirs(os.path.join(cd, sub))
    os.makedirs(os.path.join(tmp, ".opencode", "agents"))
    open(os.path.join(tmp, ".opencode", "agents", "coder.md"), "w").write("---\nname: coder\ndescription: writes code\n---\n")
    open(os.path.join(tmp, ".opencode", "agents", "second-brain-scout.md"), "w").write("---\ndescription: reads the vault\n---\n")
    os.makedirs(os.path.join(tmp, ".opencode", "skills", "verse-patterns"))
    open(os.path.join(tmp, ".opencode", "skills", "verse-patterns", "SKILL.md"), "w").write("---\ndescription: verse\n---\n")
    os.makedirs(os.path.join(tmp, ".opencode", "plugins", "dream-team"))
    open(os.path.join(tmp, ".opencode", "plugins", "dream-team", "bridge.py"), "w", encoding="utf-8").write(
        'run_py("read_guard.py", [], payload)\nrun_wrapper("session-start-reminder", payload)\nrun_py("brain_brief.py", ["start"], payload)\n')
    now = int(time.time())
    loc = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now - 30))
    open(os.path.join(cd, "logs", "task-status.log"), "w").write("%s T-129 -> In progress 10%% - picked up package 313\n" % loc)
    open(os.path.join(cd, "relay", "running", "313-t-129-lab-kit-parity.md"), "w").write("id: pkg-313\nworker: opencode\n")
    # T-603: "running" needs a valid lease (cursor moved inside the worker's TTL)
    os.makedirs(os.path.join(cd, "relay", "lease"), exist_ok=True)
    json.dump({"worker": "opencode", "state": "running", "claimed_at": now - 30, "cursor": {"calls": 1, "commit": "", "moved_at": now - 30}},
              open(os.path.join(cd, "relay", "lease", "313.json"), "w"))
    open(os.path.join(cd, "relay", "inbox", "314-t-135-lint.md"), "w").write("id: pkg-314\nworker: cod\n")
    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - 20))
    open(os.path.join(cd, "logs", "agent-console.jsonl"), "w").write(json.dumps({"ts": iso, "event": "start", "agent": "coder", "desc": "x"}) + "\n")
    call_ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - 10))
    open(os.path.join(cd, "logs", "router-calls.jsonl"), "w").write(json.dumps(
        {"ts": call_ts, "event": "router_call", "track": "cmd-313", "model": "ok/good-coder-model", "agent": ""}) + "\n")
    os.makedirs(os.path.join(tmp, "home", ".dream-router"), exist_ok=True)
    open(os.path.join(tmp, "home", ".dream-router", "router-calls.jsonl"), "w").write(json.dumps(
        {"ts": call_ts, "event": "router_call", "track": "task-T-159", "model": "claude-plan/claude", "agent": ""}) + "\n")
    p = ad.payload(cd, since=3600, now=now, map_path=os.path.join(HOOKS, "architecture.json"))
    r = p["registry"]
    checks.append(("registry lists the agents of the folder", [a["name"] for a in r["agents"]] == ["coder", "second-brain-scout"] or {"coder", "second-brain-scout"} <= {a["name"] for a in r["agents"]}))
    checks.append(("registry lists the skills", any(s["name"] == "verse-patterns" for s in r["skills"])))
    checks.append(("registry reads hooks from the OpenCode plugin bridge", {h["script"] for h in r["hooks"]} >= {"read_guard.py", "brain_brief.py"}))
    checks.append(("second brain block lists its agent and hook", r["brain"]["agents"] == ["second-brain-scout"] and r["brain"]["hooks"] == ["brain_brief.py"]))
    ids_t = {t["id"]: t for t in p["tracks"]}
    checks.append(("the running command becomes an active track", "cmd-313" in ids_t and ids_t["cmd-313"]["state"] == "active"))
    checks.append(("the track joins the roadmap task through the package number", any(e["node"] == "plan" for e in ids_t["cmd-313"]["events"])))
    checks.append(("the worker header picks the node", "opencode" in ids_t["cmd-313"]["path"] and ids_t["cmd-313"]["executor"] == "OpenCode"))
    checks.append(("the queued command is its own track starting at the planner", ids_t["cmd-314"]["path"][:2] == ["planner", "relay"]))
    checks.append(("agent events make a session track on the agents node", "agents" in ids_t["session"]["path"]))
    checks.append(("node badges count the relay folders", p["nodes"]["relay"]["badge"] == "1 queued · 1 running"))
    checks.append(("the routed call is an event of its command track", ids_t["cmd-313"]["router_calls"] == 1 and any(e["node"] == "router" and "ok/good-coder-model" in e["text"] for e in ids_t["cmd-313"]["events"])))
    checks.append(("router calls from the router home become task tracks", "task-T-159" in ids_t and ids_t["task-T-159"]["router_calls"] == 1))
    checks.append(("the router node counts calls in the window", p["nodes"]["router"]["badge"] == "2 calls"))
    keeper_line = p["nodes"]["free"].get("keeper") or ""
    checks.append(("architecture carries the keeper line", keeper_line.startswith("keeper: last run ")
                   and "calls today" in keeper_line))
    checks.append(("every path node exists in the map", all(n in ids for t in p["tracks"] for n in t["path"])))
    # T-161: long-running agent with a heartbeat is in use, idle one shows its last activity
    ev2 = [{"t": now - 7200, "node": "agents", "track": "s1", "text": "start longrun: x"},
           {"t": now - 20, "node": "router", "track": "s1", "text": "router call"},
           {"t": now - 7000, "node": "agents", "track": "s2", "text": "start idle: x"},
           {"t": now - 6900, "node": "agents", "track": "s2", "text": "stop idle: x"}]
    ai = ad.agents_inuse(ev2, now, 1800, False)
    checks.append(("agent started 2h ago with a recent heartbeat is in use", ai["longrun"]["in_use"] is True))
    checks.append(("idle agent is not in use and keeps its last activity", ai["idle"]["in_use"] is False and ai["idle"]["last"] == now - 6900))
    checks.append(("agent without heartbeat past the window is not in use", ad.agents_inuse(ev2[:1], now, 1800, False)["longrun"]["in_use"] is False))
    checks.append(("an open relay task keeps a started agent in use", ad.agents_inuse(ev2[:1], now, 1800, True)["longrun"]["in_use"] is True))
    checks.append(("payload carries agents_inuse", "coder" in p["agents_inuse"]))
    empty_home = os.path.join(tmp, "empty-home")
    os.environ["HOME"] = os.environ["USERPROFILE"] = os.environ["DREAM_ROUTER_HOME"] = empty_home
    os.environ.pop("DREAM_ROUTER_CALLS", None)
    empty = ad.payload(os.path.join(tmp, "nothing"), since=60, now=now, map_path=os.path.join(HOOKS, "architecture.json"))
    checks.append(("a folder without logs gives an empty but valid payload", empty["tracks"] == [] and "registry" in empty))
finally:
    for _k, _v in _old_home.items():
        if _v is None:
            os.environ.pop(_k, None)
        else:
            os.environ[_k] = _v
    shutil.rmtree(tmp, ignore_errors=True)

page = open(os.path.join(HOOKS, "agent-console-flow.html"), encoding="utf-8").read()
for need in ('id="arch"', 'id="aTl"', 'id="aReg"', 'id="aFlows"', 'fetch("/architecture?window="', "Second brain", "router call", "keeper:"):
    checks.append(("page has " + need, need in page))
checks.append(("page still has the shared header with the nine-page menu", page.count('href="agent-console-') >= 9 and "kit-header-unify" in page))
checks.append(("old flow-of-flows scene is gone", 'id="uholder"' not in page and 'id="flow-station-rows"' not in page and "decisionHistory" not in page))
server = open(os.path.join(HOOKS, "agent-console-server.py"), encoding="utf-8").read()
checks.append(("server routes /architecture before /flow", server.index('"/architecture"') < server.index('self.path.startswith("/flow")')))
checks.append(("the page file is still served for /flow", 'self.path.startswith("/flow")' in server))

bad = [n for n, ok in checks if not ok]
for n, ok in checks:
    if not ok:
        print("FAIL:", n)
print("architecture ok (%d checks)" % len(checks) if not bad else "architecture FAILED (%d of %d)" % (len(bad), len(checks)))
sys.exit(1 if bad else 0)
