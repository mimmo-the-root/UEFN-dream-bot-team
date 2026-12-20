#!/usr/bin/env python3
"""T-619: keeper must probe free models when the route is paid ONLY because no free model is healthy."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_keeper as mk  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def run(route, busy):
    calls = []

    def caller(provider, model, prompt):
        calls.append((provider, model))
        return {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 5}

    tmp = tempfile.mkdtemp()
    lab = os.path.join(tmp, "Claude")
    os.makedirs(os.path.join(lab, "logs"))
    os.makedirs(os.path.join(tmp, "data"))
    if busy:  # a Cod tool row right now
        import time
        with open(os.path.join(lab, "logs", "cod-activity.jsonl"), "w") as f:
            f.write(json.dumps({"ts": time.time()}) + "\n")
    cat = {"prov": ["m1:free"]}
    real = mk.mr.current_route
    mk.mr.current_route = lambda *a, **k: route
    try:
        res = mk.run_once(lab=lab, settings={"spacing_min": 0, "daily_quota": 1000, "quota_share": 0.10, "busy_min": 10},
                          catalog=cat, caller=caller)
    finally:
        mk.mr.current_route = real
    return calls, res


unrouted = {"mode": "paid", "route_tier": "paid", "status": "unrouted", "reason": "no healthy model in the T-216 table", "free_names": []}
calls, res = run(unrouted, busy=True)
check("unrouted paid route still probes a free model (even with Cod busy)", calls == [("prov", "m1:free")], str(res))

chosen = {"mode": "paid", "route_tier": "paid", "status": "ok", "reason": "", "provider": "claude", "model": "x", "free_names": ["prov"]}
calls, res = run(chosen, busy=False)
check("a paid route that was chosen on purpose still does not probe", calls == [], str(res))


# catalog fallback: a lab without data/provider-catalog.json must use the kit catalog, not an empty one
tmp = tempfile.mkdtemp()
lab = os.path.join(tmp, "Claude")
os.makedirs(lab)
os.makedirs(os.path.join(tmp, "data"))
path = mk._paths(lab)["catalog"]
check("missing lab catalog falls back to the kit catalog", os.path.isfile(path) and len(mk.catalog_entries(path)) > 0, path)

print("FAILED: %s" % fails if fails else "ALL OK")
sys.exit(1 if fails else 0)
