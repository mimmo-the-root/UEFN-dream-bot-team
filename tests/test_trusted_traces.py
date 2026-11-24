import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "user-level-hooks"))
home = tempfile.mkdtemp(prefix="trusted_traces_")
os.environ["DREAM_ROUTER_HOME"] = home

import dream_router as dr
import model_history as mh

dr.HOME = home
mh.HOME = home
mh.USAGE_FILE = os.path.join(home, "usage.json")
mh.PERF_FILE = os.path.join(home, "perf.json")
SCHEMA = {"area", "cache_creation", "cache_read", "cmd", "model_source", "models", "outcome", "tokens_in", "tokens_out", "ts"}


def test_run_row_pins_cache_and_unknown():
    dr.record_run("gemini", "flash", 120, 30, True, 7, 3)
    dr.record_run("zai", "glm", None, None, False, None, None)
    path = os.path.join(home, "telemetry", "runs.jsonl")
    rows = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
    assert len(rows) == 2
    assert set(rows[0]) == SCHEMA
    assert rows[0]["cache_read"] == 7 and rows[0]["cache_creation"] == 3
    assert rows[0]["tokens_in"] == 120 and rows[0]["tokens_out"] == 30
    assert rows[1]["tokens_in"] == "unknown" and rows[1]["cache_read"] == "unknown"


def test_to_anthropic_exposes_cache_without_inflating_input():
    out = dr.to_anthropic({"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}],
                           "usage": {"prompt_tokens": 100, "completion_tokens": 20,
                                     "prompt_tokens_details": {"cached_tokens": 40},
                                     "cache_creation_input_tokens": 10}}, {}, "gemini/flash")
    u = out["usage"]
    assert u["input_tokens"] == 100 and u["output_tokens"] == 20
    assert u["cache_read_input_tokens"] == 40 and u["cache_creation_input_tokens"] == 10


def test_recent_models_sums_new_and_old_hour_buckets():
    h = int(time.time() // 3600)
    data = {"gemini/flash": {"provider": "gemini", "model": "flash",
                             "hours": {str(h): [10, 2, 1, 0, 7, 3], str(h - 1): [5, 1, 1, 0]}}}
    with open(os.path.join(home, "usage-72h.json"), "w", encoding="utf-8") as f:
        json.dump(data, f)
    row = dr.recent_models()[0]
    assert row["input"] == 15 and row["output"] == 3
    assert row["cache_read"] == 7 and row["cache_creation"] == 3


def test_record_usage_writes_monthly_cache_separately():
    dr.STATE["models"].clear()
    dr.record_usage("gemini", "flash", 50, 10, True, 8, 2)
    usage = json.load(open(os.path.join(home, "usage.json"), encoding="utf-8"))
    m = usage["models"]["gemini/flash"]
    assert m["input"] == 50 and m["output"] == 10
    assert m["cache_read"] == 8 and m["cache_creation"] == 2


def test_daily_history_keeps_cache_fields():
    date = time.strftime("%Y-%m-%d")
    usage = {"month": date[:7], "models": {"gemini/flash": {
        "provider": "gemini", "model": "flash", "input": 50, "output": 10,
        "requests": 1, "errors": 0, "last": time.time(), "cache_read": 8, "cache_creation": 2}}}
    with open(mh.USAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(usage, f)
    with open(mh.PERF_FILE, "w", encoding="utf-8") as f:
        json.dump({"gemini/flash": {"ok": 1, "fail": 0, "ms": 100}}, f)
    row = mh.daily_history(date)[0]
    assert row["tokens_in"] == 50 and row["tokens_out"] == 10
    assert row["cache_read"] == 8 and row["cache_creation"] == 2


test_run_row_pins_cache_and_unknown()
test_to_anthropic_exposes_cache_without_inflating_input()
test_recent_models_sums_new_and_old_hour_buckets()
test_record_usage_writes_monthly_cache_separately()
test_daily_history_keeps_cache_fields()
print("test_trusted_traces: ok")
