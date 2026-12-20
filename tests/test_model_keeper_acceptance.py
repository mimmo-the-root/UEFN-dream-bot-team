#!/usr/bin/env python3
"""T-266: acceptance run of the enabled model keeper with a fake catalog, fake router keys and fake callers. No network."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402

tmp = tempfile.mkdtemp(prefix="model-keeper-acceptance-")
paths = {"health": os.path.join(tmp, "health.json"), "state": os.path.join(tmp, "state.json"),
         "catalog": os.path.join(tmp, "catalog.json"), "decision": os.path.join(tmp, "decisions.jsonl")}
catalog = {
    "p1": {"base_url": "https://p1.test/v1", "auth": {"type": "bearer_env", "key_env": "P1_KEY"},
           "free_patterns": [".+"], "paid_patterns": [], "models": ["free-a", "free-b"]},
    "p2": {"base_url": "https://p2.test/v1", "auth": {"type": "keyless"},
           "free_patterns": ["^free-"], "paid_patterns": [], "models": ["free-c", "free-d"]},
    "p3": {"base_url": "https://p3.test/v1", "auth": {"type": "keyless"},
           "free_patterns": [".+"], "paid_patterns": [], "models": ["free-e"]},
    "paid": {"base_url": "https://paid.test/v1", "auth": {"type": "keyless"},
             "free_patterns": [], "paid_patterns": [".+"], "models": ["gpt-4o"]},
    "unknown": {"base_url": "https://unknown.test/v1", "auth": {"type": "keyless"},
                "free_patterns": [], "paid_patterns": [], "models": ["mystery"]},
}
providers = {"p1": {"key": "P1_KEY"}, "p2": {"keyless": True}, "p3": {"keyless": True},
             "paid": {"key": "PAID_KEY"}, "unknown": {"keyless": True}}
keys = {"PAID_KEY": "SENTINEL_DO_NOT_LOG"}
called = []
responses = {"free-c": {"status": 429}, "free-e": "OK\n5\n1,2,3"}


def caller(provider, model, prompt):
    called.append((provider, model))
    answer = responses.get(model, "OK\n5\n1,2,3")
    return answer if isinstance(answer, dict) else {"ok": True, "text": answer, "latency_ms": 8.0}


settings = {"spacing_min": 0, "daily_quota": 1000, "quota_share": 0.10,
            "busy_min": 10, "interval_min": 10}
for tick in (0, 600, 1200):
    mk.run_once(paths=paths, settings=settings, catalog=catalog, caller=caller,
                now=tick, providers=providers, keys=keys)

store = mh.load(paths["health"])
sm = mh.summary(store)
queued = [r["provider"] + "/" + r["model"] for r in mh.due(store, 1200)
          if r["state"] == "untested"]
decisions = open(paths["decision"], encoding="utf-8").read()
status = mk.status(paths=paths, settings=settings, now=1200)["text"]
failures = []
if (sm["working"], sm["failing"], sm["needs_key"], sm["untested"], sm["total"]) != (1, 1, 2, 1, 5):
    failures.append("summary " + str(sm))
if called != [("p2", "free-c"), ("p3", "free-e"), ("p3", "free-e")]:   # T-783: the third tick has no instruct probe due, so one translation probe
    failures.append("calls " + str(called))
if queued != ["p2/free-d"]:
    failures.append("queued " + str(queued))
if len(decisions.splitlines()) != 3 or "SENTINEL_DO_NOT_LOG" in decisions:
    failures.append("decision log")
if not status.startswith("keeper: last run ") or "calls today 3/100" not in status:
    failures.append("status " + status)
if failures:
    print("FAIL " + "; ".join(failures))
    sys.exit(1)
print("table: working %d, failing %d, needs key %d, untested %d (total %d); queued: %s" %
      (sm["working"], sm["failing"], sm["needs_key"], sm["untested"], sm["total"], ",".join(queued)))
print(status)
print("paid calls: 0; paid/unknown refused: 2; decision lines: %d" % len(decisions.splitlines()))
print("test_model_keeper_acceptance: ok")
