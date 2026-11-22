#!/usr/bin/env python3
"""Race with an oracle (T-037).

Run the same small package on 2+ models in parallel (injected callables), run the
acceptance test as the oracle on each answer, and the first answer that passes
wins. Records the winner, its latency and which models lost (and why).

Pure module: no network by default. Models are callables ``model(package) -> output``;
the oracle is ``oracle(output) -> bool``. A clock can be injected for tests.

Integration: dream_router.py can enable ``race_oracle`` (default off) to race the
top candidate models for an eligible small package, then record winner/latency/
acceptance vs a single run in race_oracle.json telemetry. Telemetry is local and
standard library only.
"""

import concurrent.futures as cf
import json
import os
import time
from typing import Callable, Dict, Optional

FILE = "race_oracle.json"


def race(package, models: Dict[str, Callable], oracle: Callable, clock: Callable[[], float] = time.monotonic,
         timeout: Optional[float] = None) -> dict:
    """Race ``models`` on ``package``. Returns a dict:

    ok       True if some model passed the oracle
    winner   name of the first passing model, or None
    output   winner's output, or None
    latency  seconds from start until the winner passed (or until all failed)
    losers   {name: "failed_oracle" | "error: <exc>" | "not_finished"}
    results  {name: {"ok": bool, "latency": seconds|None, "error": str|None}}
    """
    if not models:
        raise ValueError("race needs at least one model")
    start = clock()
    pool = cf.ThreadPoolExecutor(max_workers=len(models))

    def run(name):
        t0 = clock()
        out = models[name](package)
        return out, bool(oracle(out)), clock() - t0

    futs = {pool.submit(run, n): n for n in models}
    losers, results, winner, output, latency = {}, {}, None, None, None
    try:
        for f in cf.as_completed(futs, timeout=timeout):
            name = futs[f]
            try:
                out, passed, model_latency = f.result()
            except Exception as e:  # a crashing model just loses
                msg = "error: %s" % e
                losers[name] = msg
                results[name] = {"ok": False, "latency": None, "error": msg}
                continue
            results[name] = {"ok": bool(passed), "latency": model_latency, "error": None}
            if passed and winner is None:
                winner, output, latency = name, out, clock() - start
            elif not passed:
                losers[name] = "failed_oracle"
    except cf.TimeoutError:
        pass
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    for n in models:
        if n not in results:
            losers[n] = "not_finished"
            results[n] = {"ok": False, "latency": None, "error": "not_finished"}
        elif n != winner and n not in losers:
            losers[n] = "winner_waited"
    if latency is None:
        latency = clock() - start
    return {"ok": winner is not None, "winner": winner, "output": output,
            "latency": latency, "losers": losers, "results": results}


def home():
    return os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")


def _path(path=None):
    return path or os.path.join(home(), FILE)


def load(path=None):
    try:
        with open(_path(path), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save(state, path=None):
    p = _path(path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(state, f, indent=1, sort_keys=True)
    os.replace(tmp, p)


def record_result(state, package_type, single, raced, now=None):
    """Record one race vs single-run comparison.

    single/raced: {"ok": bool, "latency": seconds|None, "model": str}
    """
    t = state.setdefault("types", {}).setdefault(package_type or "default", {"n": 0, "single_ok": 0, "race_ok": 0, "single_latency": 0.0, "race_latency": 0.0})
    t["n"] = int(t.get("n", 0)) + 1
    t["single_ok"] = int(t.get("single_ok", 0)) + (1 if single.get("ok") else 0)
    t["race_ok"] = int(t.get("race_ok", 0)) + (1 if raced.get("ok") else 0)
    if single.get("latency") is not None:
        t["single_latency"] = float(t.get("single_latency", 0.0)) + float(single["latency"])
    if raced.get("latency") is not None:
        t["race_latency"] = float(t.get("race_latency", 0.0)) + float(raced["latency"])
    ts = now if now is not None else time.time()
    if isinstance(ts, str):
        at = ts
    else:
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
    event = {"at": at, "package_type": package_type or "default", "single": single, "race": raced}
    state.setdefault("events", []).append(event)
    state["events"] = state["events"][-200:]
    return event


def report(state):
    out = {}
    for k, t in sorted((state.get("types") or {}).items()):
        n = int(t.get("n", 0))
        single_rate = (100.0 * int(t.get("single_ok", 0)) / n) if n else 0.0
        race_rate = (100.0 * int(t.get("race_ok", 0)) / n) if n else 0.0
        single_avg = (float(t.get("single_latency", 0.0)) / n) if n else 0.0
        race_avg = (float(t.get("race_latency", 0.0)) / n) if n else 0.0
        out[k] = {"n": n,
                  "single_accept_pct": round(single_rate, 1),
                  "race_accept_pct": round(race_rate, 1),
                  "accept_gain_pct": round(race_rate - single_rate, 1),
                  "single_latency_s": round(single_avg, 4),
                  "race_latency_s": round(race_avg, 4),
                  "latency_gain_s": round(single_avg - race_avg, 4)}
    return out


def gain_from_simulated(rows):
    """Compute gain report from simulated rows.

    Each row: {"package_type","single":{"ok","latency","model"},"race":{"ok","latency","model"}}
    """
    st = {}
    for row in rows:
        record_result(st, row.get("package_type", "default"), row["single"], row["race"], now=row.get("at"))
    return report(st)
