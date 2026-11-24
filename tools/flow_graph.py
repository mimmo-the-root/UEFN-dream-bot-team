#!/usr/bin/env python3
"""Deterministic plan-first flow graph: fixed arrows, frozen PASS hashes, narrow reruns."""
import hashlib

NODES = (
    "intent-gate",
    "coder",
    "intent-reviewer",
    "compliance-reviewer",
    "planner-docs",
)

EDGES = (
    ("intent-gate", "coder", "approved task row and contract give the coder a bounded job"),
    ("coder", "intent-reviewer", "code plus read-back evidence must match the accepted intent"),
    ("intent-reviewer", "compliance-reviewer", "intent PASS freezes the artifact hash, so compliance checks the same work"),
    ("intent-reviewer", "coder", "intent FAIL sends only the coder back with expected, saw and dead ends"),
    ("compliance-reviewer", "planner-docs", "compliance PASS freezes the artifact hash, so only planner-docs may close the task"),
    ("compliance-reviewer", "coder", "compliance FAIL sends only the coder back, never reopens passed reviewers"),
    ("planner-docs", "intent-gate", "a closed task opens the next task row, not the same work again"),
)


def arrows():
    return EDGES


def digest(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def freeze_pass(state, node, artifacts):
    if node not in NODES:
        raise ValueError("unknown node: " + node)
    row = state.get(node) or {}
    frozen = dict(artifacts)
    if row.get("verdict") == "PASS":
        if row.get("artifacts") != frozen:
            raise ValueError("PASSed %s artifact hash is read-only" % node)
        return state
    out = dict(state)
    out[node] = {"verdict": "PASS", "artifacts": frozen}
    return out


def record_fail(state, node, reason):
    if node not in NODES:
        raise ValueError("unknown node: " + node)
    row = state.get(node) or {}
    out = dict(state)
    out[node] = {"verdict": "FAIL", "reason": reason, "artifacts": dict(row.get("artifacts") or {})}
    return out


def rerun_nodes(state, failing):
    if failing not in NODES:
        raise ValueError("unknown node: " + failing)
    row = state.get(failing) or {}
    return [] if row.get("verdict") == "PASS" else [failing]


def downstream(node):
    if node not in NODES:
        raise ValueError("unknown node: " + node)
    i = NODES.index(node)
    return NODES[i + 1:]
