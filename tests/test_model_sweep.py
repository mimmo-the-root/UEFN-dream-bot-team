#!/usr/bin/env python3
"""T-620: the sweep tests only FREE models, untested first, bounded, and stops on 429."""
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import model_sweep as ms  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


ENTRY = {"base_url": "https://example.invalid/v1", "auth": {"type": "keyless", "key_env": "NOPE_API_KEY"},
         "free_patterns": [":free$"]}
LISTING = [{"id": "a/one:free", "price": None}, {"id": "b/two:free", "price": None}, {"id": "c/three:free", "price": None},
           {"id": "d/paid", "price": None, "paid": True}, {"id": "e/zero-priced", "price": "free"}, {"id": "a/one:free", "price": None}]
GOOD = {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 7}


def lab_dir():
    tmp = tempfile.mkdtemp()
    lab = os.path.join(tmp, "Claude")
    os.makedirs(os.path.join(lab, "logs"))
    return lab


def run(caller, limit=40, workers=4, store_seed=None, dry=False, tool_ok=True):
    lab = lab_dir()
    data = os.path.join(os.path.dirname(lab), "data")
    paths = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
    if store_seed:
        os.makedirs(data)
        mh.save(paths["health"], store_seed)
    called = []

    def wrapped(provider, model, prompt):
        called.append(model)
        return caller(model)

    result = ms.run_sweep(lab, provider="kilo", workers=workers, limit=limit, now=1000.0, list_fn=lambda e: LISTING,
                          caller=wrapped, tool_caller=lambda p, m: tool_ok, paths=paths, entry=ENTRY, dry_run=dry)
    return result, called, mh.load(paths["health"]), lab


result, called, store, lab = run(lambda m: GOOD)
check("only free ids are called (paid never)", sorted(called) == ["a/one:free", "b/two:free", "c/three:free", "e/zero-priced"], str(called))
check("summary counts listed/free/working", (result["listed"], result["free"], result["working"], result["failing"]) == (6, 4, 4, 0), str(result))
rec = store.get(mh.key_of("kilo", "a/one:free")) or {}
check("passing model is working with tool_call_ok", rec.get("state") == "working" and rec.get("tool_call_ok") is True, str(rec))
check("run is logged", os.path.isfile(os.path.join(lab, "logs", "model-sweep.jsonl")))


def mixed(m):
    if m == "a/one:free":
        return {"status": 404}
    if m == "b/two:free":
        return {"ok": True, "text": "banana"}
    return GOOD


result, called, store, _ = run(mixed, tool_ok=False)
check("404 -> failing gone_404", store[mh.key_of("kilo", "a/one:free")]["error_class"] == "gone_404")
check("wrong answer -> failing", store[mh.key_of("kilo", "b/two:free")]["state"] == "failing")
c3 = store[mh.key_of("kilo", "c/three:free")]
check("tool_call false is recorded on a working model", c3["state"] == "working" and c3["tool_call_ok"] is False, str(c3))

result, called, store, _ = run(lambda m: GOOD, limit=2)
check("max bounds the number of probes", len(called) == 2 and result["probed"] == 2, str(called))

seed = {}
mh.ensure(seed, "kilo", "a/one:free")
mh.record_result(seed, "kilo", "a/one:free", {"ok": True}, 900.0)
result, called, store, _ = run(lambda m: GOOD, store_seed=seed)
check("fresh working model is not re-probed", "a/one:free" not in called, str(called))

result, called, store, _ = run(lambda m: {"status": 429}, workers=1)
check("429 stops the sweep", result["stopped"] == "quota_429" and len(called) == 1, str(result) + str(called))

result, called, store, _ = run(lambda m: GOOD, dry=True)
check("dry run calls nothing", called == [] and result["picked"] == 4 and result["probed"] == 0, str(result))

lab = lab_dir()


def boom(entry):
    raise OSError("boom")


res = ms.run_sweep(lab, provider="kilo", list_fn=boom, entry=ENTRY,
                   paths={"health": os.path.join(lab, "h.json"), "state": os.path.join(lab, "s.json"), "catalog": ""})
check("list failure is reported", res["stopped"].startswith("list_failed"), str(res))

ids, skipped = ms.free_models("kilo", [{"id": "x/y", "price": "free"}, {"id": "x/z", "price": None}], ENTRY)
check("zero price is free, unknown is not", ids == ["x/y"] and skipped == 1, str((ids, skipped)))

# 9. keys come from env OR the router keys.env (mh.read_key); the value never leaves the header
orig = mh.read_key
mh.read_key = lambda name, key_reader=None: "SECRET" if name == "OPENROUTER_API_KEY" else ""
try:
    hdr = ms._headers({"auth": {"key_env": "OPENROUTER_API_KEY"}})
    none = ms._headers({"auth": {"key_env": "OTHER"}})
finally:
    mh.read_key = orig
check("key read through read_key into the header", hdr.get("Authorization") == "Bearer SECRET" and "Authorization" not in none)

# 10. --all: paid ids are tested too (binary rule)
lab = lab_dir()
data = os.path.join(os.path.dirname(lab), "data")
pa = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
seen = []
r = ms.run_sweep(lab, provider="kilo", workers=2, limit=40, now=1000.0, list_fn=lambda e: LISTING,
                 caller=lambda p, m, pr: (seen.append(m) or GOOD), tool_caller=lambda p, m: True, paths=pa, entry=ENTRY,
                 all_models=True)
check("--all probes everything except explicitly paid ids", "d/paid" not in seen and r["probed"] == 4, str((seen, r)))

# 11. a provider that needs a key and has none is skipped, not hammered with 401s
orig = mh.read_key
mh.read_key = lambda name, key_reader=None: ""
try:
    lab = lab_dir()
    r = ms.run_sweep(lab, provider="x", list_fn=lambda e: LISTING, entry={"base_url": "https://x.invalid/v1",
                     "auth": {"type": "bearer_env", "key_env": "X_KEY"}}, paths={"health": os.path.join(lab, "h.json"),
                     "state": os.path.join(lab, "s.json"), "catalog": ""}, caller=lambda *a: GOOD, all_models=True)
finally:
    mh.read_key = orig
check("no key -> skipped (no_key)", r["stopped"] == "no_key" and r["probed"] == 0, str(r))

# 12. an expired deadline probes nothing and the run still ends cleanly
lab = lab_dir()
data = os.path.join(os.path.dirname(lab), "data")
pa = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
r = ms.run_sweep(lab, provider="kilo", list_fn=lambda e: LISTING, entry=ENTRY, paths=pa, caller=lambda *a: GOOD,
                 tool_caller=lambda p, m: True, all_models=True, deadline=0.0)
check("expired deadline probes nothing", r["probed"] == 0 and r["picked"] == 4, str(r))

# 13. no model listing -> fall back to the catalog models of that provider (still binary tested)
def nolist(entry):
    raise OSError("no /models")
lab = lab_dir()
data = os.path.join(os.path.dirname(lab), "data")
pa = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
seen = []
r = ms.run_sweep(lab, provider="groq", list_fn=nolist, entry=dict(ENTRY, models=["m/one", "m/two"]), paths=pa,
                 caller=lambda p, m, pr: (seen.append(m) or GOOD), tool_caller=lambda p, m: True, all_models=True)
check("list failure falls back to catalog models", sorted(seen) == ["m/one", "m/two"] and r["probed"] == 2, str((seen, r)))

# 14. explicitly paid models that work are flagged paid (router keeps them out of free routing); free ones are not
result, called, store, _ = run(lambda m: GOOD)
check("a sweep stores no paid flag any more (KEEPER-4)", not any(r.get("paid") for r in store.values()))
lab = lab_dir()
data = os.path.join(os.path.dirname(lab), "data")
pa = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
ms.run_sweep(lab, provider="kilo", list_fn=lambda e: LISTING, entry=ENTRY, paths=pa, caller=lambda p, m, pr: GOOD,
             tool_caller=lambda p, m: True, all_models=True)
st = mh.load(pa["health"])
check("--all registers the explicitly paid model as paid=True and probes the rest", [k for k, r in st.items() if r.get("paid")] == ["kilo/d/paid"] and st["kilo/d/paid"]["tests_count"] == 0
      and ms.explicit_paid(LISTING, ENTRY) == {"d/paid"}, str(ms.explicit_paid(LISTING, ENTRY)))

# 15. unknown price is not flagged (free-tier keys list no price); a catalog paid pattern is
rows15 = [{"id": "g/free-tier", "price": None}, {"id": "g/costs", "price": None}]
check("unknown price is not paid", ms.explicit_paid(rows15, {}) == set())
check("catalog paid pattern flags", ms.explicit_paid(rows15, {"paid_patterns": ["costs$"]}) == {"g/costs"})

print("ALL OK" if not fails else "FAILED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
