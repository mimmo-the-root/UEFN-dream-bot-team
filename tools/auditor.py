#!/usr/bin/env python3
"""Auditor prototype: approve or reject a replan (a new QUEUE.json) against plan.json.

Usage: auditor.py --plan plan.json --queue QUEUE.json [--result RESULT.json]

Rejects when the replan: drops an open plan item (neither queued nor excluded as owner-only),
queues an owner-only task, or exceeds 3 parallel (max_parallel or any wave larger than 3).
Writes a result JSON {"approved": bool, "reasons": [...]}; exit 0 approved, 1 rejected.

T-195: auditor.py --verify SPEC.json runs the independent verifier (see BRIEF): prints exactly
'REJECT: reason + evidence' or 'ACCEPT: <criterion> - <evidence>' per criterion; exit 0/1.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pm_queue import MAX_PARALLEL, is_owner_only  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def reject_fields(reason):
    """Five fields per rejected unit; the unit is the item id in the reason, else the queue."""
    m = re.search(r"([A-Z]+-[0-9]+)", reason)
    unit = m.group(1) if m else "QUEUE"
    return {"UNIT": unit, "VERDICT": "REJECTED", "REASON": reason,
            "EVIDENCE": "auditor rule on plan.json vs QUEUE.json: " + reason,
            "SCOPE": "fix %s only" % unit}


def audit(plan, queue):
    reasons = []
    items = {it["id"]: it for it in plan.get("items", [])}
    entries = queue.get("queue", [])
    queued = [e.get("id") for e in entries]
    for pid, it in items.items():
        if pid not in queued and not is_owner_only(it):
            reasons.append("drops open item %s" % pid)
    for e in entries:
        it = items.get(e.get("id"), {"id": e.get("id"), "title": ""})
        if is_owner_only(it):
            reasons.append("queues owner-only task %s" % e.get("id"))
    if int(queue.get("max_parallel", 0) or 0) > MAX_PARALLEL:
        reasons.append("max_parallel %s exceeds %d" % (queue.get("max_parallel"), MAX_PARALLEL))
    waves = {}
    for e in entries:
        waves.setdefault(e.get("wave"), []).append(e.get("id"))
    for w, ids in sorted(waves.items(), key=lambda kv: str(kv[0])):
        if w is not None and len(ids) > MAX_PARALLEL:
            reasons.append("wave %s has %d parallel packages (max %d)" % (w, len(ids), MAX_PARALLEL))
    return {"approved": not reasons, "reasons": reasons or ["ok"], "rejects": [reject_fields(r) for r in reasons]}


BRIEF = (
    "Independent verifier brief (fresh context, rejection-first): find reasons to REJECT. "
    "Every Done-when line needs quoted evidence. Check whether a test was deleted, skipped or weakened. "
    "Name one edge case and try it. Answer exactly 'REJECT: reason + evidence' "
    "or 'ACCEPT: <criterion>' one line per criterion."
)

_SKIP = re.compile(r"(@unittest\.skip|@pytest\.mark\.(skip|xfail)|\bskipTest\(|\bpytest\.skip\(|\bxfail\b)")
_ASSERT_TRUE = re.compile(r"^\+\s*(assert\s+(True|1)\s*$|check\([^,]*,\s*True\))")


def weakened_tests(diff):
    """Return [(kind, quoted line)] for deleted test files, skipped tests, removed or weakened assertions."""
    found = []
    lines = (diff or "").splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("deleted file mode") and any("tests/" in x and "test_" in x for x in lines[max(0, i - 2):i + 1]):
            found.append(("deleted test file", lines[i - 1] if i else ln))
        elif ln.startswith("+") and not ln.startswith("+++") and _SKIP.search(ln):
            found.append(("skipped test", ln))
        elif ln.startswith("-") and not ln.startswith("---") and re.search(r"\bdef test_|\bassert\b|\bcheck\(", ln):
            nxt = [x for x in lines[i + 1:i + 4] if x.startswith("+") and not x.startswith("+++")]
            if any(_ASSERT_TRUE.match(x) for x in nxt):
                found.append(("weakened assertion", ln + " -> " + next(x for x in nxt if _ASSERT_TRUE.match(x))))
            elif re.search(r"\bdef test_", ln):
                found.append(("deleted test", ln))
    return found


def verify(spec):
    """Rejection-first verdict for a finished task. spec: criteria, evidence{criterion: quote}, edge_case{case,result}, diff.
    Returns the answer text: one 'REJECT: reason + evidence' line, or 'ACCEPT: ...' one line per criterion."""
    criteria = spec.get("criteria") or []
    evidence = spec.get("evidence") or {}
    if not criteria:
        return False, "REJECT: no Done-when criteria given; evidence: criteria list is empty"
    missing = [c for c in criteria if not str(evidence.get(c, "")).strip()]
    if missing:
        return False, "REJECT: no quoted evidence for criterion '%s'; evidence: none given" % missing[0]
    weak = weakened_tests(spec.get("diff", ""))
    if weak:
        kind, quote = weak[0]
        return False, "REJECT: %s; evidence: %s" % (kind, quote.strip())
    edge = spec.get("edge_case") or {}
    if not (str(edge.get("case", "")).strip() and str(edge.get("result", "")).strip()):
        return False, "REJECT: no edge case named and tried; evidence: edge_case missing"
    return True, "\n".join("ACCEPT: %s - %s" % (c, str(evidence[c]).strip()) for c in criteria)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", default=os.path.join(ROOT, "plan.json"))
    ap.add_argument("--queue", default=os.path.join(ROOT, "QUEUE.json"))
    ap.add_argument("--result", default=os.path.join(ROOT, "AUDIT-RESULT.json"))
    ap.add_argument("--verify", help="JSON spec file: run the independent verifier instead of the replan audit")
    a = ap.parse_args(argv)
    if a.verify:
        with open(a.verify, "r", encoding="utf-8") as f:
            ok, text = verify(json.load(f))
        print(text)
        return 0 if ok else 1
    with open(a.plan, "r", encoding="utf-8") as f:
        plan = json.load(f)
    with open(a.queue, "r", encoding="utf-8") as f:
        queue = json.load(f)
    res = audit(plan, queue)
    with open(a.result, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=2)
        f.write("\n")
    print("%s: %s" % ("APPROVED" if res["approved"] else "REJECTED", "; ".join(res["reasons"])))
    for r in res["rejects"]:
        print("UNIT: %(UNIT)s | VERDICT: %(VERDICT)s | REASON: %(REASON)s | EVIDENCE: %(EVIDENCE)s | SCOPE: %(SCOPE)s" % r)
    return 0 if res["approved"] else 1


if __name__ == "__main__":
    sys.exit(main())
