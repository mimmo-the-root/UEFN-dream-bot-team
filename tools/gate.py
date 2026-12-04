#!/usr/bin/env python3
"""Contracts and gate built on plan.json (see tools/plan_json.py).

Usage:
  gate.py contracts --plan PLAN.json              print one contract per task as JSON
  gate.py check --plan PLAN.json --task T-NNN --state STATE.json [--dry-run] [--cwd DIR]

A contract: id, inputs, outputs, acceptance (command), tier.
check runs the acceptance command of a finished package (only if it starts with
python/python3/node/pytest, no shell). Verdicts: PASS (exit 0), FAIL (exit 1),
BLOCKED (exit 2). A failing contract reports EXPECTED, SAW and DEAD ENDS; the
second identical result returns BLOCKED and a blocked package is never run
again: the rework history lives in the STATE json file.
--dry-run only prints the command.
A rejection prints UNIT, VERDICT, REASON, EVIDENCE and SCOPE (fix this unit only); check_batch
returns only the rejected units, and a unit BLOCKED after three failures goes back to the planner.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys

MAX_FAILS = 3
ALLOWED = ("python", "python3", "node", "pytest")
DEFAULT_TIER = "T2"


def feedback(contract, saw, dead_ends=()):
    expected = contract["acceptance"] or "no acceptance command"
    if contract.get("outputs"):
        expected += "; outputs: " + ", ".join(contract["outputs"])
    tried = "; ".join(dead_ends) if dead_ends else "none recorded"
    return "EXPECTED: %s | SAW: %s | DEAD ENDS: %s" % (expected, saw, tried)


def rework(state, task_id):
    row = state.get(task_id)
    if isinstance(row, dict):
        return {"fails": int(row.get("fails") or 0), "seen": list(row.get("seen") or [])}
    if isinstance(row, int):
        return {"fails": row, "seen": []}
    return {"fails": 0, "seen": []}


def safe_output(path):
    if not isinstance(path, str) or not path:
        return False
    if path.startswith(("/", "\\")) or os.path.isabs(path) or os.path.splitdrive(path)[0] or (len(path) > 1 and path[1] == ":"):
        return False
    return ".." not in path.replace("\\", "/").split("/")


def make_contract(item):
    return {
        "id": item["id"],
        "inputs": list(item.get("inputs") or []),
        "outputs": list(item.get("outputs") or []),
        "acceptance": item.get("command", ""),
        "tier": item.get("tier") or DEFAULT_TIER,
    }


def build_contracts(plan):
    return [make_contract(it) for it in plan.get("items", [])]


def runnable(command):
    try:
        parts = shlex.split(command, posix=(os.name != "nt"))
    except ValueError:
        return None
    parts = [p[1:-1] if len(p) > 1 and p[0] == p[-1] and p[0] in ("'", '"') else p for p in parts]
    if not parts:
        return None
    if any(re.match(r"^[A-Za-z]:", p) or p.startswith(("/", "\\")) for p in parts):
        return None
    base = os.path.basename(parts[0]).lower()
    if base.endswith(".exe"):
        base = base[:-4]
    if base in ALLOWED and not any(p.lower() in ("-c", "-e") for p in parts[1:]):
        return parts
    if parts:
        base = os.path.basename(parts[0]).lower().replace(".exe", "")
        if base in ALLOWED:
            return parts
    return None


def load_state(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(path, state):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(state, f, indent=2, sort_keys=True)
        f.write("\n")


def reject_fields(contract, verdict, reason, detail=""):
    """The five fields of a rejection: one unit, never the batch it came in."""
    unit = contract["id"]
    scope = "fix %s only" % unit
    if verdict == "BLOCKED":
        scope += "; do not resend accepted units; plan problem, back to the planner"
    return {"UNIT": unit, "VERDICT": verdict, "REASON": reason,
            "EVIDENCE": detail or feedback(contract, reason), "SCOPE": scope}


def format_reject(fields):
    return "\n".join("%s: %s" % (k, fields[k]) for k in ("UNIT", "VERDICT", "REASON", "EVIDENCE", "SCOPE"))


def check_batch(contracts, state_path, dry_run=False, cwd=None, timeout=120):
    """Gate every unit; return only the rejected ones (FAIL/BLOCKED), as five-field dicts.
    Accepted units are never in the answer. A unit BLOCKED after MAX_FAILS is a plan problem."""
    rejected = []
    for c in contracts:
        verdict, detail = gate(c, state_path, dry_run, cwd, timeout)
        if verdict in ("FAIL", "BLOCKED"):
            reason = detail.split(" | SAW: ", 1)[-1].split(" | DEAD ENDS", 1)[0]
            rejected.append(reject_fields(c, verdict, reason, detail))
    return rejected


def gate(contract, state_path, dry_run=False, cwd=None, timeout=120):
    """Return (verdict, detail). Updates the state file unless dry_run."""
    state = load_state(state_path)
    row = rework(state, contract["id"])
    if row["fails"] >= MAX_FAILS:
        return "BLOCKED", feedback(contract, "already %d failures, no more reworks" % row["fails"], row["seen"])
    parts = runnable(contract["acceptance"])
    if dry_run:
        return "DRY-RUN", contract["acceptance"] + ("" if parts else "  (would NOT run: not an allowed command)")
    reason = None
    unsafe = [o for o in contract["outputs"] if not safe_output(o)]
    if unsafe:
        reason = "unsafe output paths: " + ", ".join(unsafe)
    elif parts is None:
        reason = "acceptance not runnable (must start with python/python3/node/pytest)"
    else:
        try:
            r = subprocess.run(parts, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                               encoding="utf-8", errors="replace")
            if r.returncode != 0:
                reason = "acceptance exit %d" % r.returncode
        except (OSError, subprocess.TimeoutExpired) as e:
            reason = "acceptance error: %s" % e
    if reason is None:
        missing = [o for o in contract["outputs"] if not os.path.exists(os.path.join(cwd or ".", o))]
        if missing:
            reason = "missing outputs: " + ", ".join(missing)
    if reason is None:
        return "PASS", "acceptance ok"
    same = reason in row["seen"]
    dead = row["seen"][:]
    row["fails"] += 1
    row["seen"].append(reason)
    state[contract["id"]] = row
    save_state(state_path, state)
    detail = feedback(contract, reason, dead)
    suffix = " (failure %d of %d%s)" % (row["fails"], MAX_FAILS, ", repeated" if same else "")
    if same or row["fails"] >= MAX_FAILS:
        return "BLOCKED", detail + suffix
    return "FAIL", detail + suffix


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=["contracts", "check"])
    ap.add_argument("--plan", required=True)
    ap.add_argument("--task")
    ap.add_argument("--state")
    ap.add_argument("--cwd")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    with open(a.plan, "r", encoding="utf-8") as f:
        contracts = build_contracts(json.load(f))
    if a.mode == "contracts":
        print(json.dumps(contracts, indent=2, ensure_ascii=False))
        return 0
    if not a.task or not a.state:
        ap.error("check needs --task and --state")
    match = [c for c in contracts if c["id"] == a.task]
    if not match:
        print("FAIL no contract for " + a.task)
        return 1
    verdict, detail = gate(match[0], a.state, a.dry_run, a.cwd)
    print("%s %s %s" % (verdict, a.task, detail))
    if verdict in ("FAIL", "BLOCKED"):
        reason = detail.split(" | SAW: ", 1)[-1].split(" | DEAD ENDS", 1)[0]
        print(format_reject(reject_fields(match[0], verdict, reason, detail)))
    return {"PASS": 0, "DRY-RUN": 0, "FAIL": 1, "BLOCKED": 2}[verdict]


if __name__ == "__main__":
    sys.exit(main())
