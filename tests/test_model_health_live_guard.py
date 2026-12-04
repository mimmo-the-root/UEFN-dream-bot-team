#!/usr/bin/env python3
"""pkg-441 / T-248: guard tests for the live free-only probe in tools/model_health.py.

Synthetic catalogs and a fake caller: no key value, no network call, no real state file.
"""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_catalog as mc  # noqa: E402
import model_health as mh  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


CATALOG = {
    "p1": {"base_url": "https://example.test/v1", "auth": {"type": "bearer_env", "key_env": "P1_KEY"},
           "free_patterns": ["^free-"], "paid_patterns": ["^paid-"], "models": ["free-a", "free-b", "paid-x"]},
    "p2": {"base_url": "https://example.test/v1", "auth": {"type": "keyless", "key_env": "P2_KEY"},
           "free_patterns": ["^free-"], "paid_patterns": [], "models": ["free-c"]},
    "p3": {"base_url": "https://example.test/v1", "auth": {"type": "bearer_env", "key_env": "P3_KEY"},
           "free_patterns": [], "paid_patterns": [".+"], "models": ["paid-only"]},
}

# 1. Selection: free models only, never a paid id.
targets = mh.free_targets(CATALOG)
names = [(row["provider"], row["model"]) for row in targets]
check("free_targets picks the free ids only", names == [("p1", "free-a"), ("p1", "free-b"), ("p2", "free-c")], str(names))
check("no paid id can enter the run", not any(name.startswith("paid-") for _, name in names), str(names))
check("assert_free rejects a paid id", not mh.is_free_target("p1", "paid-x", CATALOG))
try:
    mh.assert_free("p1", "paid-x", CATALOG)
    check("assert_free raises on paid id", False)
except ValueError:
    check("assert_free raises on paid id", True)

real_catalog = mc.load(os.path.join(ROOT, "data", "provider-catalog.json"))
real_names = [(row["provider"], row["model"]) for row in mh.free_targets(real_catalog)]
check("real catalog: deepseek/ollama/zenmux not selected",
      not any(p in ("deepseek", "ollama", "zenmux") for p, _ in real_names), str(real_names))
check("real catalog: only free ids selected", all(mc.is_free(p, m, real_catalog) for p, m in real_names))

# 2. First 429 stops that provider; another provider still runs.
seen = []


def caller429(provider, model, prompt):
    seen.append((provider, model))
    if provider == "p1":
        return {"status": 429, "latency_ms": 12.0}
    return {"ok": True, "text": "OK", "latency_ms": 9.0}


store = {}
log = {}
res = mh.probe_catalog(CATALOG, store=store, caller=caller429, log=log, now=1000.0, key_present=lambda _k: True)
check("first 429 is the only p1 call", [m for p, m in seen if p == "p1"] == ["free-a"], str(seen))
check("429 recorded as quota_429", store["p1/free-a"]["error_class"] == "quota_429" and store["p1/free-a"]["state"] == "failing")
check("skipped models stay untested, not fabricated", store["p1/free-b"]["state"] == "untested"
      and store["p1/free-b"].get("block_reason") == "provider_stopped:quota_429", str(store.get("p1/free-b")))
check("other provider still probed", ("p2", "free-c") in seen and store["p2/free-c"]["state"] == "working")
check("429 stop in the log", any(x.get("provider") == "p1" and x.get("reason") == "quota_429" for x in log.get("provider_stops", [])), str(log))

# 2b. Other HTTP statuses keep their class, so the retest rules stay correct.
codes = iter((404, 503))
store_codes = {}
mh.probe_catalog({"p4": {"base_url": "https://example.test/v1", "auth": {"type": "keyless"},
                         "free_patterns": [".+"], "paid_patterns": [], "models": ["gone", "busy"]}},
                 store=store_codes, caller=lambda p, m, prompt: {"status": next(codes), "latency_ms": 7.0},
                 now=1000.0)
check("404 stays gone_404", store_codes["p4/gone"]["error_class"] == "gone_404", str(store_codes["p4/gone"]))
check("503 stays server_5xx", store_codes["p4/busy"]["error_class"] == "server_5xx", str(store_codes["p4/busy"]))

# 2c. Reclassify from a real logged status without a new call or a new test count.
store_rc = {}
mh.record_result(store_rc, "p5", "gone", {"ok": False, "error": "other"}, 1000.0)
log_rc = {"calls": [{"provider": "p5", "model": "gone", "free": True, "http": 404, "error_class": "other"}]}
changed = mh.reclassify_log(log_rc, store_rc)
check("reclassify 404 from log", changed == ["p5/gone:gone_404"] and store_rc["p5/gone"]["error_class"] == "gone_404", str(changed))
check("reclassify adds no test", store_rc["p5/gone"]["tests_count"] == 1 and store_rc["p5/gone"]["next_test"] == 1000.0 + 7 * 86400)

# 3. No key: no call, untested with a real block reason, never a pass.
seen2 = []
store2 = {}
log2 = {}
SENTINEL = "SENTINEL_KEY_VALUE_XYZ"
res2 = mh.probe_catalog(CATALOG, store=store2, caller=lambda p, m, prompt: seen2.append((p, m)) or {"ok": True},
                        log=log2, now=1000.0, key_present=lambda k: False,
                        key_reader=lambda k: SENTINEL)
check("no key means no call", seen2 == [("p2", "free-c")], str(seen2))
check("no key needs the key, not working or failing", store2["p1/free-a"]["state"] == "untested-needs-key"
      and store2["p1/free-a"].get("block_reason") == "no_key", str(store2.get("p1/free-a")))
check("no_key counted separately, never as failing", res2["counts"]["needs_key"] >= 2
      and res2["counts"]["failing"] == 0, str(res2["counts"]))

# 2d. A refused key is a key problem, not a failing model.
store401 = {}
mh.probe_catalog({"p9": {"base_url": "https://example.test/v1", "auth": {"type": "keyless"},
                         "free_patterns": [".+"], "paid_patterns": [], "models": ["m"]}},
                 store=store401, caller=lambda p, m, prompt: {"status": 401},
                 now=1000.0)
check("401 is needs-key, not failing", store401["p9/m"]["state"] == "untested-needs-key"
      and store401["p9/m"]["error_class"] == "auth_401_403", str(store401["p9/m"]))

# 4. The log proves no paid call was made and no key value was written.
seen3 = []
store3 = {}
log3 = {}
mh.probe_catalog(CATALOG, store=store3, caller=lambda p, m, prompt: seen3.append((p, m)) or {"ok": True, "latency_ms": 5.0},
                 log=log3, now=1000.0, key_present=lambda k: True, key_reader=lambda k: SENTINEL)
all_calls = log.get("calls", []) + log3.get("calls", [])
check("every logged call is free", all(c.get("free") is True for c in all_calls), str(all_calls))
check("paid_calls is zero in both logs", log.get("paid_calls") == 0 and log3.get("paid_calls") == 0)
check("no key value in either log", SENTINEL not in json.dumps(log) and SENTINEL not in json.dumps(log3))

# 5. Report builder counts agree with the store and never enables the keeper.
tmp = tempfile.mkdtemp()
report_path = os.path.join(tmp, "report.md")
written = mh.write_report(report_path, res, CATALOG)
text = open(written, encoding="utf-8").read()
check("report has working/failing/needs key/untested counts", all(word in text for word in ("working", "failing", "needs key", "untested")))
check("keeper is reported, not enabled by default", "keeper" in text.lower() and "not enabled by default" in text.lower())

print("test_model_health_live_guard: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
