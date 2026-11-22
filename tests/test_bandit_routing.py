"""Bandit routing (T-036): Thompson sampling converges to the better model; stats persist; deterministic. Temp dirs only."""
import os, random, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()
import bandit_routing as b

fails = []
def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

def simulate(seed, rounds=400):
    rng, env, stats = random.Random(seed), random.Random(seed + 1), {}
    truth = {"good": (0.8, 1.0), "bad": (0.3, 1.0), "cheap": (0.8, 4.0)}  # (accept prob, cost)
    picks = {m: 0 for m in truth}
    for _ in range(rounds):
        m = b.pick(stats, "build", list(truth), rng)
        picks[m] += 1
        b.record(stats, "build", m, env.random() < truth[m][0], truth[m][1])
    return picks, stats

picks, stats = simulate(7)
check("converges to the better model (accepted per cost)", picks["good"] > 0.6 * 400 and picks["good"] > picks["bad"] and picks["good"] > picks["cheap"])
check("deterministic with the same seed", simulate(7)[0] == picks)
check("types are separate", b.arm(stats, "other", "good")["n"] == 0)

# a type where the other model is better learns the opposite
rng, env, st = random.Random(3), random.Random(4), {}
for _ in range(300):
    m = b.pick(st, "fix", ["a", "b"], rng)
    b.record(st, "fix", m, env.random() < (0.2 if m == "a" else 0.9), 1.0)
check("per package type: picks b for fix", b.arm(st, "fix", "b")["n"] > b.arm(st, "fix", "a")["n"])

p = os.path.join(tempfile.mkdtemp(), "sub", "bandit.json")
b.save(stats, p)
check("persisted stats round-trip", b.load(p) == stats)
check("missing/corrupt file gives empty", b.load(p + ".none") == {})
open(p, "w").write("{bad")
check("corrupt file gives empty", b.load(p) == {})
check("rank keeps all models", sorted(b.rank({}, "x", ["m1", "m2", "m3"], random.Random(1))) == ["m1", "m2", "m3"])
check("pick of nothing is None", b.pick({}, "x", []) is None)

# --- router wiring: a fake provider with two models, seeded bandit.json, no network
import dream_router as dr
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(os.environ["DREAM_ROUTER_HOME"], "claude-settings.json")
dr.DEFAULT_SETTINGS["explore"] = 0
dr.check_all = lambda: []
dr.providers = lambda: {"fake": {"base": "http://fake.invalid/v1", "key": "FAKE_KEY", "models": ["slow", "fast"], "prefer": []}}
dr.keys = lambda: {"FAKE_KEY": "k" * 12}
dr.endpoint = lambda p, k: ("http://fake.invalid/v1", k)
dr.provider_models = lambda name, p, key, limit=20, explore=False: [] if explore else ["slow", "fast"][:limit]
OK = {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 3, "completion_tokens": 2}}
used = []
def fake_http(url, key, payload=None, timeout=180):
    used.append((payload or {}).get("model"))
    return OK
dr._http = fake_http
REQ = {"model": "x", "max_tokens": 5, "metadata": {"package_type": "build"}, "messages": [{"role": "user", "content": "hi"}]}


def go(bandit, stats, req=None):
    dr._write_json("routing.json", {"enabled": True, "chain": ["fake"], "spread": False, "pinning": False,
                                    "bandit": bandit, "explore": 0})
    for k in ("cooldown", "breaker", "bad", "mcool", "lockout", "pinned", "models", "lists", "mturn"):
        dr.STATE[k] = {}
    dr.STATE["last_ok"] = None
    dr.STATE["checked"] = {"fake": 1e18}
    del used[:]
    b.save(stats)
    _, via, _ = dr.route(dict(req or REQ))
    return via, list(used)


check("router bandit setting defaults OFF", dr.DEFAULT_SETTINGS["bandit"] is False and dr.bandit_routing is not None)
MEASURED = {"build|slow": {"acc": 100, "rej": 0, "cost": 8.0, "n": 100},
            "build|fast": {"acc": 60, "rej": 10, "cost": 0.5, "n": 70}}
via, calls = go(False, MEASURED)
check("OFF: provider order wins (slow)", via == "fake/slow" and calls == ["slow"])
via, calls = go(True, MEASURED)
check("ON: measured acceptance/cost ranks fast first", via == "fake/fast" and calls == ["fast"])
COST_ONLY = {"build|slow": {"acc": 50, "rej": 50, "cost": 10.0, "n": 100},
             "build|fast": {"acc": 50, "rej": 50, "cost": 0.5, "n": 100}}
via, calls = go(True, COST_ONLY)
check("ON: equal acceptance picks the cheaper model", via == "fake/fast" and calls == ["fast"])
via, calls = go(True, MEASURED, dict(REQ, model="dream:fake/slow"))
check("ON: a pinned model still wins", via == "fake/slow" and calls == ["slow"])
sys.exit(1 if fails else 0)
