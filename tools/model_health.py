#!/usr/bin/env python3
"""Model health table (T-216): one record per provider/model in data/model-health.json. Stdlib only; never calls a model.

Record fields: provider, model, state (untested | working | failing), error_class (quota_429, paid_402, gone_404, server_5xx,
timeout, other, or "" when working), last_test, next_test, success_rate, median_latency_ms, tool_call_ok, context_ok,
tests_count, permanent, fail_streak.

Retest rules (set by record_result):
  quota_429   next_test = the provider's next reset (per_minute / daily / monthly window, default daily; PROVIDER_WINDOWS)
  paid_402    failing, permanent=true, next_test None: never retested, never in due()
  gone_404    +7 days
  server_5xx, timeout   +1 h, doubling on every consecutive failure, capped at 24 h
  other       +1 h
  success     working, +24 h

API (what T-217 calls): record_result(store, provider, model, outcome), due(store, now), summary(store), ensure(store, provider, model),
record_from_check(store, check_results) for the router's "Test keys" results, load(path) / save(path, store).
The store is a plain dict {"provider/model": record}; tests pass temp paths, the default path is only used when none is given.
"""
import json
import os
import statistics
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

STATES = ("untested", "working", "failing")
ERROR_CLASSES = ("quota_429", "paid_402", "gone_404", "server_5xx", "timeout", "other")
HOUR = 3600
DAY = 86400
BACKOFF_CAP = 24 * HOUR
# Provider windows: how a quota resets. Anything missing = daily at 00:00 UTC. Edit here, nothing else changes.
PROVIDER_WINDOWS = {
    "groq": {"reset": "per_minute"},
    "openrouter": {"reset": "daily"},
    "google": {"reset": "daily"},
    "cohere": {"reset": "monthly"},
}
DEFAULT_WINDOW = {"reset": "daily", "hour_utc": 0}
LATENCY_SAMPLES = 20


def default_path():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "model-health.json")


def key_of(provider, model):
    return "%s/%s" % (provider, model)


def load(path=None):
    try:
        with open(path or default_path(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save(path, store):
    path = path or default_path()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(store, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _new(provider, model):
    return {"provider": provider, "model": model, "state": "untested", "error_class": "", "last_test": None, "next_test": 0,
            "success_rate": 0.0, "median_latency_ms": None, "tool_call_ok": None, "context_ok": None, "tests_count": 0,
            "permanent": False, "fail_streak": 0, "successes": 0, "latencies": []}


def ensure(store, provider, model):
    """Add a model as untested (due at once) when it is not in the table yet."""
    return store.setdefault(key_of(provider, model), _new(provider, model))


def classify(outcome):
    """-> (ok, error_class, extras). outcome: True/False, an HTTP status int, a string, or a dict {ok, status, error, latency_ms,
    tool_call_ok, context_ok}."""
    extras = {}
    if isinstance(outcome, dict):
        extras = {k: outcome[k] for k in ("latency_ms", "tool_call_ok", "context_ok") if k in outcome}
        if outcome.get("ok"):
            return True, "", extras
        err = outcome.get("error") or outcome.get("status") or outcome.get("error_class")
    elif outcome is True or outcome == "success":
        return True, "", extras
    else:
        err = outcome
    s = str(err).lower() if err is not None else ""
    if s in ERROR_CLASSES:
        return False, s, extras
    if s.startswith("5") and s[:3].isdigit():
        return False, "server_5xx", extras
    return False, {"429": "quota_429", "402": "paid_402", "404": "gone_404", "timeout": "timeout", "timed out": "timeout"}.get(s, "other"), extras


def next_reset(provider, now):
    """The provider's next quota reset after `now` (epoch seconds, UTC)."""
    w = dict(DEFAULT_WINDOW, **PROVIDER_WINDOWS.get(provider, {}))
    t = datetime.fromtimestamp(now, tz=timezone.utc)
    if w["reset"] == "per_minute":
        nxt = t.replace(second=0, microsecond=0) + timedelta(minutes=1)
    elif w["reset"] == "monthly":
        first = t.replace(day=1, hour=int(w.get("hour_utc", 0)), minute=0, second=0, microsecond=0)
        nxt = (first.replace(year=first.year + 1, month=1) if first.month == 12 else first.replace(month=first.month + 1))
    else:
        nxt = t.replace(hour=int(w.get("hour_utc", 0)), minute=0, second=0, microsecond=0)
        if nxt <= t:
            nxt += timedelta(days=1)
    return nxt.timestamp()


def record_result(store, provider, model, outcome, now=None):
    """Record one test. Returns the record. Does not save (call save(path, store))."""
    now = time.time() if now is None else now
    r = ensure(store, provider, model)
    ok, err, extras = classify(outcome)
    r["tests_count"] += 1
    r["last_test"] = now
    if "latency_ms" in extras and extras["latency_ms"] is not None:
        r["latencies"] = (r.get("latencies") or [])[-(LATENCY_SAMPLES - 1):] + [float(extras["latency_ms"])]
        r["median_latency_ms"] = statistics.median(r["latencies"])
    for k in ("tool_call_ok", "context_ok"):
        if k in extras:
            r[k] = extras[k]
    if ok:
        r["successes"] = int(r.get("successes", 0)) + 1
        r.update(state="working", error_class="", fail_streak=0, permanent=False, next_test=now + DAY)
    else:
        r["state"], r["error_class"] = "failing", err
        r["fail_streak"] = int(r.get("fail_streak", 0)) + 1
        r["permanent"] = err == "paid_402"
        if err == "paid_402":
            r["next_test"] = None
        elif err == "gone_404":
            r["next_test"] = now + 7 * DAY
        elif err == "quota_429":
            r["next_test"] = next_reset(provider, now)
        elif err in ("server_5xx", "timeout"):
            r["next_test"] = now + min(HOUR * (2 ** (r["fail_streak"] - 1)), BACKOFF_CAP)
        else:
            r["next_test"] = now + HOUR
    r["success_rate"] = round(r["successes"] / r["tests_count"], 3)
    return r


def due(store, now=None):
    """Records whose next_test has passed: untested first, then the least recently tested. Permanent failures never."""
    now = time.time() if now is None else now
    rows = [r for r in store.values() if not r.get("permanent") and r.get("next_test") is not None and r["next_test"] <= now]
    rows.sort(key=lambda r: (0 if r.get("state") == "untested" else 1, r.get("last_test") or 0, r["provider"], r["model"]))
    return rows


def summary(store):
    """Counts for the console, the same three states the Providers page shows (working / failing / untested)."""
    out = {"total": len(store), "working": 0, "failing": 0, "untested": 0, "permanent": 0, "by_provider": {}, "by_error_class": {}}
    for r in store.values():
        st = r.get("state") if r.get("state") in STATES else "untested"
        out[st] += 1
        out["permanent"] += 1 if r.get("permanent") else 0
        p = out["by_provider"].setdefault(r["provider"], {"working": 0, "failing": 0, "untested": 0})
        p[st] += 1
        if st == "failing":
            out["by_error_class"][r.get("error_class") or "other"] = out["by_error_class"].get(r.get("error_class") or "other", 0) + 1
    return out


def record_from_check(store, results, now=None):
    """Feed the router's 'Test keys' answer (POST /router/check -> results[{provider, ok, model?, why?, detail?}]) into the table.
    A provider with no key is skipped; the model is the one the router picked, or '(key)' when none. Returns how many were recorded."""
    n = 0
    for x in results or []:
        if x.get("why") == "no key":
            continue
        model = x.get("model") or "(key)"
        if x.get("ok"):
            outcome = {"ok": True}
        else:
            text = " ".join(str(x.get(k, "")) for k in ("why", "detail")).lower()
            if "limit" in text or "429" in text:
                outcome = "quota_429"
            elif "402" in text or "payment" in text or "billing" in text:
                outcome = "paid_402"
            elif "404" in text:
                outcome = "gone_404"
            elif "timeout" in text or "timed out" in text:
                outcome = "timeout"
            elif "http 5" in text:
                outcome = "server_5xx"
            else:
                outcome = "other"
        record_result(store, x.get("provider", "?"), model, outcome, now)
        n += 1
    return n


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[1] if len(argv) > 1 else None
    store = load(path)
    if argv and argv[0] == "due":
        for r in due(store):
            print("%s/%s %s" % (r["provider"], r["model"], r["state"]))
        return 0
    print(json.dumps(summary(store), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
