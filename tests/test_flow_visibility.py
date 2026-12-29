#!/usr/bin/env python3
"""T-853: the Flow page always says what the pipeline is doing (live sub-agents, waiting/paused/stopped packages, failures, missing actors)."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import architecture_data as ad  # noqa: E402

MAP = os.path.join(HOOKS, "architecture.json")
now = int(time.time())
tmp = tempfile.TemporaryDirectory()
os.environ["DREAM_ROUTER_HOME"] = os.path.join(tmp.name, "router")
os.environ.pop("DREAM_ROUTER_CALLS", None)
cd = os.path.join(tmp.name, "Claude")


def put(rel, text):
    p = os.path.join(cd, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def payload():
    return ad.payload(cd, since=3600, now=now, map_path=MAP)


def lease(**kw):
    d = {"claimed_at": now - 900, "lease_until": now + 900, "cursor": {"moved_at": now - 600}}
    d.update(kw)
    put("relay/lease/872.json", json.dumps(d))


# 1. a sub-agent shows when it STARTS, through the real hook, with its tool calls attributed to it
env = dict(os.environ, UEFN_LAB=cd, UEFN_PACKAGE_ID="pkg-872", UEFN_COD_SAY="0", KIT_BATCH_SECONDS="0")


def hook(payload_):
    subprocess.run([sys.executable, os.path.join(HOOKS, "cod_activity.py")], input=json.dumps(payload_), env=env, text=True, check=True)


hook({"hook_event_name": "SubagentStart", "agent_type": "intent-reviewer", "agent_id": "a1"})
put("relay/running/872-t-853-flow.md", "id: pkg-872\ntitle: [Cod] T-853 Flow page\nworker: cod\nmodel: haiku\n")
lease(cursor={"moved_at": now})
now = int(time.time())
p = payload()
assert [a["name"] for a in p["nodes"]["agents"]["live"]] == ["intent-reviewer"], p["nodes"]["agents"]
assert "intent-reviewer" in p["nodes"]["reviewers"]["badge"]
assert "sub-agent intent-reviewer" in p["nodes"]["cod"]["now"] and "model haiku" in p["nodes"]["cod"]["now"], p["nodes"]["cod"]["now"]
hook({"hook_event_name": "PostToolUse", "tool_name": "Read", "agent_type": "intent-reviewer", "agent_id": "a1"})
tr = [t for t in payload()["tracks"] if t["id"] == "cmd-872"][0]
assert any("intent-reviewer uses Read" in e["text"] and e["node"] == "reviewers" for e in tr["events"]), tr["events"]
hook({"hook_event_name": "SubagentStop", "agent_type": "intent-reviewer", "agent_id": "a1"})
assert payload()["nodes"]["agents"]["live"] == []

# 2. a silent model: "waiting for the model", and the map is not lit
os.remove(os.path.join(cd, "logs", "cod-activity.jsonl"))
os.utime(os.path.join(cd, "relay", "running", "872-t-853-flow.md"), (now - 900, now - 900))
lease()
p = payload()
tr = [t for t in p["tracks"] if t["id"] == "cmd-872"][0]
assert tr["state"] == "waiting" and "waiting for the model (silent 10 min)" in tr["note"], tr
assert "pkg-872 T-853" in tr["note"] and not p["nodes"]["cod"]["active"]

# 3. failures show on the actor with the reason
lease(lease_until=now - 300)
p = payload()
assert "lease ran out 5 min ago" in p["nodes"]["cod"]["alert"] and "872" in p["nodes"]["relay_keeper"]["alert"]
lease()
put("logs/cod-run.log", "--- 2026-01-01 00:00:00 872-t-853-flow start ---\nAPI Error: 529 Every free model was busy\n")
p = payload()
assert "529" in p["nodes"]["cod"]["alert"] and "529" in p["nodes"]["free"]["alert"]
os.remove(os.path.join(cd, "logs", "cod-run.log"))
lease(rows={"T-853": "Blocked - 40% - needs a key"})
assert "needs a key" in payload()["nodes"]["cod"]["alert"]
lease()
put("logs/orchestrator.log", "2026-01-01 00:00:00 roadmap locked (ROADMAP.lock): nothing done\n")
put("logs/pipeline-guardian.json", json.dumps({"ts": now - 3600, "interval_min": 5, "cycle": 3, "status": "idle",
                                               "steps": [{"name": "orchestrate", "result": "failed: exit 1"}]}))
p = payload()
assert "no heartbeat for 60 min" in p["nodes"]["guardian"]["alert"]
assert "orchestrate failed: failed: exit 1" in p["nodes"]["orchestrator"]["alert"] and "roadmap locked" in p["nodes"]["orchestrator"]["alert"]
assert "roadmap locked" in p["nodes"]["plan"]["alert"]

# 4. every actor is on the map and the keeper's lines are events
put("plan/PROBLEMS-FROM-COD.md", time.strftime("%Y-%m-%d %H:%M", time.localtime(now - 60)) + " | relay-keeper | package x was parked | see\n")
p = payload()
ids = {n["id"] for n in p["map"]["nodes"]}
assert {"guardian", "relay_keeper", "model_keeper", "coder", "reviewers", "planner_docs", "console"} <= ids
assert any(e["node"] == "relay_keeper" for t in p["tracks"] for e in t["events"])

# 5. wiring and page
st = json.load(open(os.path.join(ROOT, "project-template", ".claude", "settings.json"), encoding="utf-8"))
assert "cod_activity.py" in st["hooks"]["SubagentStart"][0]["hooks"][0]["command"]
page = open(os.path.join(HOOKS, "agent-console-flow.html"), encoding="utf-8").read()
assert "a-note" in page and "b.now" in page
tmp.cleanup()
print("OK: flow visibility")
