#!/usr/bin/env python3
"""Build plan.json from docs/ROADMAP.md (read-only) and gate it.

Usage:
  plan_json.py build [--roadmap PATH] [--out PATH]   write plan.json
  plan_json.py check [--roadmap PATH]                exit 1 if an open item lacks id/command/status

Row format: | ID | Feature | Status | Acceptance | Priority | Release | Kind | Source |
An item is open when its status does not start with "Done".
Command: the first `backticked` test command in the acceptance (python/pytest/bash/node/sh),
otherwise a runnable baseline-contract check for that task.

Every open item also carries the baseline contract (inputs, allowed_paths, allowed_tools,
acceptance, proofs), a size S/M/L, a lane, depends_on, a gate and needs_owner.
"""
import argparse
import datetime
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ID_RE = re.compile(r"^T-\d+$")
CMD_RE = re.compile(r"`((?:python3?|pytest|bash|sh|node)\b[^`]*)`")
OWNER_IDS = frozenset(("T-011", "T-021", "T-027", "T-044", "T-047", "T-071", "T-090", "T-104", "T-117"))
OWNER_WORDS = re.compile(r"\b(?:owner|publish\.cmd|push|delete|money|login|keys?\.env|paid|approve)\b", re.I)
CONTRACT_CMD = "python tools/plan_check_baseline.py --plan plan.json --task %s"
PARITY_CMD = "python tests/test_plan_parity.py"
PATHS = ("tools/", "tests/", "docs/", "plan.json")


def default_roadmap():
    return os.path.join(ROOT, "docs", "ROADMAP.md")


def parse_rows(text):
    """Return a list of dicts for every table row whose first cell looks like T-NNN."""
    rows = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or not ID_RE.match(cells[0]) or len(cells) < 4:
            continue
        # fixed: ID, Feature, Status, then Acceptance (may contain '|'), then 4 trailing columns
        tail = cells[-4:] if len(cells) >= 8 else []
        acc_cells = cells[3:-4] if len(cells) >= 8 else cells[3:]
        rows.append({
            "id": cells[0],
            "title": cells[1],
            "status": cells[2],
            "acceptance": " | ".join(acc_cells).strip(),
            "priority": tail[0] if tail else "",
            "release": tail[1] if tail else "",
            "kind": tail[2] if tail else "",
            "source": tail[3] if tail else "",
        })
    return rows


def is_open(row):
    return not row["status"].lower().startswith("done")


def size_for(text):
    n = len(text)
    return "S" if n < 160 else "M" if n < 360 else "L"


def lane_for(priority):
    return {"P0": "critical", "P1": "normal"}.get(str(priority).upper(), "aux")


def owner_for(row):
    return row["id"] in OWNER_IDS or bool(OWNER_WORDS.search(row["title"] + " " + row["acceptance"]))


def depends_for(row, ids):
    refs = re.findall(r"\bT-\d+\b", row["title"] + " " + row["acceptance"])
    return sorted({r for r in refs if r != row["id"] and r in ids})


def enrich(row, ids):
    task_id = row["id"]
    acc = row["acceptance"]
    needs_owner = owner_for(row)
    check = CONTRACT_CMD % task_id
    command = CMD_RE.search(acc)
    command = command.group(1).strip() if command else check
    size = size_for(row["title"] + " " + acc)
    lane = lane_for(row["priority"])
    depends_on = depends_for(row, ids)
    gate = {"verifier": "independent-gate-090", "rounds": 0, "max_rounds": 3}
    contract = {
        "inputs": ["plan.json", "docs/PLAN-PARITY.md"],
        "allowed_paths": list(PATHS),
        "allowed_tools": ["Read", "Bash"] + ([] if needs_owner else ["Write"]) + (["Owner"] if needs_owner else []),
        "acceptance": [check, "Acceptance: " + acc],
        "proofs": [check, PARITY_CMD],
        "size": size,
        "lane": lane,
        "depends_on": list(depends_on),
        "gate": dict(gate),
        "needs_owner": needs_owner,
    }
    return {
        "id": task_id,
        "title": row["title"],
        "command": command,
        "acceptance_text": acc,
        "status": row["status"],
        "priority": row["priority"],
        "release": row["release"],
        "kind": row["kind"],
        "source": row["source"],
        "size": size,
        "lane": lane,
        "depends_on": depends_on,
        "gate": gate,
        "needs_owner": needs_owner,
        "contract": contract,
        "notes": ("owner runtime step: " + acc) if needs_owner else "",
    }


def build_plan(text):
    rows = [r for r in parse_rows(text) if is_open(r)]
    ids = {r["id"] for r in rows}
    items = [enrich(r, ids) for r in rows]
    return {
        "version": 1,
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "source": "docs/ROADMAP.md",
        "count": len(items),
        "items": items,
    }


def check_plan(plan):
    errs = []
    for i, it in enumerate(plan["items"]):
        for key in ("id", "command", "acceptance_text", "status"):
            if not str(it.get(key, "")).strip():
                errs.append("item %d (%s): missing %s" % (i, it.get("id") or "?", key))
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=["build", "check"])
    ap.add_argument("--roadmap", default=default_roadmap())
    ap.add_argument("--out", default=os.path.join(ROOT, "plan.json"))
    a = ap.parse_args(argv)
    with open(a.roadmap, "r", encoding="utf-8", newline="") as f:
        plan = build_plan(f.read())
    errs = check_plan(plan)
    if a.mode == "check":
        for e in errs:
            print("FAIL " + e)
        print("%d open items, %d problems" % (plan["count"], len(errs)))
        return 1 if errs else 0
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote %s (%d open items)" % (a.out, plan["count"]))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
