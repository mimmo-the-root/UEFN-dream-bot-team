"""T-857: one plan-or-free decision per mode, from the router's saved state only (fake clock, temp folder)."""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = HOME
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "user-level-hooks")]  # the router and its modules
import budget_read, plan_state

NOW = 1_800_000_000.0
unknown = plan_state.read(now=NOW)
assert unknown["state"] == "unknown" and unknown["utilization"] is None

stopped = {"state": "stopped", "until": NOW + 600, "why": "usage limit reached", "limit_reached": True, "source": "plan answer"}
plan_state.write(stopped, now=NOW)
rec = plan_state.read(now=NOW + 60)
assert (rec["state"], rec["age_s"], rec["source"]) == ("stopped", 60, "plan answer"), rec
view = budget_read.read_budget_and_limit(tempfile.mkdtemp(), now=NOW + 60)
assert view["limit"] == {"state": "hit", "kind": "limit", "resets_at": NOW + 600}, view
assert plan_state.read(now=NOW + 601)["state"] == "unknown", "a stop ends at its reset"

headers = {"anthropic-ratelimit-unified-5h-utilization": "0.97", "anthropic-ratelimit-unified-5h-reset": str(NOW + 3600),
           "anthropic-ratelimit-unified-7d-utilization": "0.4", "anthropic-ratelimit-unified-7d-reset": str(NOW + 7 * 86400)}
plan_state.write({"state": "available", "windows": plan_state.usage_from_headers(headers)}, now=NOW)
high = plan_state.read(now=NOW + 10)
assert high["utilization"] == 97.0, high
assert high["window"] == "5 hours", high
assert plan_state.read(now=NOW + 3601)["window"] == "7 days", "the window that is left is named"
seven = dict(headers, **{"anthropic-ratelimit-unified-7d-utilization": "1.0"})
assert plan_state.full_window(plan_state.usage_from_headers(seven)) == "7 days"
assert plan_state.full_window(plan_state.usage_from_headers(headers)) == "", "nothing full: no window is guessed"
assert plan_state.read(now=NOW + 3601)["utilization"] == 40.0, "a window ends at its own reset"
assert plan_state.read(now=NOW + 25 * 3600)["utilization"] is None, "too old = unknown"
assert plan_state.usage_from_headers({}) == []

cases = {"free": unknown, "plan": unknown}
for plan in (unknown, rec, high):
    assert plan_state.decide("free", plan) == plan_state.decide("free", plan, safety=True) == "free"
    assert plan_state.decide("plan", plan) == plan_state.decide("paid", plan) == "plan"
    assert plan_state.decide("safe", plan) == "free", "safe: never for normal work"
assert plan_state.decide("safe", unknown, safety=True) == "plan"
assert plan_state.decide("safe", rec, safety=True) == "free"
assert plan_state.decide("auto", unknown) == "plan", "unknown follows the mode"
assert plan_state.decide("auto", rec) == "free" and plan_state.decide("auto", high) == "free"
assert plan_state.decide("auto", plan_state.read(now=NOW + 3601)) == "plan"

# the router saves what the plan said and takes it back after a restart
import dream_router as dr

dr._plan_pause(600, "usage limit reached", True)
dr.STATE["plan_until"] = 0
dr.restore_plan_pause()
assert dr.STATE["plan_until"] > time.time() + 500 and not dr.budget_allows_plan("auto")
assert dr.budget_allows_plan("plan") and not dr.budget_allows_plan("free")
dr._plan_answered({})
assert dr.budget_allows_plan("auto") and plan_state.read()["state"] == "available"
print("PASS plan decision: every mode, expiry, restart")
