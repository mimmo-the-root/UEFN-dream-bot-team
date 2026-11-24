"""Architecture: the Free providers box and the OpenCode node show the provider and model really in use (heartbeats of the last 5 minutes)."""
import os, sys, json, time, tempfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import architecture_data as a
bad = []
d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "plan", "telemetry"))
now = int(time.time()); iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
def put(rows):
    open(os.path.join(d, "plan", "telemetry", "events.jsonl"), "w").write("\n".join(json.dumps(r) for r in rows))
put([])
if a.live_models(d, now): bad.append("no heartbeat must mean no live model")
put([{"event": "worker_heartbeat", "ts": iso(now - 20), "worker": "opencode", "cmd": "330", "provider": "nvidia", "model": "minimax-m3.1", "free": True},
     {"event": "worker_heartbeat", "ts": iso(now - 40), "worker": "opencode", "cmd": "331", "provider": "kilo", "model": "glm-5", "free": True},
     {"event": "worker_heartbeat", "ts": iso(now - 900), "worker": "opencode", "cmd": "329", "provider": "gemini", "model": "flash", "free": True}])
lm = a.live_models(d, now)
if sorted(v["provider"] for v in lm) != ["kilo", "nvidia"]: bad.append("two live models expected, old heartbeat excluded: %r" % [v["provider"] for v in lm])
nb = a.payload(d)["nodes"]
if "2 in use now" not in nb["free"]["badge"] or len(nb["free"]["live"]) != 2: bad.append("free box badge/live: %r" % nb["free"]["badge"])
if not nb["opencode"]["badge"].startswith("working 330"): bad.append("opencode badge: %r" % nb["opencode"]["badge"])
put([{"event": "worker_heartbeat", "ts": iso(now - 20), "worker": "opencode", "cmd": "330", "provider": "nvidia", "model": "m", "free": True},
     {"event": "worker_end", "ts": iso(now - 5), "worker": "opencode", "cmd": "330"}])
if a.live_models(d, now): bad.append("worker_end must close the command")
print(("PASS " if not bad else "FAIL ") + "Architecture shows live provider and model" + ("" if not bad else ": " + "; ".join(bad)))
