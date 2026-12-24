#!/usr/bin/env python3
"""Golden safe set of MCP calls (T-171).

  mcp_golden.py check            validate data/mcp-golden.json
  mcp_golden.py offline          replay every recipe against tests/fixtures/mcp-golden
  mcp_golden.py plan             print the live calls as JSON lines (for the relay)
  mcp_golden.py live FILE.json   judge live answers ({"G01": answer, ...}) against the expectations
Exit 0 = all good, 1 = failures (named)."""
import json
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "data" / "mcp-golden.json"
FIXTURES = ROOT / "tests" / "fixtures" / "mcp-golden"
TYPES = {"array": list, "object": dict, "string": str, "bool": bool}


def load(path=GOLDEN):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def validate(data):
    errs = []
    recipes = data.get("recipes") if isinstance(data, dict) else None
    if not isinstance(recipes, list) or not recipes:
        return ["no recipes list"]
    seen = set()
    for r in recipes:
        rid = r.get("id", "?")
        if rid in seen:
            errs.append("%s: duplicate id" % rid)
        seen.add(rid)
        for key in ("id", "recipe", "toolset", "tool", "args", "safe", "why", "expect"):
            if key not in r:
                errs.append("%s: missing %s" % (rid, key))
        if r.get("safe") != "read-only":
            errs.append("%s: safe must be read-only" % rid)
        if r.get("expect", {}).get("type") not in list(TYPES) + ["any"]:
            errs.append("%s: bad expect type" % rid)
    return errs


def judge(recipe, answer):
    exp = recipe["expect"]
    typ = exp["type"]
    if typ != "any":
        want = TYPES[typ]
        if not isinstance(answer, want) or (typ != "bool" and isinstance(answer, bool)):
            return "expected %s, got %s" % (typ, type(answer).__name__)
    if exp.get("error_free") and isinstance(answer, dict) and ("error" in answer or "Error" in answer):
        return "answer carries an error key"
    for key in exp.get("keys", []):
        if not isinstance(answer, dict) or key not in answer:
            return "missing key %s" % key
    return ""


def run(mode, data, answers):
    fails = []
    for r in data["recipes"]:
        if r["id"] not in answers:
            fails.append("%s: no answer" % r["id"])
            continue
        msg = judge(r, answers[r["id"]])
        if msg:
            fails.append("%s: %s" % (r["id"], msg))
    return fails


def main(argv):
    mode = argv[1] if len(argv) > 1 else "check"
    data = load()
    errs = validate(data)
    if mode == "check":
        pass
    elif mode == "offline" and not errs:
        answers = {}
        for p in sorted(FIXTURES.glob("G*.json")):
            f = load(p)
            answers[f["id"]] = f["answer"]
        errs = run(mode, data, answers)
    elif mode == "plan":
        for r in data["recipes"]:
            print(json.dumps({"id": r["id"], "toolset": r["toolset"], "tool": r["tool"], "args": r["args"], "placeholders": r["placeholders"]}))
        return 0
    elif mode == "live" and len(argv) > 2 and not errs:
        errs = run(mode, data, load(argv[2]))
    elif mode not in ("check", "offline", "live"):
        errs = ["unknown mode " + mode]
    elif mode == "live" and len(argv) <= 2:
        errs = ["live needs an answers file"]
    for e in errs:
        print("FAIL " + e)
    if not errs:
        print(_msg("mcp_golden.ok_recipes") % (mode, len(data["recipes"])))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
