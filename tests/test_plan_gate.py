"""T-857 gate: router and pipeline use one threshold, Plan only waits instead of going free, other calls obey auto."""
import json, os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = HOME
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(HOME, "kit-global.json")
project = tempfile.mkdtemp()
os.environ["CLAUDE_PROJECT_DIR"] = project
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "user-level-hooks")]
import model_route, plan_state
import dream_router as dr

lab = os.path.join(project, "Claude")
for d in ("relay/outbox", "relay/inbox", "relay/running", "logs", "config"):
    os.makedirs(os.path.join(lab, d))


def put(rel, data):
    with open(os.path.join(lab, rel), "w", encoding="utf-8") as f:
        json.dump(data, f)


def usage(pct):
    plan_state.write({"state": "available", "windows": [{"pct": pct, "resets_at": None}], "source": "plan answer"})


def route(mode):
    put("logs/routing.json", {"mode": mode})
    return model_route.current_route(lab, "cod", health_path=os.path.join(lab, "logs", "none.json"),
                                     run_cmd="paid {model}", free_cmd="free {model}", require_cli=False)


# one threshold: 90% is under block 95 for both, and the setting moves both
usage(90)
assert dr.budget_allows_plan("auto") and route("auto")["route_tier"] == "paid", route("auto")
put("config/kit-settings.json", {"budget": {"warn_pct": 50, "throttle_pct": 60, "block_pct": 80}})
assert not dr.budget_allows_plan("auto") and route("auto")["route_tier"] == "free", route("auto")
assert route("plan")["route_tier"] == "paid", "Plan only ignores a usage percentage"

# Plan only with the limit hit: parked, never a free run; auto goes free
plan_state.write({"state": "stopped", "until": time.time() + 600, "why": "usage limit reached", "limit_reached": True})
for mode in ("plan", "paid"):
    r = route(mode)
    assert (r["status"], r["cli"], r["cli_model"]) == ("parked", "", ""), r
assert route("auto")["route_tier"] == "free" and route("auto")["cli"]

# any other Claude Code call: auto over the threshold is not forwarded, Plan only still is
sent = []
dr.plan_credentials = lambda headers: True
dr.forward_plan = lambda handler, raw, model: sent.append(1) or "done"
dr.log_error = lambda *a, **k: None


class Fake:
    headers, path, command = {}, "/v1/other", "POST"

    def _json(self, code, body):
        self.code = code


handler = next(c for c in vars(dr).values() if isinstance(c, type) and "_other" in vars(c))
for mode, expected in (("auto", 0), ("plan", 1)):
    del sent[:]
    dr.settings = lambda mode=mode: {"mode": mode}
    handler._other(Fake(), None)
    assert len(sent) == expected, (mode, sent)
print("PASS plan gate: one threshold, Plan only parks, other calls obey auto")
