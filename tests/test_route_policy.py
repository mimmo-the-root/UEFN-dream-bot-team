"""T-857: hand-typed usage is ignored; with the Lab policy only "route: free" packages use free models."""
import json, os, sys, tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import budget_read, model_route

now = datetime.now(timezone.utc)
lab = os.path.join(tempfile.mkdtemp(), "Claude")
for d in ("relay/outbox", "relay/inbox", "relay/running", "logs", "config"):
    os.makedirs(os.path.join(lab, d))

def put(rel, text):
    with open(os.path.join(lab, rel), "w", encoding="utf-8") as f:
        f.write(text)
    return os.path.join(lab, rel)

os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()
put("relay/outbox/budget.json", json.dumps({"weekly_used_pct": 60, "updated_at": now.isoformat()}))
assert budget_read.read_budget(os.path.dirname(lab)) == {}, "a number outside the router's state is never read"

health = put("logs/health.json", json.dumps({"kilo/x:free": {"state": "working", "next_test": (now + timedelta(days=1)).isoformat()}}))
plain = put("relay/inbox/001-a.md", "id: pkg-001\nagent: coder\nworker: cod\n")
tagged = put("relay/inbox/002-b.md", "id: pkg-002\nagent: coder\nworker: cod\nroute: free\n")
put("logs/routing.json", json.dumps({"mode": "auto"}))

def route(pkg):
    return model_route.current_route(lab, "cod", pkg, health_path=health, run_cmd="paid {model}", free_cmd="free {model}", require_cli=False)

assert route(plain)["route_tier"] == "free", "without the policy nothing changes"
put("config/route-policy.json", json.dumps({"free_only_for_tagged": True}))
r = route(plain)
assert (r["route_tier"], r["cli"], r["cli_model"]) == ("paid", "paid {model}", ""), r
assert route(tagged)["route_tier"] == "free"
put("logs/routing.json", json.dumps({"mode": "free"}))
for name in model_route.MODE_FILES:
    put("logs/" + name, json.dumps({"mode": "free"}))
assert route(plain)["route_tier"] == "free", "mode free never uses the plan"
for name in model_route.MODE_FILES:
    put("logs/" + name, json.dumps({"mode": "safe"}))
assert route(plain)["route_tier"] == "free", "safe: the plan is for the safety check, never a run"
print("5/5 route policy checks passed")
