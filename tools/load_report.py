#!/usr/bin/env python3
"""T-033: report router load per provider - counts, error rate, tokens and top-3 share.

Reads the ledger files dream_router.py already writes; no network, no keys, no provider calls.
Pass --simulated when the input is a hand-made fixture so the output never claims it was measured.
"""
import argparse
import json
import os
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402


def _read(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return default
    return data if isinstance(data, dict) else default


def _count(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return 0
    return n if n > 0 else 0


def models_from_usage(usage):
    rows = []
    for key, m in (usage or {}).get("models", {}).items():
        if not isinstance(m, dict):
            continue
        provider = str(m.get("provider") or str(key).split("/")[0] or "unknown")
        rows.append({"provider": provider, "model": str(m.get("model") or str(key).split("/", 1)[-1]),
                     "requests": _count(m.get("requests")), "errors": _count(m.get("errors")),
                     "input": _count(m.get("input")), "output": _count(m.get("output"))})
    return rows


def models_from_usage72(usage72):
    rows = []
    for key, e in (usage72 or {}).items():
        if not isinstance(e, dict):
            continue
        provider = str(e.get("provider") or str(key).split("/")[0] or "unknown")
        tin = tout = req = err = 0
        for v in (e.get("hours") or {}).values():
            if not isinstance(v, (list, tuple)):
                continue
            tin += _count(v[0] if len(v) > 0 else 0)
            tout += _count(v[1] if len(v) > 1 else 0)
            req += _count(v[2] if len(v) > 2 else 0)
            err += _count(v[3] if len(v) > 3 else 0)
        rows.append({"provider": provider, "model": str(e.get("model") or str(key).split("/", 1)[-1]),
                     "requests": req, "errors": err, "input": tin, "output": tout})
    return rows


def summarise(models):
    by = {}
    for m in models:
        r = by.setdefault(m["provider"], {"provider": m["provider"], "models": 0, "requests": 0,
                                          "errors": 0, "input_tokens": 0, "output_tokens": 0, "tokens": 0})
        r["models"] += 1
        r["requests"] += m["requests"]
        r["errors"] += m["errors"]
        r["input_tokens"] += m["input"]
        r["output_tokens"] += m["output"]
        r["tokens"] += m["input"] + m["output"]
    rows = sorted(by.values(), key=lambda r: (-r["requests"], -r["tokens"], r["provider"]))
    total_req = sum(r["requests"] for r in rows)
    total_err = sum(r["errors"] for r in rows)
    total_tok = sum(r["tokens"] for r in rows)
    for r in rows:
        r["error_rate_percent"] = round(100.0 * r["errors"] / r["requests"], 1) if r["requests"] else None
        r["request_share_percent"] = round(100.0 * r["requests"] / total_req, 1) if total_req else None
        r["token_share_percent"] = round(100.0 * r["tokens"] / total_tok, 1) if total_tok else None
    top = rows[:3]
    top_req = sum(r["requests"] for r in top)
    top_tok = sum(r["tokens"] for r in top)
    return {
        "providers": rows,
        "totals": {"providers": len(rows), "models": sum(r["models"] for r in rows),
                   "requests": total_req, "errors": total_err,
                   "error_rate_percent": round(100.0 * total_err / total_req, 1) if total_req else None,
                   "tokens": total_tok},
        "top3": {"providers": [r["provider"] for r in top],
                 "request_share_percent": round(100.0 * top_req / total_req, 1) if total_req else None,
                 "token_share_percent": round(100.0 * top_tok / total_tok, 1) if total_tok else None},
    }


def _pct(value):
    return "n/a" if value is None else "%.1f%%" % value


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--input", default="", help="usage.json ledger (or a fixture with the same shape)")
    ap.add_argument("--usage-72h", default="", help="router usage-72h.json; reports that window instead of the month")
    ap.add_argument("--simulated", action="store_true", help="mark the input as simulated, never as measured")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    a = ap.parse_args(argv)
    if not a.input and not a.usage_72h:
        ap.error("give --input or --usage-72h")
    if a.usage_72h:
        models = models_from_usage72(_read(a.usage_72h, {}))
        source, window = os.path.basename(a.usage_72h), "72h"
    else:
        models = models_from_usage(_read(a.input, {}))
        source, window = os.path.basename(a.input), "month"
    report = summarise(models)
    report["data"] = "simulated" if a.simulated else "provided"
    report["source"] = source
    report["window"] = window
    report["note"] = ("Simulated fixture, not measured." if a.simulated else
                      "Numbers are only as real as the provided ledger file.")
    report["probe"] = "No live provider calls; no keys read or printed."
    if a.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    t = report["top3"]
    print("LOAD REPORT data=%s source=%s window=%s" % (report["data"], source, window))
    print("top3=%s" % (", ".join(t["providers"]) if t["providers"] else "none"))
    print(_msg("load_report.top3_share_requests_tokens") % (_pct(t["request_share_percent"]), _pct(t["token_share_percent"])))
    print("%-18s %7s %9s %7s %11s %12s %9s %9s" %
          ("provider", "models", "requests", "errors", "error_rate", "tokens", "load_share", "token_share"))
    for r in report["providers"]:
        print("%-18s %7d %9d %7d %11s %12d %9s %9s" %
              (r["provider"], r["models"], r["requests"], r["errors"], _pct(r["error_rate_percent"]),
               r["tokens"], _pct(r["request_share_percent"]), _pct(r["token_share_percent"])))
    w = report["totals"]
    print(_msg("load_report.total_providers_models_requests_errors") %
          (w["providers"], w["models"], w["requests"], w["errors"], _pct(w["error_rate_percent"]), w["tokens"]))
    print(report["note"])
    print(report["probe"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
