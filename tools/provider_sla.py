#!/usr/bin/env python3
"""T-199: provider SLA table (error rate, latency, tokens per provider and model) and automatic benching.

Input is the router usage ledger (usage.json: {"models": {"provider/model": {...requests, errors, input, output,
optional latency_ms_total}}}). A free provider whose error rate is ABOVE the threshold (default 50%) over at least
MIN_REQUESTS requests is benched for BENCH_HOURS hours. A running bench is never extended by the same data; when it
ends the provider gets a fresh chance. Paid providers are never benched. Pure functions; the bench file is a small
json written by the caller.
"""
import json
import os
import sys
import time

THRESHOLD = 0.5
BENCH_HOURS = 6
MIN_REQUESTS = 10
PAID_PROVIDERS = {"claude-plan", "anthropic"}


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _rates(req, err):
    return round(err / req, 4) if req > 0 else None


def table(usage, perf=None):
    """One row per provider (worst error rate first), each with its per-model rows."""
    perf = perf or {}
    by = {}
    for key, m in ((usage or {}).get("models") or {}).items():
        if isinstance(m, dict):
            by.setdefault(m.get("provider") or str(key).split("/")[0], []).append((key, m))
    rows = []
    for prov, items in by.items():
        models, req, err, tok, lat_sum, lat_n = [], 0, 0, 0, 0.0, 0
        for key, m in items:
            r, e = int(_num(m.get("requests"))), int(_num(m.get("errors")))
            t = int(_num(m.get("input")) + _num(m.get("output")))
            if "latency_ms_total" in m and r:
                lat = round(_num(m["latency_ms_total"]) / r, 1)
                lat_sum += _num(m["latency_ms_total"])
                lat_n += r
            elif (perf.get(key) or {}).get("ms") is not None:
                lat = _num(perf[key]["ms"])
                lat_sum += lat * max(r, 1)
                lat_n += max(r, 1)
            else:
                lat = None
            models.append({"model": m.get("model") or str(key).split("/", 1)[-1], "requests": r, "errors": e,
                           "error_rate": _rates(r, e), "mean_latency_ms": lat, "tokens": t})
            req, err, tok = req + r, err + e, tok + t
        models.sort(key=lambda x: (x["error_rate"] is None, -(x["error_rate"] or 0), x["model"]))
        rows.append({"provider": prov, "paid": prov in PAID_PROVIDERS, "requests": req, "errors": err,
                     "error_rate": _rates(req, err), "mean_latency_ms": round(lat_sum / lat_n, 1) if lat_n else None,
                     "tokens": tok, "models": models})
    rows.sort(key=lambda r: (r["error_rate"] is None, -(r["error_rate"] or 0), r["provider"]))
    return rows


def evaluate(usage, bench, now=None, threshold=THRESHOLD, hours=BENCH_HOURS, min_requests=MIN_REQUESTS):
    """Return the new bench dict {provider: {until, rate, requests}}: expired entries dropped, running ones kept,
    new ones added for free providers above the threshold."""
    now = time.time() if now is None else now
    out = {p: dict(v) for p, v in (bench or {}).items() if isinstance(v, dict) and _num(v.get("until")) > now}
    for row in table(usage):
        if row["paid"] or row["provider"] in out or row["requests"] < min_requests:
            continue
        if row["error_rate"] is not None and row["error_rate"] > threshold:
            out[row["provider"]] = {"until": now + hours * 3600, "rate": row["error_rate"], "requests": row["requests"]}
    return out


def is_benched(bench, provider, now=None):
    now = time.time() if now is None else now
    entry = (bench or {}).get(provider)
    return isinstance(entry, dict) and _num(entry.get("until")) > now


def view(usage, bench, now=None, perf=None):
    """The table plus bench state, ready for the Models page and the Architecture Free providers box."""
    now = time.time() if now is None else now
    rows = table(usage, perf)
    for r in rows:
        b = is_benched(bench, r["provider"], now)
        r["benched"] = b
        r["benched_for_s"] = int(_num(bench[r["provider"]]["until"]) - now) if b else 0
    return rows


def load_bench(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_bench(path, bench):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(bench, fh, indent=1)
    os.replace(tmp, path)


def cli(argv=None):
    path = (argv or sys.argv[1:] or [os.path.expanduser("~/.dream-router/usage.json")])[0]
    try:
        with open(path, encoding="utf-8") as fh:
            usage = json.load(fh)
    except (OSError, ValueError):
        usage = {}
    bench = evaluate(usage, load_bench(os.path.join(os.path.dirname(path), "sla-bench.json")))
    print(json.dumps(view(usage, bench), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(cli())
