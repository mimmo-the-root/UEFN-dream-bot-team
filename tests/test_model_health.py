#!/usr/bin/env python3
"""T-216 / pkg-393: tools/model_health.py - retest rules per error class, due() order, summary counts. Temp paths only, no model is called."""
import os
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402

REAL_PATH = mh.default_path()
_real_stamp = None
if os.path.exists(REAL_PATH):
    _st = os.stat(REAL_PATH)
    _real_stamp = (_st.st_mtime_ns, _st.st_size)

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def utc(y, mo, d, h=0, mi=0, s=0):
    return datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc).timestamp()


NOW = utc(2026, 11, 26, 14, 30, 10)

# 429 -> next_test at the provider reset
s = {}
r = mh.record_result(s, "openrouter", "m1", 429, NOW)
check("429: failing, quota_429", r["state"] == "failing" and r["error_class"] == "quota_429")
check("429 daily provider: next_test = next 00:00 UTC", r["next_test"] == utc(2026, 11, 27), str(r["next_test"]))
r = mh.record_result(s, "groq", "m2", "quota_429", NOW)
check("429 per-minute provider: next minute boundary", r["next_test"] == utc(2026, 11, 26, 14, 31), str(r["next_test"]))
r = mh.record_result(s, "cohere", "m3", 429, NOW)
check("429 monthly provider: first of next month", r["next_test"] == utc(2026, 12, 1), str(r["next_test"]))
r = mh.record_result(s, "cohere", "m4", 429, utc(2026, 12, 31, 23))
check("monthly reset rolls over the year", r["next_test"] == utc(2027, 1, 1))
r = mh.record_result(s, "unknown-provider", "m5", 429, NOW)
check("provider without a window: daily default", r["next_test"] == utc(2026, 11, 27))
r = mh.record_result(s, "openrouter", "m6", 429, utc(2026, 11, 26, 0, 0, 0))
check("429 exactly at the reset moment goes to the NEXT reset", r["next_test"] == utc(2026, 11, 27))

# 402 permanent, never in due()
s = {}
r = mh.record_result(s, "p", "paid", 402, NOW)
check("402: failing, permanent, no next_test", r["state"] == "failing" and r["permanent"] is True and r["next_test"] is None and r["error_class"] == "paid_402")
check("402 is never in due(), even years later", mh.due(s, NOW + 5 * 365 * 86400) == [])
mh.record_result(s, "p", "paid", 402, NOW + 10)
check("402 stays permanent after another test", s["p/paid"]["permanent"] is True and mh.due(s, NOW + 99999999) == [])

# 404 weekly
s = {}
r = mh.record_result(s, "p", "gone", 404, NOW)
check("404: first time, 1 h (KEEPER-4: no more 7 days)", r["error_class"] == "gone_404" and r["next_test"] == NOW + 3600 and not r["permanent"])

# 5xx and timeout double up to 24 h
s = {}
steps = []
for i in range(7):
    steps.append(mh.record_result(s, "p", "flaky", 503, NOW)["next_test"] - NOW)
check("5xx doubles 1h 2h 4h 8h 16h then caps at 24h", steps == [3600, 7200, 14400, 28800, 57600, 86400, 86400], str(steps))
check("5xx error_class", s["p/flaky"]["error_class"] == "server_5xx")
s = {}
t = [mh.record_result(s, "p", "slow", "timeout", NOW)["next_test"] - NOW for _ in range(3)]
check("timeout doubles too", t == [3600, 7200, 14400] and s["p/slow"]["error_class"] == "timeout", str(t))
mh.record_result(s, "p", "slow", {"ok": True}, NOW)
check("a success resets the streak", s["p/slow"]["fail_streak"] == 0 and s["p/slow"]["state"] == "working" and s["p/slow"]["next_test"] == NOW + 86400)
check("after a reset the doubling starts again at 1h", mh.record_result(s, "p", "slow", 500, NOW)["next_test"] - NOW == 3600)
check("other error: 1h", mh.record_result(s, "p", "odd", "weird", NOW)["next_test"] - NOW == 3600)

# T-266: a refused key is its own class and is never counted as a failing model
s = {}
r = mh.record_result(s, "p", "badkey", 401, NOW)
check("401: needs key, not failing", r["state"] == "untested-needs-key" and r["error_class"] == "auth_401_403"
      and r["permanent"] is False and r["next_test"] - NOW == 6 * 3600, str(r))
r = mh.record_result(s, "p", "forbidden", 403, NOW)
check("403: needs key, not failing", r["state"] == "untested-needs-key" and r["error_class"] == "auth_401_403", str(r))
check("needs key is not in due() before its retest", mh.due(s, NOW + 3600) == [])
check("needs key is due again after six hours", len(mh.due(s, NOW + 6 * 3600)) == 2)

fake_providers = {"gemini": {"key": "GEMINI_API_KEY"}, "kilo": {"keyless": True}}
info = mh.router_key_status("gemini", providers=fake_providers, keys={})
check("missing key names provider, env var and keys file", info["provider"] == "gemini"
      and info["key_env"] == "GEMINI_API_KEY" and info["keys_hint"] == "~/.dream-router/keys.env"
      and info["ok"] is False and info["reason"] == "no_key", str(info))
check("keyless provider needs no key", mh.router_key_status("kilo", providers=fake_providers, keys={})["ok"] is True)
check("real router provider table is read", mh.router_table().get("gemini", {}).get("key") == "GEMINI_API_KEY")

s = {}
n = mh.record_from_check(s, [{"provider": "p", "model": "m", "ok": False,
                              "why": "the key was refused (HTTP 403)"}], NOW)
check("Test keys 403 is needs-key, not failing", n == 1
      and s["p/m"]["state"] == "untested-needs-key" and s["p/m"]["error_class"] == "auth_401_403", str(s))

s = {}
r = mh.mark_blocked(s, "p", "m", "no_key", NOW,
                    {"key_env": "P_KEY", "keys_hint": "~/.dream-router/keys.env"})
check("no_key block is needs-key with provider detail", r["state"] == "untested-needs-key"
      and r["error_class"] == "auth_401_403" and r["key_env"] == "P_KEY"
      and mh.summary(s)["failing"] == 0, str(r))

s = {}
mh.record_result(s, "p", "k", "other", 1000.0)
log = {"calls": [{"provider": "p", "model": "k", "free": True, "http": 401}]}
changed = mh.reclassify_log(log, s)
check("reclassify 401 from log", changed == ["p/k:auth_401_403"]
      and s["p/k"]["state"] == "untested-needs-key" and s["p/k"]["tests_count"] == 1, str(changed))

# fields, rate and latency median
s = {}
for lat in (100, 300, 200):
    mh.record_result(s, "p", "m", {"ok": True, "latency_ms": lat, "tool_call_ok": True, "context_ok": False}, NOW)
mh.record_result(s, "p", "m", 429, NOW)
r = s["p/m"]
check("success_rate is successes / tests", r["success_rate"] == 0.75 and r["tests_count"] == 4, str(r))
check("median latency", r["median_latency_ms"] == 200.0)
check("tool_call_ok and context_ok kept", r["tool_call_ok"] is True and r["context_ok"] is False)
for k in ("provider", "model", "state", "error_class", "last_test", "next_test", "success_rate", "median_latency_ms", "tool_call_ok", "context_ok", "tests_count"):
    check("record has field " + k, k in r)

# due(): untested first, then least recently tested; future ones not due
s = {}
mh.ensure(s, "a", "never1")
mh.ensure(s, "a", "never2")
mh.record_result(s, "a", "old", 503, NOW - 5 * 86400)      # failed long ago, retest passed
mh.record_result(s, "a", "recent", 503, NOW - 3 * 86400)   # failed less long ago, retest passed
mh.record_result(s, "a", "future", 503, NOW)               # retest not yet
mh.record_result(s, "a", "good", {"ok": True}, NOW - 2 * 86400)   # +24h passed
order = [r["model"] for r in mh.due(s, NOW)]
check("untested come first", order[:2] == ["never1", "never2"], str(order))
check("then working to refresh, then failed (KEEPER-4 order)", order[2:] == ["good", "old", "recent"], str(order))
check("a future next_test is not due", "future" not in order)

# summary: counts agree with the three states of the Providers page
s = {}
mh.ensure(s, "a", "u1")
mh.ensure(s, "b", "u2")
mh.record_result(s, "a", "w1", {"ok": True}, NOW)
mh.record_result(s, "b", "w2", {"ok": True}, NOW)
mh.record_result(s, "b", "w3", {"ok": True}, NOW)
mh.record_result(s, "a", "f1", 429, NOW)
mh.record_result(s, "b", "f2", 402, NOW)
sm = mh.summary(s)
check("summary counts working / failing / untested", (sm["working"], sm["failing"], sm["untested"], sm["total"]) == (3, 2, 2, 7), str(sm))
check("summary: permanent and per provider", sm["permanent"] == 1 and sm["by_provider"]["a"] == {"working": 1, "failing": 1, "untested": 1}, str(sm))
check("summary: failing by error class", sm["by_error_class"] == {"quota_429": 1, "paid_402": 1}, str(sm))
check("empty store summary", mh.summary({})["total"] == 0)
s = {}
mh.record_result(s, "b", "nk", 403, NOW)
sm = mh.summary(s)
check("needs key has its own count and is not failing", sm["needs_key"] == 1 and sm["failing"] == 0
      and sm["untested"] == 0 and sm["by_provider"]["b"]["needs_key"] == 1, str(sm))

# 'Test keys' wiring helper (T-217 calls it with the /router/check answer)
s = {}
n = mh.record_from_check(s, [{"provider": "groq", "ok": True, "model": "llama"}, {"provider": "x", "ok": False, "why": "no key"},
                             {"provider": "y", "ok": False, "why": "at its limit right now"}, {"provider": "z", "ok": False, "why": "could not reach it (HTTP 503)"},
                             {"provider": "w", "ok": False, "why": "the provider refused the key (HTTP 402)"}], NOW)
check("record_from_check records 4 of 5 (no key skipped)", n == 4 and "x/(key)" not in s, str(sorted(s)))
check("record_from_check classes", s["groq/llama"]["state"] == "working" and s["y/(key)"]["error_class"] == "quota_429"
      and s["z/(key)"]["error_class"] == "server_5xx" and s["w/(key)"]["permanent"] is True)

# the store file: temp path, round trip, default path untouched
d = tempfile.mkdtemp()
p = os.path.join(d, "sub", "model-health.json")
mh.save(p, s)
check("save/load round trip", mh.load(p) == s)
check("missing file loads as empty", mh.load(os.path.join(d, "nope.json")) == {})
_env = os.environ.pop("DREAM_HEALTH_PATH", None)   # a machine that sets the override must not fail the default-path check
real = mh.default_path()
if _env is not None:
    os.environ["DREAM_HEALTH_PATH"] = _env
expect = os.path.join(os.path.expanduser("~"), ".dream-router", "model-health.json")
check("default path is the per-machine central store (not kit data/)", os.path.normcase(real) == os.path.normcase(expect)
      and not real.endswith(os.path.join("data", "model-health.json")))

print("test_model_health: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
