#!/usr/bin/env python3
"""Report gate approval, rework and plan/console parity from gate results.

Usage:
  gate_stats.py --input RESULTS.json [--plan PLAN.json --roadmap ROADMAP.md] [--queue QUEUE.json]
                [--settings SETTINGS.json] [--project DIR] [--simulated]

RESULTS.json can be the state map written by tools/gate.py (task -> failure count),
a list of result records, or an object with a results/checks/history/records list.
A record uses task (or id), verdict (PASS/FAIL/BLOCKED) and optionally reworks,
fails, first_pass or an attempts list. Default gate-check model is haiku, the
kit's cheap check model; override it with gate.check_model in kit settings or
with gate_check_model (or gate.check_model) in --settings.
"""
import argparse
import json
import os
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import gate
import kit_config
import plan_parity

DEFAULT_MODEL = "haiku"
VERDICT_ALIASES = {
    "PASS": "PASS", "OK": "PASS", "APPROVED": "PASS",
    "FAIL": "FAIL", "FAILED": "FAIL", "REJECTED": "FAIL",
    "BLOCKED": "BLOCKED", "HALTED": "BLOCKED",
}


def verdict_of(value):
    return VERDICT_ALIASES.get(str(value or "").strip().upper())


def nonneg(value, default=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return default
    return value


def from_fails(fails):
    if fails <= 0:
        return "PASS", 0, True
    if fails >= gate.MAX_FAILS:
        return "BLOCKED", fails, False
    return "FAIL", fails, False


def as_record(task, value):
    if isinstance(value, dict):
        rec = dict(value)
        rec["task"] = rec.get("task") or rec.get("id") or task
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        rec = {"task": task, "fails": int(value)}
    elif isinstance(value, str):
        rec = {"task": task, "verdict": value}
    else:
        raise ValueError("result must be an object, number of failures or verdict text")
    if not rec.get("task"):
        raise ValueError("result has no task id")
    return rec


def load_results(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        raw = data
    elif isinstance(data, dict):
        for key in ("results", "checks", "history", "records"):
            if isinstance(data.get(key), list):
                raw = data[key]
                break
        else:
            raw = [as_record(k, v) for k, v in data.items() if not str(k).startswith("_")]
    else:
        raise ValueError("results file must hold an object or a list")
    return [as_record(None, item) for item in raw]


def expand(rec):
    attempts = rec.get("attempts")
    if not isinstance(attempts, list) or not attempts:
        return [rec]
    out = []
    for item in attempts:
        if isinstance(item, dict):
            out.append(as_record(rec["task"], item))
        else:
            out.append({"task": rec["task"], "verdict": item})
    return out


def one_task(task, group):
    if len(group) == 1:
        rec = group[0]
        if "reworks" in rec:
            reworks = nonneg(rec["reworks"])
        elif "fails" in rec:
            reworks = nonneg(rec["fails"])
        elif "verdict" in rec:
            fallback = {"PASS": 0, "FAIL": 1, "BLOCKED": gate.MAX_FAILS}
            reworks = fallback.get(verdict_of(rec["verdict"]), 0)
        else:
            raise ValueError("%s: no verdict, fails or reworks" % task)
        verdict = verdict_of(rec.get("verdict"))
        if verdict is None and "fails" in rec:
            verdict = from_fails(reworks)[0]
        if verdict is None:
            raise ValueError("%s: unknown verdict %r" % (task, rec.get("verdict")))
        explicit = rec.get("first_pass")
        first_pass = explicit if isinstance(explicit, bool) else (verdict == "PASS" and reworks == 0)
        return {"task": task, "verdict": verdict, "reworks": reworks, "first_pass": first_pass}

    verdicts = []
    for rec in group:
        v = verdict_of(rec.get("verdict"))
        if v is None and "fails" in rec:
            v = from_fails(nonneg(rec["fails"]))[0]
        if v is None:
            raise ValueError("%s: unknown verdict %r" % (task, rec.get("verdict")))
        verdicts.append(v)
    approved = "PASS" in verdicts
    verdict = "PASS" if approved else verdicts[-1]
    before_pass = verdicts.index("PASS")
    reworks = sum(1 for v in verdicts[:before_pass] if v != "PASS") if approved else sum(1 for v in verdicts if v != "PASS")
    return {"task": task, "verdict": verdict, "reworks": reworks, "first_pass": verdicts[0] == "PASS"}


def summarise(records):
    groups = {}
    for rec in records:
        for item in expand(rec):
            groups.setdefault(item["task"], []).append(item)
    return [one_task(task, group) for task, group in groups.items()]


def check_model(settings, project):
    if settings:
        with open(settings, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("settings file must hold an object")
        gate_cfg = data.get("gate")
        nested = gate_cfg.get("check_model") if isinstance(gate_cfg, dict) else None
        model = data.get("gate_check_model") or nested
        if isinstance(model, str) and model.strip():
            return model.strip(), "config:" + os.path.basename(settings)
    model = kit_config.get("gate.check_model", project, DEFAULT_MODEL)
    source = kit_config.source("gate.check_model", project)
    if isinstance(model, str) and model.strip():
        return model.strip(), source
    return DEFAULT_MODEL, "default"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--input", required=True, help="gate state/result JSON")
    ap.add_argument("--plan", default=os.path.join(ROOT, "plan.json"))
    ap.add_argument("--roadmap", default="", help="console source (ROADMAP.md Tasks table)")
    ap.add_argument("--queue", default="")
    ap.add_argument("--settings", default="", help="small JSON config with gate_check_model")
    ap.add_argument("--project", default=ROOT)
    ap.add_argument("--simulated", action="store_true", help="mark the input as simulated, never as measured")
    a = ap.parse_args(argv)
    try:
        tasks = summarise(load_results(a.input))
        model, model_source = check_model(a.settings, a.project)
    except (OSError, ValueError, TypeError, KeyError) as e:
        print("GATE STATS ERROR %s" % e)
        return 1

    total = len(tasks)
    first = sum(1 for t in tasks if t["first_pass"])
    reworks = sum(t["reworks"] for t in tasks)
    counts = {v: sum(1 for t in tasks if t["verdict"] == v) for v in ("PASS", "FAIL", "BLOCKED")}
    rate = "n/a" if not total else "%.1f%%" % (100.0 * first / total)
    mean = (float(reworks) / total) if total else 0.0
    maximum = max((t["reworks"] for t in tasks), default=0)
    label = "simulated" if a.simulated else "provided"

    print("GATE STATS %s data=%s" % (os.path.basename(a.input), label))
    print(_msg("gate_stats.first_pass_approval_rate") % (rate, first, total))
    print(_msg("gate_stats.mean_reworks") % mean)
    print(_msg("gate_stats.max_reworks") % maximum)
    print(_msg("gate_stats.verdicts_pass_fail_blocked") % (counts["PASS"], counts["FAIL"], counts["BLOCKED"]))
    print(_msg("gate_stats.gate_check_model") % (model, model_source))

    if not a.roadmap and not a.queue:
        print("PARITY NOT ASSESSED: pass --roadmap and/or --queue")
        return 2
    parity = ["--plan", a.plan]
    if a.roadmap:
        parity += ["--roadmap", a.roadmap]
    if a.queue:
        parity += ["--queue", a.queue]
    return plan_parity.main(parity)


if __name__ == "__main__":
    sys.exit(main())
