#!/usr/bin/env python3
"""Validate the baseline contract of every open task in a plan.json.

Usage: plan_check_baseline.py [--plan PATH] [--task T-NNN]

Checks: schema, unique ids, depends_on targets and cycles, contract fields
(inputs, allowed_paths, allowed_tools, acceptance, proofs), a runnable command,
sane repo-relative allowed_paths, honest S/M/L size, lane from priority, gate,
and needs_owner on the owner-runtime tasks. Prints "N open items, 0 problems".
"""
import argparse
import json
import os
import re
import shlex
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ID_RE = re.compile(r"^T-\d+$")
ALLOWED = ("python", "python3", "node", "pytest", "bash", "sh")
OWNER_IDS = frozenset(("T-011", "T-021", "T-027", "T-044", "T-047", "T-071", "T-090", "T-104", "T-117"))
TOOLS = frozenset(("Read", "Write", "Bash", "Owner"))
LANE = {"P0": "critical", "P1": "normal", "P2": "aux", "LATER": "aux"}
SIZE_LIMIT = {"S": 5, "M": 8, "L": 12}
CONTRACT_FIELDS = ("inputs", "allowed_paths", "allowed_tools", "acceptance", "proofs")
ITEM_FIELDS = ("id", "title", "command", "status", "priority", "release", "kind", "source",
               "size", "lane", "depends_on", "gate", "needs_owner", "contract")


def runnable(command):
    if not isinstance(command, str):
        return False
    try:
        parts = shlex.split(command)
    except ValueError:
        return False
    return bool(parts) and (parts[0] in ALLOWED or os.path.basename(parts[0]).lower().replace(".exe", "") in ALLOWED)


def list_of_str(value):
    return isinstance(value, list) and bool(value) and all(isinstance(x, str) and x.strip() for x in value)


def sane_paths(paths):
    if not list_of_str(paths):
        return False
    for path in paths:
        if os.path.isabs(path) or re.match(r"^[A-Za-z]:", path) or ".." in path.replace("\\", "/").split("/"):
            return False
        if path.strip().strip("/\\") in ("", ".", "~"):
            return False
    return True


def check(data, task=None):
    errs = []
    if not isinstance(data, dict):
        return ["plan root is not an object"], 0
    if not isinstance(data.get("version"), int) or data["version"] < 1:
        errs.append("missing version")
    if not str(data.get("generated") or "").strip():
        errs.append("missing generated timestamp")
    items = data.get("items", data.get("tasks"))
    if not isinstance(items, list) or not items:
        return errs + ["plan has no open items"], 0
    ids = [it.get("id") for it in items if isinstance(it, dict)]
    if len(ids) != len(set(ids)):
        errs.append("duplicate ids")
    known = set(ids)
    for index, it in enumerate(items):
        tag = it.get("id") if isinstance(it, dict) else "item %d" % (index + 1)
        if not isinstance(it, dict):
            errs.append("%s: not an object" % tag)
            continue
        if not ID_RE.match(str(it.get("id") or "")):
            errs.append("%s: bad id" % tag)
        for key in ITEM_FIELDS:
            if key not in it or it[key] is None:
                errs.append("%s: missing %s" % (tag, key))
        if not isinstance(it.get("needs_owner"), bool):
            errs.append("%s: needs_owner must be a boolean" % tag)
            continue
        contract = it.get("contract")
        if not isinstance(contract, dict):
            errs.append("%s: contract is not an object" % tag)
            continue
        for key in CONTRACT_FIELDS:
            if not list_of_str(contract.get(key)):
                errs.append("%s: contract.%s must be a non-empty string list" % (tag, key))
        if not runnable(it.get("command")):
            errs.append("%s: command is not runnable" % tag)
        if not contract.get("acceptance") or not runnable(contract["acceptance"][0]):
            errs.append("%s: acceptance has no runnable check" % tag)
        if not contract.get("proofs") or not runnable(contract["proofs"][0]):
            errs.append("%s: proofs have no runnable check" % tag)
        if not sane_paths(contract.get("allowed_paths")):
            errs.append("%s: allowed_paths not sane" % tag)
        tools = contract.get("allowed_tools")
        if not list_of_str(tools) or not set(tools) <= TOOLS:
            errs.append("%s: allowed_tools not sane" % tag)
        if it.get("size") not in SIZE_LIMIT or contract.get("size") != it.get("size"):
            errs.append("%s: size missing or dishonest" % tag)
        elif len(contract.get("allowed_paths") or []) > SIZE_LIMIT[it["size"]]:
            errs.append("%s: %s has too many allowed_paths" % (tag, it["size"]))
        if LANE.get(str(it.get("priority") or "").upper()) != it.get("lane") or contract.get("lane") != it.get("lane"):
            errs.append("%s: lane does not match priority" % tag)
        for key in ("depends_on", "gate", "needs_owner"):
            if contract.get(key) != it.get(key):
                errs.append("%s: contract.%s differs from item" % (tag, key))
        deps = it.get("depends_on")
        if not isinstance(deps, list) or not all(isinstance(x, str) and x in known and x != it.get("id") for x in deps):
            errs.append("%s: depends_on names an unknown task" % tag)
        gate = it.get("gate")
        if not isinstance(gate, dict) or not str(gate.get("verifier") or "").strip():
            errs.append("%s: gate has no verifier" % tag)
        else:
            rounds, maximum = gate.get("rounds"), gate.get("max_rounds")
            if not isinstance(rounds, int) or not isinstance(maximum, int) or not 0 <= rounds <= maximum <= 3:
                errs.append("%s: gate rounds not sane" % tag)
        if it.get("id") in OWNER_IDS and not it.get("needs_owner"):
            errs.append("%s: owner runtime task must set needs_owner" % tag)
        if it.get("needs_owner") and "owner" not in (str(it.get("notes") or "") + " " + " ".join(contract.get("acceptance") or [])).lower():
            errs.append("%s: needs_owner without an owner step" % tag)
    for it in items:
        if not isinstance(it, dict):
            continue
        seen, stack = set(), list(it.get("depends_on") or [])
        while stack:
            current = stack.pop()
            if current == it.get("id") or current in seen:
                errs.append("%s: cycle in depends_on" % it.get("id"))
                break
            seen.add(current)
            nxt = next((x for x in items if isinstance(x, dict) and x.get("id") == current), None)
            stack.extend((nxt or {}).get("depends_on") or [])
    if task:
        if not any(isinstance(it, dict) and it.get("id") == task for it in items):
            errs.append("%s: no such task" % task)
    return errs, len(items)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", default="./plan.json")
    ap.add_argument("--task", default="")
    a = ap.parse_args(argv)
    try:
        with open(a.plan, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print("FAIL cannot read plan: %s" % e)
        print(_msg("plan_check_baseline.0_open_items_1_problems"))
        return 1
    errs, count = check(data, a.task or None)
    for e in errs:
        print("FAIL " + e)
    print(_msg("plan_check_baseline.open_items_problems") % (count, len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
