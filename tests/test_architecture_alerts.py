"""Architecture page (owner 2026-11-25): red alert on Cod / OpenCode when they are stopped while the roadmap still has work;
agents, skills and free models show what is really in use right now (from cod-activity, router calls)."""
import os, sys, json, time, tempfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import architecture_data as a
import cod_activity as ca
bad = []
now = int(time.time())
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def lab(todo=3, cod_age=None, oc_age=None, oc_pkg=False, extra=None, router=None):
    d = tempfile.mkdtemp()
    for s in ("inbox", "running", "outbox", "done", "later"):
        os.makedirs(os.path.join(d, "relay", s))
    os.makedirs(os.path.join(d, "docs")); os.makedirs(os.path.join(d, "logs")); os.makedirs(os.path.join(d, "plan", "telemetry"))
    open(os.path.join(d, "docs", "ROADMAP.md"), "w").write("".join("| T-%d | x | To do |\n" % i for i in range(todo)))
    rows = list(extra or [])
    if cod_age is not None:
        rows.append({"ts": now - cod_age, "event": "PostToolUse", "tool": "Bash", "pkg": "1"})
    open(os.path.join(d, "logs", "cod-activity.jsonl"), "w").write("\n".join(json.dumps(r) for r in rows))
    if oc_age is not None:
        p = os.path.join(d, "relay", "outbox", "HEARTBEAT-opencode.md"); open(p, "w").write("state: idle")
        os.utime(p, (now - oc_age, now - oc_age))
    if oc_pkg:
        open(os.path.join(d, "relay", "inbox", "352-t-194.md"), "w").write("worker: opencode\n")
    if router:
        open(os.path.join(d, "logs", "router-calls.jsonl"), "w").write("\n".join(json.dumps(r) for r in router))
    return d


def nodes(d):
    return a.payload(d, now=now)["nodes"]


# 1. stopped Cod with a full roadmap -> alert with the minutes
n = nodes(lab(cod_age=25 * 60))
if "25" not in n["cod"].get("alert", ""): bad.append("cod stopped 25 min must alert: %r" % n["cod"].get("alert"))
# 2. working Cod -> no alert
if nodes(lab(cod_age=60))["cod"].get("alert"): bad.append("working cod must not alert")
# 3. empty roadmap -> no alert even if idle
if nodes(lab(todo=0, cod_age=3600))["cod"].get("alert"): bad.append("nothing to do: no alert")
# 4. opencode: stale heartbeat + roadmap work
if not nodes(lab(oc_age=30 * 60, oc_pkg=True))["opencode"].get("alert"): bad.append("opencode stale heartbeat must alert")
if nodes(lab(oc_age=60, oc_pkg=True))["opencode"].get("alert"): bad.append("fresh opencode heartbeat must not alert")
# 4b. OpenCode working on a running package for 16 minutes without touching its heartbeat is a long turn, not a stop
d = lab(oc_age=16 * 60); open(os.path.join(d, "relay", "running", "364-t-219.md"), "w").write("worker: opencode\n")
if nodes(d)["opencode"].get("alert"): bad.append("opencode mid-package, heartbeat 16 min: no alert")
d = lab(oc_age=40 * 60); open(os.path.join(d, "relay", "running", "364-t-219.md"), "w").write("worker: opencode\n")
if not nodes(d)["opencode"].get("alert"): bad.append("opencode mid-package, heartbeat 40 min: alert")
# 4c. OpenCode whose token counters have not moved for 25 minutes while a package runs is stuck (probably a permission prompt), even if its heartbeat looks fresh
d = lab(oc_age=60); open(os.path.join(d, "relay", "running", "364-t-219.md"), "w").write("worker: opencode\n")
hb = [{"event": "worker_heartbeat", "ts": iso(now - m * 60), "worker": "opencode", "cmd": "364", "provider": "opencode", "model": "big-pickle", "tokens_in": 100, "tokens_out": 5} for m in (30, 25, 20, 15, 10, 5, 1)]
open(os.path.join(d, "plan", "telemetry", "events.jsonl"), "w").write("\n".join(json.dumps(r) for r in hb))
al = nodes(d)["opencode"].get("alert", "")
if "token" not in al: bad.append("frozen token counters must alert: %r" % al)
hb[-1]["tokens_in"] = 150   # moved 1 minute ago
open(os.path.join(d, "plan", "telemetry", "events.jsonl"), "w").write("\n".join(json.dumps(r) for r in hb))
if nodes(d)["opencode"].get("alert"): bad.append("counters moved a minute ago: no alert")
# 4d. owner 2026-11-25 18:46: nobody is working, so nothing may look active (a package sitting in running/ is not activity)
d = lab(cod_age=40 * 60)
open(os.path.join(d, "relay", "running", "356-t-156.md"), "w").write("worker: cod\n")
open(os.path.join(d, "relay", "running", "364-t-219.md"), "w").write("worker: opencode\n")
for f_ in ("356-t-156.md", "364-t-219.md"):
    os.utime(os.path.join(d, "relay", "running", f_), (now - 40 * 60, now - 40 * 60))   # claimed 40 minutes ago
hb = [{"event": "worker_heartbeat", "ts": iso(now - m * 60), "worker": "opencode", "cmd": "364", "provider": "opencode", "model": "big-pickle", "tokens_in": 100, "tokens_out": 5} for m in (30, 25, 20, 15, 10, 5, 1)]
open(os.path.join(d, "plan", "telemetry", "events.jsonl"), "w").write("\n".join(json.dumps(r) for r in hb))
pl = a.payload(d, now=now)
if any(t["state"] == "active" for t in pl["tracks"] if t["id"].startswith("cmd-")): bad.append("tracks of idle workers must not be active: %r" % [(t["id"], t["state"]) for t in pl["tracks"]])
if pl["nodes"]["cod"].get("active") or pl["nodes"]["opencode"].get("active"): bad.append("idle workers must not light up")
if pl["nodes"]["opencode"]["badge"].startswith("working") or pl["nodes"]["opencode"].get("live"): bad.append("frozen tokens are not 'working': %r" % pl["nodes"]["opencode"]["badge"])
if pl["nodes"]["free"].get("live"): bad.append("frozen heartbeats are not a model in use now")
# 4e. OpenCode inside an interactive session: HEARTBEAT file stale, no package in running/, but its newest message is 1 minute old -> seen as working, no alert
d = lab(oc_age=120 * 60, oc_pkg=True)
hb = [{"event": "worker_heartbeat", "ts": iso(now - (5 - i) * 60), "worker": "opencode", "cmd": "(session)", "provider": "opencode", "model": "big-pickle", "tokens_in": 100, "tokens_out": 5, "last_msg_ts": now - (5 - i) * 60 - 20} for i in range(5)]
open(os.path.join(d, "plan", "telemetry", "events.jsonl"), "w").write("\n".join(json.dumps(r) for r in hb))
pl = a.payload(d, now=now)["nodes"]["opencode"]
if not pl.get("active") or pl.get("alert") or not str(pl.get("badge")).startswith("working"): bad.append("opencode with a message 1 min ago must look working: %r" % pl)
# 5. agents and skills in use now come from cod-activity rows
n = nodes(lab(cod_age=10, extra=[{"ts": now - 20, "event": "PostToolUse", "tool": "Task", "agent": "verse-dev", "pkg": "1"},
                                  {"ts": now - 5, "event": "PostToolUse", "tool": "Skill", "skill": "superpowers:test-driven-development", "pkg": "1"},
                                  {"ts": now - 4000, "event": "PostToolUse", "tool": "Task", "agent": "old-one", "pkg": "1"}]))
if [x["name"] for x in n["agents"].get("live", [])] != ["verse-dev"]: bad.append("agents live: %r" % n["agents"].get("live"))
if [x["name"] for x in n["skills"].get("live", [])] != ["superpowers:test-driven-development"]: bad.append("skills live: %r" % n["skills"].get("live"))
if "1 active" not in n["agents"]["badge"]: bad.append("agents badge: %r" % n["agents"]["badge"])
# 6. free models in use now also from router calls (no worker heartbeat needed); paid plan is not counted
n = nodes(lab(cod_age=10, router=[{"event": "router_call", "model": "nvidia/minimax-m3.1", "ts": iso(now - 30)},
                                   {"event": "router_call", "model": "claude-plan/claude-x", "ts": iso(now - 10)},
                                   {"event": "router_call", "model": "kilo/glm-5", "ts": iso(now - 4000)}]))
if [v["model"] for v in n["free"].get("live", [])] != ["nvidia/minimax-m3.1"]: bad.append("free live from router: %r" % n["free"].get("live"))
# 7. the activity hook records the sub-agent and the skill it saw
r = ca.build_row({"hook_event_name": "PostToolUse", "tool_name": "Task", "tool_input": {"subagent_type": "verse-dev"}}, tempfile.mkdtemp())
if r.get("agent") != "verse-dev": bad.append("hook must record the agent: %r" % r)
r = ca.build_row({"hook_event_name": "PostToolUse", "tool_name": "Skill", "tool_input": {"skill": "brainstorming"}}, tempfile.mkdtemp())
if r.get("skill") != "brainstorming": bad.append("hook must record the skill: %r" % r)
# 8. the chain of a Cod session starts at the Cod node and goes through the guard, the MCP server and the toolset
d = lab(cod_age=100000, extra=[{"ts": now - 30, "event": "PostToolUse", "tool": "mcp__unreal-mcp__list_actors", "pkg": "1"},
                               {"ts": now - 20, "event": "PostToolUse", "tool": "Skill", "skill": "brainstorming", "pkg": "1"}])
tr = [t for t in a.payload(d, now=now)["tracks"] if t["id"] == "session"]
path = tr[0]["path"] if tr else []
if path[:4] != ["cod", "hook_pre", "mcp", "toolsets"]: bad.append("session chain must start cod>hook_pre>mcp>toolsets: %r" % path)
if "skills" not in path: bad.append("a skill call must pass through the skills node: %r" % path)
print(("PASS " if not bad else "FAIL ") + "Architecture alerts and live agents, skills, free models" + ("" if not bad else ": " + "; ".join(bad)))
