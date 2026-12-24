#!/usr/bin/env python3
"""Prove that the console source, plan.json and the queue show the same task IDs.

Usage:
  plan_parity.py --plan PATH --roadmap PATH [--queue PATH]

The console reads the ROADMAP.md Tasks table (open rows); the queue is built
from plan.json by pm_queue.py. Owner-only tasks stay in the queue's "excluded"
list, so both sides hold every open task id.
"""
import argparse
import json
import os
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_json
import pm_queue

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_plan(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("plan.json has no items list")
    return data


def plan_ids(plan):
    return [str(it["id"]) for it in plan["items"] if it.get("id")]


def console_ids(roadmap_path):
    with open(roadmap_path, "r", encoding="utf-8", newline="") as f:
        return [r["id"] for r in plan_json.parse_rows(f.read()) if plan_json.is_open(r)]


def queue_ids(queue_path=None, plan=None):
    if queue_path:
        with open(queue_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = pm_queue.build_queue(plan)
    return [str(e["id"]) for key in ("queue", "excluded") for e in data.get(key, []) if e.get("id")]


def diff(ids, expected):
    return sorted(set(ids) - set(expected))


def compare(plan, source_ids, q_ids):
    p_ids = plan_ids(plan)
    errs = ["plan item %d: %s" % (n, e) for n, e in enumerate(plan_json.check_plan(plan), 1)]
    for name, ids in (("console", source_ids), ("queue", q_ids)):
        errs += ["%s-only: %s" % (name, ", ".join(diff(ids, p_ids)))] if diff(ids, p_ids) else []
        errs += ["plan-only (not in %s): %s" % (name, ", ".join(diff(p_ids, ids)))] if diff(p_ids, ids) else []
        if len(ids) != len(set(ids)):
            errs.append("%s has duplicate ids" % name)
    return errs, p_ids


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", default=os.path.join(ROOT, "plan.json"))
    ap.add_argument("--roadmap", default="", help="console source (ROADMAP.md Tasks table)")
    ap.add_argument("--queue", default="", help="optional QUEUE.json; derived from plan.json when omitted")
    a = ap.parse_args(argv)
    if not a.roadmap and not a.queue:
        ap.error("needs --roadmap and/or --queue")
    try:
        plan = load_plan(a.plan)
        source = console_ids(a.roadmap) if a.roadmap else plan_ids(plan)
        q_ids = queue_ids(a.queue or None, plan)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("PARITY ERROR %s" % e)
        return 1
    errs, p_ids = compare(plan, source, q_ids)
    print(_msg("plan_parity.plan_console_queue") % (len(p_ids), len(source), len(q_ids)))
    if errs:
        for e in errs:
            print("FAIL " + e)
        print("PARITY FAIL")
        return 1
    print("PARITY OK: console, plan.json and queue show the same %d task ids" % len(p_ids))
    return 0


if __name__ == "__main__":
    sys.exit(main())
