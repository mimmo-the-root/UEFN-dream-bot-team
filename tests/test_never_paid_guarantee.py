#!/usr/bin/env python3
"""T-238 / pkg-431: owner rule "free mode ALWAYS and ONLY free models, never the paid one".

Property test over the real functions: router route() (user-level-hooks/dream_router.py), budget governor
(tools/budget_governor.py), model keeper (tools/model_keeper.py) and model health (tools/model_health.py).
For every mode (free / hybrid=auto / paid), weekly_used_pct 0..100, provider catalog and health state: when the mode or the
governor says free, the provider the router calls must be free (never a paid provider, never a model the keeper marked
paid), and a paid pin is refused with a logged reason. No network, temp dirs only.
"""
import json
import os
import sys
import tempfile
from urllib.parse import urlparse
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
for p in (os.path.join(ROOT, "user-level-hooks"), os.path.join(ROOT, "tools")):
    sys.path.insert(0, p)
home = tempfile.mkdtemp(prefix="t238-router-")
os.environ["DREAM_ROUTER_HOME"] = home
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(home, "claude-settings.json")
os.environ["DREAM_ROUTER_CALLS"] = os.path.join(home, "router-calls.jsonl")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(home, "no-global-kit-settings.json")
for _k in ("DREAM_ROUTER_LAB", "UEFN_LAB", "CLAUDE_PROJECT_DIR"):
    os.environ.pop(_k, None)

import budget_governor as bg  # noqa: E402
import dream_router as dr  # noqa: E402
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402

dr.DEFAULT_SETTINGS["explore"] = 0
dr.check_all = lambda: []
dr.PORT = 1
dr.HOME = home

PROVS = dr.providers()
PAID = {n for n, p in PROVS.items() if p.get("paid")} | set(mk.PAID_PROVIDERS)
FREE = set(PROVS) - PAID
assert {"deepseek", "zenmux"} <= PAID and "gemini" in FREE, "catalog sanity"
for n, p in PROVS.items():
    os.environ[p["key"]] = "k-" + n  # every provider has a key: the router could pick any of them

HOSTS = {n: p["base"].split("//")[1].split("/")[0] for n, p in PROVS.items() if "{account}" not in p["base"]}
CALLS = []
FAIL = set()  # providers whose chat call fails (forces the router down the chain to the paid ones)


def provider_of(url):
    for n, h in HOSTS.items():
        if "//" + h in url:
            return n
    host = (urlparse(url).hostname or "").lower()
    return "cloudflare" if host == "cloudflare.com" or host.endswith(".cloudflare.com") else None


def fake_http(url, key, payload=None, timeout=180):
    name = provider_of(url)
    if payload is None:  # /models: a mix of free-looking and paid-looking ids
        return {"data": [{"id": i} for i in ("qwen/qwen3-coder:free", "glm-4.7-flash", "deepseek-flash", "big-paid-model-70b", "orcarouter/free")]}
    model = payload.get("model", "")
    CALLS.append((name, model))
    if name in FAIL:
        raise dr.ProviderError("server", 500, "forced failure")
    return {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}


dr._http = fake_http
REQ = {"model": "x", "max_tokens": 5, "messages": [{"role": "user", "content": "hi"}]}


def routing(mode, **extra):
    with open(os.path.join(home, "routing.json"), "w", encoding="utf-8") as f:
        json.dump(dict({"enabled": True, "mode": mode, "pinning": False, "spread": False}, **extra), f)


def budget(pct, limit=None):
    st = {"budget": {"weekly_used_pct": pct}}
    if limit:
        st["limit"] = limit
    rec = {"state": "stopped", "until": limit["resets_at"], "why": "usage limit reached", "limit_reached": True} if limit else {"state": "available"}
    dr.plan_state.write(dict(rec, windows=[{"pct": pct, "resets_at": None}]), home)   # T-857: the router's own record
    return st


def reset_state():
    for k in ("cooldown", "breaker", "lockout", "models", "bad", "pinned"):
        dr.STATE[k].clear()
    dr.STATE.pop("lists", None)
    dr.STATE.pop("last_ok", None)
    dr.STATE.pop("v2skip", None)
    CALLS.clear()


def run(req=None):
    try:
        out, via, errs = dr.route(dict(req or REQ))
        return via, errs
    except dr.ProviderError as e:
        return None, [e.kind + ": " + e.detail]


def check_calls_free(label):
    for name, model in CALLS:
        assert name in FREE, "%s: PAID provider %s/%s was called" % (label, name, model)


# ---- 1. governor property: pct 0..100 -> free/plan is monotonic and consistent ---------------------------------------
now = int(time.time())
prev = None
for pct in range(0, 101):
    d = bg.decision({"budget": {"weekly_used_pct": pct}}, None)
    assert d["mode"] in ("free", "plan"), d
    assert (d["mode"] == "free") == (d["action"] == "block"), (pct, d)   # T-857: throttle is a warning
    if prev == "free":
        assert d["mode"] == "free", "governor went back to plan while pct rose (%s)" % pct
    prev = d["mode"]
assert bg.governor({"limit": {"state": "hit", "resets_at": now + 3600}, "budget": {"weekly_used_pct": 0}}) == "free"

# ---- 2. router, mode free: every pct; free providers failing (must NOT fall to the paid ones) or answering --------------
for pct in range(0, 101):
    for fail in (set(FREE), set()):
        FAIL.clear()
        FAIL.update(fail)
        reset_state()
        routing("free")
        budget(pct)
        via, errs = run()
        check_calls_free("mode=free pct=%s failing=%d" % (pct, len(fail)))
        if via:
            assert via.split("/")[0] in FREE, via
        if fail:
            assert via is None, "all free providers failed: nothing may answer, got %s" % via

# ---- 3. router, hybrid (auto): when the governor says free the router must stay on free models -------------------------
for pct in range(0, 101):
    budget(pct)
    gov_free = dr.plan_state.decide("auto", dr.plan_state.read(home)) == "free"
    assert gov_free == (pct >= dr.plan_state.BLOCK_PCT), pct
    FAIL.clear()
    FAIL.update(FREE)
    reset_state()
    routing("auto")
    via, errs = run()
    if gov_free:
        check_calls_free("mode=auto governor=free pct=%s" % pct)
        assert via is None
FAIL.clear()
FAIL.update(FREE)
reset_state()
routing("auto")
budget(10, {"state": "hit", "resets_at": now + 3600})
via, errs = run()
check_calls_free("mode=auto limit hit")
assert via is None

# ---- 4. a paid pin (dream:<provider>/<model>) is refused in free mode, with a logged reason ---------------------------
for pin in ("dream:deepseek/deepseek-flash", "dream:zenmux/z-ai/glm-4.6", "dream:claude-plan/claude-x", "dream:anthropic/claude-x"):
    FAIL.clear()
    reset_state()
    routing("free")
    via, errs = run(dict(REQ, model=pin))
    assert via is None and not CALLS, "paid pin %s was called in free mode: %s" % (pin, CALLS)
    assert errs and "paid" in " ".join(errs).lower(), "refusal reason not reported: %s" % errs
reset_state()
routing("free")
via, errs = run(dict(REQ, model="dream:gemini/glm-4.7-flash"))
assert "gemini: paid" not in " ".join(errs).lower() and "refused" not in " ".join(errs).lower(), "a free pin was refused as paid: %s" % errs  # (it may be paused by the health bench: not a paid refusal)

# ---- 5. a package pin made earlier on a paid provider must not leak into free mode ------------------------------------
reset_state()
routing("free", pinning=True, spread=True)
dr.STATE["pinned"]["pkg"] = {"provider": "deepseek", "model": "deepseek-flash"}
orig_key = dr._get_package_key
dr._get_package_key = lambda req, headers: "pkg"
try:
    FAIL.clear()
    run()
    check_calls_free("stale package pin")
finally:
    dr._get_package_key = orig_key

# ---- 6. model keeper: paid, unknown and 402-marked models are refused ---------------------------------------------------
cases = [("openrouter", "a/b:free", None, True), ("deepseek", "x:free", None, False), ("anthropic", "claude-x", None, False), ("claude-plan", "claude-x", None, False),
         ("deepseek", "deepseek-flash", None, False), ("zenmux", "glm", {"price": 0.5}, False), ("zenmux", "glm", {"free": False}, False),
         ("someprov", "unknown-model", None, False), ("someprov", "m", {"price": "0"}, True), ("someprov", "m", {"free": True}, True),
         ("pollinations", "openai", None, True)]
for prov, model, entry, want in cases:
    assert mk.is_free(prov, model, entry)[0] is want, (prov, model, entry)
    assert mk.is_free(prov, model, entry, paid_ids={mh.key_of(prov, model)})[0] is False, "402-marked model must be refused"
    assert mk.is_free(prov, model, entry, paid_ids={model})[0] is False

# ---- 7. keeper probe over catalog x health state: the caller is never asked for a paid/unknown model ----------------------
catalog = [{"provider": p, "model": m} for p in ("deepseek", "anthropic", "someprov", "openrouter", "pollinations")
           for m in ("a:free", "paid-x", "free")]
OUTCOME = {"working": True, "failing_429": 429, "failing_402": 402, "failing_5xx": 503}
for health in ("untested", "working", "failing_429", "failing_402", "failing_5xx"):
    store, state, asked = {}, {}, []
    t0 = 1_700_000_000.0
    for r in catalog:
        mh.ensure(store, r["provider"], r["model"])
        if health in OUTCOME:
            mh.record_result(store, r["provider"], r["model"], OUTCOME[health], t0 - 2 * mh.DAY)

    def caller(provider, model, prompt):
        asked.append((provider, model))
        return {"ok": True, "text": "x"}
    for i in range(len(catalog) + 2):
        mk.probe(store, state, catalog, caller, now=t0 + i * 3600, settings={"spacing_min": 0, "daily_quota": 10000, "quota_share": 1.0})
    for provider, model in asked:
        assert mk.is_free(provider, model, None, set(state.get("paid", [])))[0], "keeper probed a non-free model %s/%s (%s)" % (provider, model, health)
    assert not any(p in ("deepseek", "anthropic", "zenmux", "claude-plan") for p, m in asked), (health, asked)
    assert not any(m == "paid-x" and p != "pollinations" for p, m in asked), (health, asked)  # pollinations is keyless-free by design

# ---- 8. model health: a 402 is permanent and never due ---------------------------------------------------------------
store = {}
r = mh.record_result(store, "p", "m", 402, 1000.0)
assert r["permanent"] and r["next_test"] is None and mh.due(store, 10 ** 12) == []

print("never-paid guarantee: all properties hold")
