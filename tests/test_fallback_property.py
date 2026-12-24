"""T-816: property test of the router and keeper fallbacks. Providers answer at random (200, 404, 410, 429, empty, slow) and neither
the router nor the keeper may ever be left without a next candidate. Fake network, fake keys, temp folder; fixed seeds, so a failure
repeats. The router is only read, never changed."""
import io
import json
import os
import random
import socket
import sys
import tempfile
import time
import urllib.error

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "0"
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(home, "claude-settings.json")
os.environ["DREAM_ROUTER_CALLS"] = os.path.join(home, "router-calls.jsonl")
os.environ["DREAM_HEALTH_PATH"] = os.path.join(home, "model-health.json")
for k in ("DREAM_ROUTER_LAB", "UEFN_LAB", "CLAUDE_PROJECT_DIR"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dream_router as dr  # noqa: E402
import model_health as mh  # noqa: E402
import model_keeper as keeper  # noqa: E402

PROVIDERS = ("one", "two", "groq")   # groq: a gateway where a rate limit belongs to one model
MODELS = ("good-a", "good-b")
ANSWERS = ("200", "404", "410", "429", "empty", "slow")
# T-882: a 200 whose body cannot be read as JSON; only the router sees these (the keeper gets its answers from its caller).
UNREADABLE = {"nobody": b"", "html": b"<html>busy</html>"}
ROUTER_ANSWERS = ANSWERS + tuple(UNREADABLE)
SEEDS = range(120)


def put(name, data):
    with open(os.path.join(home, name), "w", encoding="utf-8") as f:
        json.dump(data, f)


dr.DEFAULT_SETTINGS["explore"] = 0
dr.check_all = lambda: []
dr.PORT = 1
put("providers.json", {n: {"base": "http://fake/" + n, "key": n.upper() + "_KEY", "prefer": ["good"], "models": list(MODELS)} for n in PROVIDERS})
put("routing.json", {"chain": list(PROVIDERS), "mode": "free", "explore": 0})
FAKE = {n: p for n, p in dr.providers().items() if n in PROVIDERS}
dr.providers = lambda: FAKE
for n in PROVIDERS:
    dr.save_key(n.upper() + "_KEY", n + "-key-123456")
dr.list_models = lambda prov, key: list(MODELS)

ANSWER = {}      # (provider, model) -> one of ANSWERS; the scenario sets it
CALLS = []


class Body(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_urlopen(request, timeout=None):
    """The network only: the router's own _http reads status codes, bodies and timeouts as it does for real."""
    name = request.full_url.split("/")[3]
    model = json.loads(request.data.decode("utf-8"))["model"]
    CALLS.append((name, model))
    kind = ANSWER[(name, model)]
    if kind == "slow":
        raise socket.timeout("timed out")
    if kind in ("404", "410", "429"):
        text = {"404": "model not found", "410": "gone", "429": "rate limit reached"}[kind]
        raise urllib.error.HTTPError(request.full_url, int(kind), text, {}, io.BytesIO(text.encode()))
    if kind in UNREADABLE:
        return Body(UNREADABLE[kind])
    if kind == "empty":   # 200 with an answer that says nothing
        return Body(b'{"choices": []}')
    return Body(json.dumps({"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}],
                            "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).encode())


dr.urllib.request.urlopen = fake_urlopen


def reset():
    del CALLS[:]
    for k in ("cooldown", "breaker", "lockout", "bad", "pinned", "perf", "mcool", "models", "timeouts", "v2skip", "mturn"):
        dr.STATE[k] = {}
    dr.STATE["last_ok"] = None
    dr.STATE["turn"] = -1
    for name in ("lockout.json", "pauses.json", "usage.json"):
        if os.path.isfile(os.path.join(home, name)):
            os.remove(os.path.join(home, name))


def req():
    return {"model": "x", "max_tokens": 100, "messages": [{"role": "user", "content": "hi"}]}


def pairs():
    return [(p, m) for p in PROVIDERS for m in MODELS]


def test_a_healthy_provider_is_reached_whatever_the_others_answer():
    for seed in SEEDS:
        rnd = random.Random(seed)
        reset()
        random.seed(seed)
        healthy = rnd.choice(PROVIDERS)
        for p, m in pairs():
            ANSWER[(p, m)] = "200" if p == healthy else rnd.choice(ROUTER_ANSWERS[1:])
        ANSWER_SEEN = dict(ANSWER)
        out = dr.route(req())   # one request: every failure in it must leave a next candidate
        assert out[1].split("/")[0] == healthy or ANSWER[tuple(out[1].split("/"))] == "empty", (seed, ANSWER_SEEN, out[1])


def test_after_everything_fails_the_router_asks_again_and_recovers():
    exhausted = 0
    for seed in SEEDS:
        rnd = random.Random(seed)
        reset()
        random.seed(seed)
        for _ in range(rnd.randint(1, 6)):   # several requests while providers answer badly, changing each time
            for pair in pairs():
                ANSWER[pair] = rnd.choice(ROUTER_ANSWERS[1:])
            try:
                dr.route(req())
            except dr.ProviderError as e:
                assert e.kind == "all_failed", (seed, e.kind, e.detail)
        for pair in pairs():
            ANSWER[pair] = "200"
        aside = {k for k, until in dr.STATE["lockout"].items() if until > time.time()}
        try:
            out = patiently()
        except dr.ProviderError as e:
            # The only way to have no candidate now: every model was set aside (404/410, or two timeouts in a row).
            assert e.kind == "all_failed", (seed, e.kind)
            assert aside == {"%s/%s" % pair for pair in pairs()}, (seed, "a model was free to try and was not", sorted(aside))
            assert max(dr.STATE["lockout"].values()) - time.time() <= 6 * 3600, seed
            for key in dr.STATE["lockout"]:   # the set-aside time passes
                dr.STATE["lockout"][key] = 0
            out = patiently()
            exhausted += 1
        assert tuple(out[1].split("/", 1)) in ANSWER, (seed, out[1])
    print("  note: in %d of %d scenarios every model was set aside, and the router came back when the time passed" % (exhausted, len(SEEDS)))


def patiently():
    clock = [0.0]

    def sleep(seconds):
        clock[0] += seconds

    return dr.route_patiently(req(), sleep=sleep, clock=lambda: clock[0], hold=30)


def test_an_unreadable_200_body_goes_to_the_next_model():
    """B-019 / T-882: HTTP 200 with an empty or non-JSON body is a provider failure like the others, never a ValueError."""
    for kind in UNREADABLE:
        for healthy in PROVIDERS:
            reset()
            for p, m in pairs():
                ANSWER[(p, m)] = "200" if p == healthy else kind
            assert dr.route(req())[1].split("/")[0] == healthy, (kind, healthy, CALLS)
        reset()
        for pair in pairs():
            ANSWER[pair] = kind
        try:
            dr.route(req())
        except dr.ProviderError as e:
            assert e.kind == "all_failed", (kind, e.kind, e.detail)
        else:
            raise AssertionError("no error when every body is unreadable: " + kind)
        assert len({name for name, _ in CALLS}) == len(PROVIDERS), (kind, "not every provider was tried", CALLS)


def keeper_answer(kind):
    if kind == "slow":
        raise TimeoutError("timed out")
    if kind in ("404", "410", "429"):
        return {"ok": False, "status": int(kind)}
    return {"ok": True, "status": 200, "text": "OK" if kind == "200" else ""}


def test_keeper_always_has_a_next_model_to_try():
    catalog = [{"provider": p, "model": "%s-%s" % (p, m), "free": True} for p in PROVIDERS for m in MODELS]
    good = ("one", "one-good-a")
    for seed in range(40):
        rnd = random.Random(seed)
        store, state, seen, now = {}, {}, [], 1_800_000_000.0

        def caller(provider, model, prompt):
            return keeper_answer("200" if (provider, model) == good else rnd.choice(ANSWERS))

        for step in range(8 * 24 * 2):   # 8 days, one run every 30 minutes
            result = keeper.probe(store, state, catalog, caller, now=now, providers={}, keys={})
            if result["probe"] and (result["probe"]["provider"], result["probe"]["model"]) == good:
                seen.append(now)
            for record in store.values():   # a model is dropped only for good reason: gone (404/410) three times, or paid
                assert record["permanent"] or record["next_test"] is not None, (seed, record)
                assert not record["permanent"] or record["error_class"] in ("gone_404", "paid_402"), (seed, record)
            now += 1800
        gaps = [b - a for a, b in zip(seen, seen[1:])]
        assert seen and max(gaps) <= 2 * mh.DAY and now - seen[-1] <= 2 * mh.DAY, (seed, len(seen), max(gaps or [0]))


if __name__ == "__main__":
    bad = 0
    for name, test in list(globals().items()):
        if name.startswith("test_") and callable(test):
            try:
                test()
                print("  PASS %s" % name)
            except Exception as e:
                bad += 1
                print("  FAIL %s: %s %s" % (name, type(e).__name__, str(e)[:400]))
    sys.exit(1 if bad else 0)
