#!/usr/bin/env python3
"""Tests for race_oracle.py (T-037). Fake model callables only, no network."""

import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "user-level-hooks"))

# dream_router reads DREAM_ROUTER_HOME at import time: set it first, so no test writes the owner's router folder.
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()

from tools.race_oracle import gain_from_simulated, load, race, record_result, report, save


def fake(out, delay=0.0, exc=None):
    def m(pkg):
        time.sleep(delay)
        if exc:
            raise exc
        return out
    return m


def oracle(out):
    return out == "good"


def test_fast_pass_wins_and_slow_is_not_waited():
    t0 = time.monotonic()
    r = race("pkg", {"a": fake("good", 0.01), "b": fake("good", 0.5)}, oracle)
    assert r["ok"] and r["winner"] == "a" and r["output"] == "good"
    assert r["losers"].get("b") in ("not_finished", "winner_waited")
    assert r["latency"] < 1.0 and time.monotonic() - t0 < 1.0


def test_fast_fail_loses_to_slower_pass():
    r = race("pkg", {"a": fake("bad", 0.0), "b": fake("good", 0.05)}, oracle)
    assert r["winner"] == "b" and r["losers"] == {"a": "failed_oracle"}


def test_exception_loses():
    r = race("pkg", {"a": fake(None, 0.0, RuntimeError("boom")), "b": fake("good", 0.05)}, oracle)
    assert r["winner"] == "b" and r["losers"]["a"] == "error: boom"


def test_nobody_passes():
    r = race("pkg", {"a": fake("bad"), "b": fake("worse")}, oracle)
    assert not r["ok"] and r["winner"] is None and r["output"] is None
    assert r["losers"] == {"a": "failed_oracle", "b": "failed_oracle"}


def test_timeout_marks_not_finished():
    r = race("pkg", {"a": fake("good", 0.5)}, oracle, timeout=0.05)
    assert not r["ok"] and r["losers"] == {"a": "not_finished"}


def test_injected_clock_and_package_passed():
    seen = []
    ticks = iter([10.0, 12.5, 12.5, 12.5, 99.0])
    r = race("PKG", {"a": lambda p: (seen.append(p), "good")[1]}, oracle, clock=lambda: next(ticks))
    assert seen == ["PKG"] and r["latency"] == 2.5


def test_empty_models_raises():
    try:
        race("pkg", {}, oracle)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_acceptance_and_latency_gain_from_simulated_data():
    rows = []
    for i in range(100):
        single_ok = i < 80
        race_ok = i < 92
        rows.append({"package_type": "py-fix",
                     "single": {"ok": single_ok, "latency": 2.0, "model": "m1"},
                     "race": {"ok": race_ok, "latency": 0.6 if race_ok else 2.0, "model": "m1|m2"}})
    rep = gain_from_simulated(rows)["py-fix"]
    assert rep["n"] == 100
    assert rep["single_accept_pct"] == 80.0
    assert rep["race_accept_pct"] == 92.0
    assert rep["accept_gain_pct"] == 12.0
    assert rep["latency_gain_s"] > 0


def test_record_and_report_persist():
    old = os.environ.get("DREAM_ROUTER_HOME")
    tmp = tempfile.mkdtemp()
    os.environ["DREAM_ROUTER_HOME"] = tmp
    try:
        st = load()
        record_result(st, "small", {"ok": False, "latency": 3.0, "model": "a"}, {"ok": True, "latency": 1.0, "model": "b"})
        save(st)
        rep = report(load())["small"]
        assert rep["accept_gain_pct"] == 100.0 and rep["latency_gain_s"] == 2.0
    finally:
        if old is None:
            os.environ.pop("DREAM_ROUTER_HOME", None)
        else:
            os.environ["DREAM_ROUTER_HOME"] = old


def test_router_integration_race_off_by_default():
    import dream_router as dr
    assert dr.DEFAULT_SETTINGS["race_oracle"] is False


def test_router_integration_records_race_vs_single():
    import dream_router as dr
    old_home = os.environ.get("DREAM_ROUTER_HOME")
    tmp = tempfile.mkdtemp()
    os.environ["DREAM_ROUTER_HOME"] = tmp
    real_home, dr.HOME = dr.HOME, tmp   # HOME is read at import time: move it on the module too
    real = {"providers": dr.providers, "keys": dr.keys, "endpoint": dr.endpoint, "provider_models": dr.provider_models, "_http": dr._http, "check_all": dr.check_all}
    try:
        dr.check_all = lambda: []
        dr.providers = lambda: {"p1": {"base": "http://fake/v1", "key": "K", "models": ["slow", "fast"], "prefer": []}}
        dr.keys = lambda: {"K": "k" * 12}
        dr.endpoint = lambda p, k: ("http://fake/v1", k)
        dr.provider_models = lambda name, p, key, limit=3, explore=False: ["slow", "fast"]
        dr.SHADOW_SYNC = True
        def fake_http(url, key, payload=None, timeout=180):
            model = (payload or {}).get("model")
            if model == "slow":
                return {"choices": [{"message": {"content": "bad"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}
            return {"choices": [{"message": {"content": "good"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}
        dr._http = fake_http
        dr.RACE_ORACLE_JUDGE = lambda req, out: "good" in str(out)
        dr._write_json("routing.json", {"enabled": True, "chain": ["p1"], "race_oracle": True, "race_oracle_models": 2, "router_v2": False})
        dr.STATE["cooldown"].clear(); dr.STATE["breaker"].clear(); dr.STATE["bad"].clear(); dr.STATE["checked"] = {"p1": 1e18}
        dr.STATE["perf"] = {}
        out, via, errs = dr.route({"model": "x", "max_tokens": 5, "metadata": {"package_type": "small"}, "messages": [{"role": "user", "content": "hi"}]})
        assert out["content"][0]["text"] == "good"
        rep = report(load())["small"]
        assert rep["n"] == 1 and rep["single_accept_pct"] == 0.0 and rep["race_accept_pct"] == 100.0 and rep["accept_gain_pct"] == 100.0
    finally:
        dr.providers, dr.keys, dr.endpoint, dr.provider_models, dr._http, dr.check_all = real["providers"], real["keys"], real["endpoint"], real["provider_models"], real["_http"], real["check_all"]
        dr.RACE_ORACLE_JUDGE = None
        dr.HOME = real_home
        if old_home is None:
            os.environ.pop("DREAM_ROUTER_HOME", None)
        else:
            os.environ["DREAM_ROUTER_HOME"] = old_home


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
