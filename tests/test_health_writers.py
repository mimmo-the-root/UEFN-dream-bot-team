#!/usr/bin/env python3
"""Health store: atomic locked writes from every writer, paid models never untested and never probed (area: model_health, model_sweep, keeper)."""
import os
import sys
import tempfile
import threading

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


def rec(provider, model, **kw):
    r = mh._new(provider, model)
    r.update(kw)
    return r


# 1. listed_counts: free-tested + paid-marked only -> untested 0, paid has its own counter
store = {}
store["p/a"] = rec("p", "a", state="working")
store["p/b"] = rec("p", "b", state="failing")
store["p/c"] = rec("p", "c", paid=True)
store["p/d"] = rec("p", "d", state="failing", error_class="paid_402")
c = mh.listed_counts(store, "p", {"a", "b", "c", "d"})
check("paid models are not untested", c["untested"] == 0 and c["paid"] == 2 and c["working"] == 1 and c["failing"] == 1, str(c))
c2 = mh.listed_counts(store, "p", {"a", "b", "c", "d", "e"})
check("a listed model with no record is untested, the sum is the list size", c2["untested"] == 1 and sum(c2[k] for k in ("working", "failing", "paid", "untested")) == 5, str(c2))

# 2. two writers: both changes survive (no lost update), the file is never half written
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, "data", "model-health.json")
mh.save(path, {"p/seed": rec("p", "seed")})
s1, b1 = mh.load_tracked(path)
s2, b2 = mh.load_tracked(path)
s1["p/one"] = rec("p", "one", state="working")
s2["p/two"] = rec("p", "two", state="failing")
mh.save_merge(path, s1, b1)
mh.save_merge(path, s2, b2)
final = mh.load(path)
check("two writers keep both records", {"p/seed", "p/one", "p/two"} <= set(final), str(sorted(final)))
check("no temp or lock file is left behind", not [n for n in os.listdir(os.path.dirname(path)) if n.endswith((".tmp", ".lock"))], str(os.listdir(os.path.dirname(path))))

# 3. many threads writing: every record arrives
path2 = os.path.join(tempfile.mkdtemp(), "h.json")
mh.save(path2, {})


def writer(i):
    s, b = mh.load_tracked(path2)
    s["p/m%d" % i] = rec("p", "m%d" % i)
    mh.save_merge(path2, s, b)


ts = [threading.Thread(target=writer, args=(i,)) for i in range(12)]
[t.start() for t in ts]
[t.join() for t in ts]
check("12 concurrent writers lose nothing", len(mh.load(path2)) == 12, str(len(mh.load(path2))))

# 4. migrate-style merge keeps a record tested more recently on disk
path3 = os.path.join(tempfile.mkdtemp(), "h.json")
mh.save(path3, {"p/x": rec("p", "x", last_test=200.0, state="working")})
mh.merge_newer(path3, {"p/x": rec("p", "x", last_test=100.0, state="failing"), "p/y": rec("p", "y", last_test=50.0)})
m = mh.load(path3)
check("merge keeps the newer record and adds the missing one", m["p/x"]["state"] == "working" and "p/y" in m, str(m))

# 5. sweep --all: explicit paid models are registered paid=True and never probed; the others are probed; counts show untested 0
ENTRY = {"base_url": "https://example.invalid/v1", "auth": {"type": "keyless", "key_env": "NOPE_API_KEY"}, "free_patterns": [":free$"]}
LISTING = [{"id": "f/one:free", "price": "free"}, {"id": "g/unknown", "price": None}, {"id": "h/paid", "price": None, "paid": True}]
lab = os.path.join(tempfile.mkdtemp(), "Claude")
os.makedirs(os.path.join(lab, "logs"))
data = os.path.join(os.path.dirname(lab), "data")
paths = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
called = []


def caller(provider, model, prompt):
    called.append(model)
    return {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 5}


res = ms.run_sweep(lab, provider="kilo", workers=1, limit=40, now=1000.0, list_fn=lambda e: LISTING, caller=caller,
                   tool_caller=lambda p, m: True, paths=paths, entry=ENTRY, all_models=True)
st = mh.load(paths["health"])
check("the paid model is never probed", "h/paid" not in called and sorted(called) == ["f/one:free", "g/unknown"], str(called))
check("the paid model has a record with paid=True", st.get("kilo/h/paid", {}).get("paid") is True, str(st.get("kilo/h/paid")))
cnt = mh.listed_counts(st, "kilo", {"f/one:free", "g/unknown", "h/paid"})
check("provider fully tested or paid: untested 0", cnt["untested"] == 0 and cnt["paid"] == 1 and cnt["working"] == 2, str(cnt))

# 6. without --all the models outside the free selection still get a record
lab = os.path.join(tempfile.mkdtemp(), "Claude")
os.makedirs(os.path.join(lab, "logs"))
data = os.path.join(os.path.dirname(lab), "data")
paths = {"health": os.path.join(data, "model-health.json"), "state": os.path.join(data, "model-keeper.json"), "catalog": ""}
ms.run_sweep(lab, provider="kilo", workers=1, limit=40, now=1000.0, list_fn=lambda e: LISTING, caller=caller,
             tool_caller=lambda p, m: True, paths=paths, entry=ENTRY, all_models=False)
st = mh.load(paths["health"])
check("every listed model has a record", all("kilo/" + m["id"] in st for m in LISTING), str(sorted(st)))

print("test_health_writers: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
