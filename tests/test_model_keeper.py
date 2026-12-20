#!/usr/bin/env python3
"""T-217 / pkg-407: tools/model_keeper.py - free-only, slow, rule-scored probing with fake providers."""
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


def fake_caller(calls, responses=None):
    responses = responses or {}

    def call(provider, model, prompt):
        calls.append((provider, model, prompt))
        answer = responses.get(model, "OK\n5\n1,2,3")
        return answer if isinstance(answer, dict) else {"ok": True, "text": answer, "latency_ms": 10}

    return call


FAST = {"spacing_min": 0, "daily_quota": 1000, "quota_share": 0.10, "busy_min": 10}

paid_store, paid_state, paid_calls = {}, {}, []
res = mk.probe(paid_store, paid_state, {"paidprov": ["gpt-4o", {"model": "claude-3", "price": 3}]}, fake_caller(paid_calls), now=0, settings=FAST)
check("paid ids are refused before any network call", paid_calls == [] and len(res["skipped"]) >= 2, str(res))
check("paid ids are never added to the health store", paid_store == {}, str(paid_store))

unknown_calls = []
res = mk.probe({}, {}, {"mystery": ["unknown-model"]}, fake_caller(unknown_calls), now=0, settings=FAST)
check("unknown price is skipped before any network call", unknown_calls == [] and any("unknown" in x["reason"] for x in res["skipped"]), str(res))

cover_calls = []
cover_store = {}
cat = {"a": ["m1:free", "m2:free", "m3:free"]}
for _ in range(3):
    mk.probe(cover_store, {}, cat, fake_caller(cover_calls), now=0, settings=FAST)
check("all untested models are covered in turn", [c[1] for c in cover_calls] == ["m1:free", "m2:free", "m3:free"], str([c[1] for c in cover_calls]))

spacing_calls = []
spacing_state = {}
spacing_store = {}
mk.probe(spacing_store, spacing_state, {"a": ["m1:free", "m2:free"]}, fake_caller(spacing_calls), now=1000, settings=dict(FAST, spacing_min=5))
res2 = mk.probe(spacing_store, spacing_state, {"a": ["m1:free", "m2:free"]}, fake_caller(spacing_calls), now=1060, settings=dict(FAST, spacing_min=5))
mk.probe(spacing_store, spacing_state, {"a": ["m1:free", "m2:free"]}, fake_caller(spacing_calls), now=1301, settings=dict(FAST, spacing_min=5))
check("never two calls to one provider within the spacing", [c[1] for c in spacing_calls] == ["m1:free", "m2:free"] and res2["probe"] is None, str([(c[1], x) for c, x in zip(spacing_calls, range(len(spacing_calls)))]) + " " + str(res2))

cap_calls = []
cap_state = {}
cap_store = {}
for tick in range(4):
    mk.probe(cap_store, cap_state, {"a": ["c0:free", "c1:free", "c2:free", "c3:free"]}, fake_caller(cap_calls), now=tick, settings=dict(FAST, daily_quota=100, quota_share=0.02))
check("daily cap per provider holds", len(cap_calls) == 2, str([c[1] for c in cap_calls]))

# T-266: the real router provider table decides which env var/key file is needed.
key_calls = []
key_store = {}
res = mk.probe(key_store, {}, {"a": ["m1:free", "m2:free"]}, fake_caller(key_calls), now=0,
               settings=FAST, providers={"a": {"key": "A_KEY"}}, keys={})
check("needs key is skipped before a call", key_calls == [] and res["probe"] is None, str(res))
check("needs key is recorded with provider and env detail, not failing",
      key_store["a/m1:free"]["state"] == "untested-needs-key"
      and key_store["a/m1:free"]["error_class"] == "auth_401_403"
      and key_store["a/m1:free"]["key_env"] == "A_KEY"
      and key_store["a/m1:free"]["keys_hint"] == "~/.dream-router/keys.env", str(key_store))

global_calls = []
global_state = {}
global_store = {}
big_catalog = {"a": ["m%03d:free" % i for i in range(105)]}
for tick in range(102):
    mk.probe(global_store, global_state, big_catalog, fake_caller(global_calls), now=tick,
             settings=FAST, providers={"a": {"keyless": True}}, keys={})
check("never more than 100 calls a day, across all models", len(global_calls) == 100, str(len(global_calls)))

stop_calls = []
stop_state = {}
stop_store = {}
responses = {"c1:free": {"status": 429}, "c2:free": "OK\n5\n1,2,3"}
mk.probe(stop_store, stop_state, {"groq": ["c1:free", "c2:free"]},
         fake_caller(stop_calls, responses), now=0, settings=FAST,
         providers={"groq": {"keyless": True}}, keys={})
mid = mk.probe(stop_store, stop_state, {"groq": ["c1:free", "c2:free"]},
               fake_caller(stop_calls, responses), now=30, settings=FAST,
               providers={"groq": {"keyless": True}}, keys={})
check("first 429 stops the provider until its reset", len(stop_calls) == 1 and mid["probe"] is None
      and stop_state["provider_stops"]["groq"]["until"] == 60,
      str((stop_calls, mid, stop_state)))
after = mk.probe(stop_store, stop_state, {"groq": ["c1:free", "c2:free"]},
                 fake_caller(stop_calls, responses), now=61, settings=FAST,
                 providers={"groq": {"keyless": True}}, keys={})
check("the provider is retested after its reset", after["probe"] is not None
      and len(stop_calls) == 2 and "groq" not in stop_state["provider_stops"],
      str((stop_calls, after, stop_state)))

diff_state = {"snapshots": {"a": ["old:free"]}}
diff = mk.probe({}, diff_state, {"a": ["new:free"]}, fake_caller([]), now=0, settings=FAST)["diff"]
check("added and removed models are reported", diff == {"a": {"added": ["new:free"], "removed": ["old:free"]}}, str(diff))

paid_calls = []
paid_state = {}
paid_store = {}
mk.probe(paid_store, paid_state, {"a": ["bad:free"]}, fake_caller(paid_calls, {"bad:free": {"status": 402}}), now=0, settings=FAST)
second = mk.probe(paid_store, paid_state, {"a": ["bad:free"]}, fake_caller(paid_calls, {"bad:free": {"status": 402}}), now=99999, settings=FAST)
check("402 marks the model paid for good", len(paid_calls) == 1 and "a/bad:free" in paid_state["paid"] and second["probe"] is None, str(paid_state) + " " + str(second))
check("402 is permanent in the health table", paid_store["a/bad:free"]["permanent"] is True and paid_store["a/bad:free"]["error_class"] == "paid_402", str(paid_store))

check("mini task scores all three levels by rules", mk.score_answer("OK\n5\n1,2,3") == 3 and mk.score_answer("ok\n4\n1,2,3") == 2, str((mk.score_answer("OK\n5\n1,2,3"), mk.score_answer("ok\n4\n1,2,3"))))

tmp = tempfile.mkdtemp(prefix="model-keeper-test-")
paths = {"health": os.path.join(tmp, "health.json"), "state": os.path.join(tmp, "state.json"),
         "decision": os.path.join(tmp, "decisions.jsonl")}
for tick in (0, 600, 1200):
    mk.run_once(paths=paths, settings=dict(FAST, interval_min=10),
                catalog={"a": ["r1:free", "r2:free", "r3:free"]},
                caller=fake_caller([], {"r1:free": "OK\n5\n1,2,3"}), now=tick,
                providers={"a": {"keyless": True}}, keys={})
lines = open(paths["decision"], encoding="utf-8").read().splitlines()
check("one decision line per run, without key values", len(lines) == 3
      and all(json.loads(line).get("event") == "model_keeper_decision" for line in lines)
      and "A_KEY" not in "".join(lines), lines)
line = mk.status(paths=paths, settings=dict(FAST, interval_min=10), now=1200)["text"]
check("status line names last run, next run and daily calls", line.startswith("keeper: last run ")
      and ", next " in line and ", calls today 3/100" in line, line)

with open(os.path.join(ROOT, "project-template", "Claude", "config", "kit-settings.json"), encoding="utf-8") as fh:
    settings_json = json.load(fh)
pipeline = settings_json.get("pipeline", {})
example = (pipeline.get("component_examples") or {}).get("model_keeper") or {}
check("kit-settings has model keeper only as a disabled example", example.get("enabled") is False and not any("model_keeper" in str(c) for c in pipeline.get("components", [])), str(example))
check("the guardian would run the keeper every ten minutes", example.get("interval_min") == 10, str(example))

print("test_model_keeper: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
