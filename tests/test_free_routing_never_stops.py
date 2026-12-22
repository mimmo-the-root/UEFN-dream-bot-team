"""T-856: a pin is a preference, a refused output size is clamped and remembered, ranking follows recent results. Fake providers only."""
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "user-level-hooks"))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "0"
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(home, "claude-settings.json")
os.environ["DREAM_ROUTER_CALLS"] = os.path.join(home, "router-calls.jsonl")
for k in ("DREAM_ROUTER_LAB", "UEFN_LAB", "CLAUDE_PROJECT_DIR"):
    os.environ.pop(k, None)
import dream_router as dr  # noqa: E402

dr.DEFAULT_SETTINGS["explore"] = 0
dr.check_all = lambda: []
dr.PORT = 1


def put(name, data):
    with open(os.path.join(home, name), "w", encoding="utf-8") as f:
        json.dump(data, f)


put("providers.json", {n: {"base": "http://fake/" + n, "key": n.upper() + "_KEY", "prefer": ["good"]} for n in ("one", "two", "pay")})
ROUTING = {"chain": ["one", "two", "pay"], "mode": "free", "explore": 0}
put("routing.json", ROUTING)
providers = dr.providers()
providers_pay = dict(providers["pay"], paid=True)
dr.providers = lambda: dict(providers, pay=providers_pay)
for n in ("one", "two", "pay"):
    dr.save_key(n.upper() + "_KEY", n + "-key-123456")
dr.list_models = lambda prov, key: ["good-model", "good-other"]

CALLS = []
DOWN = set()
CAP = {}


def fake_http(url, key, payload=None, timeout=180):
    name = url.split("/")[3]
    CALLS.append((name, payload["model"], payload["max_tokens"]))
    if name in DOWN:
        raise dr.ProviderError("server", 500, "boom")
    cap = CAP.get(name)
    if cap and payload["max_tokens"] > cap:
        raise dr.ProviderError("too_big", 400, '{"error":{"message":"too many tokens: max tokens must be less than or equal to %d, the maximum output length"}}' % cap)
    return {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}


dr._http = fake_http


def reset():
    del CALLS[:]
    DOWN.clear()
    CAP.clear()
    for k in ("cooldown", "breaker", "lockout", "bad", "pinned", "perf", "mcool"):
        dr.STATE[k] = {}
    dr.STATE["last_ok"] = None


def req(model="x", max_tokens=32000, **extra):
    return dict({"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": "hi"}]}, **extra)


# 1. a pinned provider goes first
reset()
assert dr.route(req("dream:two/good-model"))[1] == "two/good-model"

# 2. the pinned provider is paused: another free one answers, never the paid one
reset()
dr.STATE["breaker"]["two"] = {"open_until": time.time() + 600}
out, via, errors = dr.route(req("dream:two/good-model"))
assert via.startswith("one/") and "two: paused" in errors and all(c[0] != "pay" for c in CALLS), (via, errors)

# 3. the same in auto mode: the fallbacks of a pin stay free
reset()
put("routing.json", dict(ROUTING, mode="auto"))
DOWN.update(("one", "two"))
try:
    dr.route(req("dream:two/good-model"))
    raise AssertionError("expected all_failed")
except dr.ProviderError as e:
    assert e.kind == "all_failed" and all(c[0] != "pay" for c in CALLS), CALLS

# 4. the owner pinned on purpose (pin_strict): no fallback
reset()
put("routing.json", dict(ROUTING, pin_strict=True))
DOWN.add("two")
try:
    dr.route(req("dream:two/good-model"))
    raise AssertionError("a strict pin must not fall back")
except dr.ProviderError as e:
    assert e.kind == "all_failed" and {c[0] for c in CALLS} == {"two"}, CALLS
put("routing.json", ROUTING)

# 5. a package pin is a preference too
reset()
dr.STATE["pinned"] = {"pkg": {"provider": "two", "model": "good-model"}}
DOWN.add("two")
out, via, errors = dr.route(req(metadata={"package_id": "pkg"}))
assert via.startswith("one/") and dr.STATE["pinned"]["pkg"]["provider"] == "one", (via, errors)

# 6. a model that refuses the output size: sent again clamped, and remembered
reset()
CAP["one"] = 4096
assert dr.route(req("dream:one/good-model"))[1] == "one/good-model"
assert [c[2] for c in CALLS] == [8192, 4096], CALLS
del CALLS[:]
dr.STATE.pop("max_out")   # as after a restart: read back from max-out.json
assert dr.route(req("dream:one/good-model"))[1] == "one/good-model" and [c[2] for c in CALLS] == [4096], CALLS

# 7. every provider resting: route_patiently waits and then answers instead of failing
reset()
for n in ("one", "two"):
    dr.STATE["cooldown"][n] = time.time() + 600
clock = [0.0]


def sleep(seconds):
    clock[0] += seconds
    if clock[0] >= 30:
        dr.STATE["cooldown"].clear()


assert dr.route_patiently(req("dream:two/good-model"), sleep=sleep, clock=lambda: clock[0])[1] == "two/good-model" and clock[0] >= 30

# 8. ranking: recent results count more than old ones; a model seen calling tools goes before a faster one that was not
now = time.time()
dr.STATE["perf"] = {"p/was-good": {"ok": 90, "fail": 0, "ms": 100, "at": now, "recent": [0, 0, 0, 1]},
                    "p/tools": {"ok": 2, "fail": 0, "ms": 5000, "at": now, "recent": [1, 1], "tools": True},
                    "p/fast": {"ok": 2, "fail": 0, "ms": 200, "at": now, "recent": [1, 1]}}
assert dr.by_speed("p", ["was-good", "fast", "tools"]) == ["tools", "fast", "was-good"]

print("test_free_routing_never_stops: ok")
