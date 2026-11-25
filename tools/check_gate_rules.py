#!/usr/bin/env python3
"""Fail when a pinned gate rule changed, or a promoted release lesson rule broke.

Usage:
  python tools/check_gate_rules.py [--gate PATH] [--decisions PATH] [--lessons PATH]

The newest dated line in docs/DECISIONS.md pins MAX_FAILS and ALLOWED. The check also
re-runs the safety rules (no python -c, no node -e, no drive-letter paths, no unsafe
outputs) against the gate.py under test. Reasons promoted twice into RELEASE-LESSONS.md
with a `CHECK:` marker are enforced here too, so a silent loosening cannot pass.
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


def safety_rules(gate):
    return [
        ("python -c", lambda: gate.runnable('python -c "print(1)"') is None),
        ("node -e", lambda: gate.runnable('node -e "1"') is None),
        ("drive-letter path", lambda: gate.runnable(r"C:\Python314\python.exe tests/x.py") is None),
        ("absolute output", lambda: not gate.safe_output(r"C:\out.txt")),
        ("parent output", lambda: not gate.safe_output("../out.txt")),
        ("relative output", lambda: gate.safe_output("out.txt")),
    ]


def lesson_checks(text):
    keys = []
    for line in text.splitlines():
        if not line.startswith("- "):
            continue
        m = re.search(r"\bCHECK:\s*([A-Za-z0-9 -]+?)\s*$", line)
        if m and m.group(1).strip() not in keys:
            keys.append(m.group(1).strip())
    return keys


def check(gate, text, lessons=""):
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
    results = {}
    for name, rule in safety_rules(gate):
        try:
            ok = rule()
        except Exception:
            ok = False
        results[name] = ok
        if not ok:
            errs.append("gate.py no longer enforces the pinned rule: %s" % name)
    for key in lesson_checks(lessons):
        if key not in results:
            errs.append("RELEASE-LESSONS.md promotes an unknown rule: %s" % key)
        elif not results[key]:
            errs.append("gate.py no longer enforces the promoted lesson rule: %s" % key)
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gate", default=os.path.join(ROOT, "tools", "gate.py"))
    ap.add_argument("--decisions", default=os.path.join(ROOT, "docs", "DECISIONS.md"))
    ap.add_argument("--lessons", default=os.path.join(ROOT, "docs", "RELEASE-LESSONS.md"))
    args = ap.parse_args(argv)
    try:
        gate = load_gate(args.gate)
        with open(args.decisions, encoding="utf-8") as f:
            text = f.read()
    except (OSError, SyntaxError, ValueError) as e:
        print("FAIL cannot read the gate rules: %s" % e)
        return 2
    try:
        with open(args.lessons, encoding="utf-8") as f:
            lessons = f.read()
    except OSError:
        lessons = ""
    errs = check(gate, text, lessons)
    for err in errs:
        print("FAIL " + err)
    if errs:
        print("GATE RULES FAIL")
        return 1
    print("GATE RULES OK: MAX_FAILS=%d, ALLOWED=%s, safety rules enforced, %d promoted lesson rule(s) enforced"
          % (gate.MAX_FAILS, list(gate.ALLOWED), len(lesson_checks(lessons))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
