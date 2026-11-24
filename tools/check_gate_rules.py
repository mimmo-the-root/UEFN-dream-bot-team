#!/usr/bin/env python3
"""Fail when the pinned gate rules in gate.py changed without a new dated decision.

Usage:
  python tools/check_gate_rules.py [--gate PATH] [--decisions PATH]

The newest dated line in docs/DECISIONS.md pins MAX_FAILS and ALLOWED. The check also
re-runs the safety rules (no python -c, no node -e, no drive-letter paths, no unsafe
outputs) against the gate.py under test, so a silent loosening cannot pass.
"""
import argparse
import importlib.util
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def load_gate(path):
    spec = importlib.util.spec_from_file_location("gate_rules_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pins(text):
    """Return (max_fails, allowed tuple, date) from the newest dated decision line."""
    found = []
    for line in text.splitlines():
        date = re.search(r"\d{4}-\d{2}-\d{2}", line)
        if not date:
            continue
        fails = re.search(r"MAX_FAILS\s*=\s*(\d+)", line)
        allowed = re.search(r"ALLOWED\s*=\s*\(([^)]*)\)", line)
        if fails:
            names = tuple(x.strip() for x in allowed.group(1).split(",") if x.strip()) if allowed else ()
            found.append((date.group(0), int(fails.group(1)), names))
    if not found:
        return None, None, None
    date, fails, allowed = max(found)
    return fails, allowed, date


def check(gate, text):
    """Return a list of failure messages (empty means the rules are pinned and safe)."""
    errs = []
    pinned_fails, pinned_allowed, date = pins(text)
    if pinned_fails is None:
        return ["docs/DECISIONS.md has no dated line pinning MAX_FAILS and ALLOWED"]
    if getattr(gate, "MAX_FAILS", None) != pinned_fails:
        errs.append("gate.py MAX_FAILS=%s but the dated decision of %s pins %d: add a new dated line in docs/DECISIONS.md"
                    % (getattr(gate, "MAX_FAILS", "?"), date, pinned_fails))
    actual_allowed = tuple(getattr(gate, "ALLOWED", ()))
    if sorted(actual_allowed) != sorted(pinned_allowed):
        errs.append("gate.py ALLOWED=%s but the dated decision of %s pins %s: add a new dated line in docs/DECISIONS.md"
                    % (list(actual_allowed), date, list(pinned_allowed)))
    rules = [
        ("python -c", lambda: gate.runnable('python -c "print(1)"') is None),
        ("node -e", lambda: gate.runnable('node -e "1"') is None),
        ("drive-letter path", lambda: gate.runnable(r"C:\Python314\python.exe tests/x.py") is None),
        ("absolute output", lambda: not gate.safe_output(r"C:\out.txt")),
        ("parent output", lambda: not gate.safe_output("../out.txt")),
        ("relative output", lambda: gate.safe_output("out.txt")),
    ]
    for name, rule in rules:
        try:
            ok = rule()
        except Exception as e:
            ok = False
        if not ok:
            errs.append("gate.py no longer enforces the pinned rule: %s" % name)
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gate", default=os.path.join(ROOT, "tools", "gate.py"))
    ap.add_argument("--decisions", default=os.path.join(ROOT, "docs", "DECISIONS.md"))
    args = ap.parse_args(argv)
    try:
        gate = load_gate(args.gate)
        with open(args.decisions, encoding="utf-8") as f:
            text = f.read()
    except (OSError, SyntaxError, ValueError) as e:
        print("FAIL cannot read the gate rules: %s" % e)
        return 2
    errs = check(gate, text)
    for err in errs:
        print("FAIL " + err)
    if errs:
        print("GATE RULES FAIL")
        return 1
    print("GATE RULES OK: MAX_FAILS=%d, ALLOWED=%s, safety rules enforced" % (gate.MAX_FAILS, list(gate.ALLOWED)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
