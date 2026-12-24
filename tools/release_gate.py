#!/usr/bin/env python3
"""Gate a cherry-pick: run the suite before and after, compare the ratchet and the protected files.

Usage:
  python tools/release_gate.py [--before DIR] [--after DIR] [--lab DIR]
      [--branch BRANCH] [--docs-project DIR] [--baseline PATH]
      [--allow-protected PATH ...] [--raise]

The planner provides --before (parent tree) and --after (cherry-picked tree). With no
--before the two trees are the same. --raise writes plan/gate-baseline.json and must be
used only by the planner. --allow-protected names a protected path the planner reviewed.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PROTECTED_HEADER = "Protected files"
CHECKS = (
    ("gate rules", ("tools/check_gate_rules.py",)),
    ("parity", ("tools/check_parity.py", "--lab", "{lab}")),
    ("reachability", ("tools/check_done_reachable.py", "--branch", "{branch}")),
    ("tiers", ("tools/check_tiers.py",)),
    ("docs format", ("project-template/Claude/hooks/docs_lint.py", "{docs_project}")),
)


def run_suite(root):
    script = os.path.join(root, "tests", "run_all.py")
    if not os.path.isfile(script):
        return None, None, {}, "missing %s" % script
    try:
        proc = subprocess.run([sys.executable, script], cwd=root, capture_output=True,
                              text=True, timeout=1800, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, None, {}, "suite error: %s" % exc
    steps = {}
    for line in proc.stdout.splitlines():
        match = re.match(r"^(ok|FAIL)\s{2,}(\S+)\s*$", line)
        if match:
            steps[match.group(2)] = match.group(1) == "ok"
    passed = None
    total = None
    for line in proc.stdout.splitlines():
        match = re.search(r"(\d+)/(\d+) steps passed", line)
        if match:
            passed, total = int(match.group(1)), int(match.group(2))
    if passed is None or total is None:
        return None, None, steps, (proc.stdout + proc.stderr).strip()[-600:] or "no suite summary"
    return passed, total, steps, None


def protected_paths(text):
    paths = []
    active = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            title = stripped.lstrip("#").strip().lower()
            active = title.startswith(PROTECTED_HEADER.lower())
            continue
        if active and stripped:
            for name in re.findall(r"`([^`]+)`", stripped):
                if "/" in name or "." in name:
                    paths.append(name.replace("\\", "/"))
            if stripped.endswith("."):
                break
    return sorted(set(paths))


def file_state(root, path):
    full = os.path.join(root, *path.split("/"))
    if not os.path.isfile(full):
        return None
    with open(full, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def load_baseline(path):
    if not os.path.isfile(path):
        return None, None
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return int(data["suite_passed"]), None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, "cannot read baseline %s: %s" % (path, exc)


def save_baseline(path, passed):
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"suite_passed": passed}, handle, indent=2)
        handle.write("\n")


def run_check(root, name, parts, format_values):
    command = [part.format(**format_values) for part in parts]
    try:
        proc = subprocess.run([sys.executable] + command, cwd=root, capture_output=True,
                              text=True, timeout=600, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, "%s: error: %s" % (name, exc)
    if proc.returncode == 0:
        return True, "ok   %s" % name
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-8:]
    return False, "FAIL %s exit %d: %s" % (name, proc.returncode, " | ".join(tail))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--before", default="", help="tree before the cherry-pick (default: --after)")
    ap.add_argument("--after", default=os.getcwd())
    ap.add_argument("--lab", default=os.environ.get("UEFN_LAB_ROOT") or os.environ.get("CLAUDE_PROJECT_DIR") or "")
    ap.add_argument("--branch", default="release/stable-1.124.58")
    ap.add_argument("--docs-project", default="")
    ap.add_argument("--baseline", default="")
    ap.add_argument("--allow-protected", action="append", default=[])
    ap.add_argument("--raise", dest="raise_baseline", action="store_true", help="planner only: write the baseline after a green gate")
    args = ap.parse_args(argv)

    after = os.path.abspath(args.after)
    before = os.path.abspath(args.before) if args.before else after
    lab = os.path.abspath(args.lab) if args.lab else ""
    docs_project = os.path.abspath(args.docs_project) if args.docs_project else after
    baseline = os.path.abspath(args.baseline) if args.baseline else os.path.join(after, "plan", "gate-baseline.json")
    values = {"lab": lab, "branch": args.branch, "docs_project": docs_project}
    failures = []

    before_passed, before_total, before_steps, before_error = run_suite(before)
    after_passed, after_total, after_steps, after_error = run_suite(after)
    if before_error:
        failures.append("FAIL before suite: %s" % before_error)
    if after_error:
        failures.append("FAIL after suite: %s" % after_error)
    if before_error is None and after_error is None:
        print(_msg("release_gate.suite_before_steps_passed") % (before_passed, before_total))
        print(_msg("release_gate.suite_after_steps_passed") % (after_passed, after_total))
        for name in sorted(set(before_steps) - set(after_steps)):
            failures.append("FAIL removed test: %s" % name)
        for name, passed in sorted(before_steps.items()):
            if not passed:
                failures.append("FAIL test failed before: %s" % name)
        for name, passed in sorted(after_steps.items()):
            if not passed:
                failures.append("FAIL test failed after: %s" % name)
        if after_passed < before_passed:
            failures.append("FAIL suite ratchet: before %d, after %d" % (before_passed, after_passed))

    limit, baseline_error = load_baseline(baseline)
    if baseline_error:
        failures.append("FAIL " + baseline_error)
    elif limit is not None and after_error is None and after_passed < limit:
        failures.append("FAIL baseline ratchet: baseline %d, after %d" % (limit, after_passed))

    policy = os.path.join(after, "docs", "RELEASE-POLICY.md")
    if not os.path.isfile(policy):
        failures.append("FAIL missing %s" % policy)
    else:
        with open(policy, encoding="utf-8", errors="replace") as handle:
            names = protected_paths(handle.read())
        if not names:
            failures.append("FAIL no protected files found in %s" % policy)
        allowed = {p.replace("\\", "/") for p in args.allow_protected}
        for path in names:
            if file_state(before, path) != file_state(after, path) and path not in allowed:
                failures.append("FAIL protected file changed without planner flag: %s" % path)

    if not lab or not os.path.isdir(lab):
        failures.append("FAIL lab folder not found: %s" % (lab or "(not given)"))
    for name, parts in CHECKS:
        ok, line = run_check(after, name, parts, values)
        print(line)
        if not ok:
            failures.append(line)

    if failures:
        for line in failures:
            print(line)
        print("RELEASE GATE FAIL: %d problem(s)" % len(failures))
        return 1
    if args.raise_baseline:
        save_baseline(baseline, after_passed)
        print("BASELINE RAISED %s suite_passed=%d" % (baseline, after_passed))
    print("RELEASE GATE PASS: suite %d/%d, baseline %s" % (after_passed, after_total, limit if limit is not None else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
