#!/usr/bin/env python3
"""T-217 / pkg-407: tools/model_keeper.py - free-only, slow, rule-scored probing with fake providers."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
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
check("no daily cap: every free model is probed", len(cap_calls) == 4, str([c[1] for c in cap_calls]))
check("no daily cap in defaults", not any(k in mk.DEFAULT_SETTINGS for k in ("daily_quota", "quota_share")) and mk.DEFAULT_SETTINGS["spacing_min"] == 5, str(mk.DEFAULT_SETTINGS))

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

with open(os.path.join(ROOT, "project-template", "Claude", "config", "kit-settings.json"), encoding="utf-8") as fh:
    settings_json = json.load(fh)
pipeline = settings_json.get("pipeline", {})
example = (pipeline.get("component_examples") or {}).get("model_keeper") or {}
check("kit-settings has model keeper only as a disabled example", example.get("enabled") is False and not any("model_keeper" in str(c) for c in pipeline.get("components", [])), str(example))
check("lab catalog falls back to the shipped free catalog", len(mk.catalog_for({})) > 0, str(mk.mc.CATALOG_PATH))

print("test_model_keeper: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
