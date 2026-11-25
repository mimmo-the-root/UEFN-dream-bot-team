#!/usr/bin/env python3
"""Tests for tools/release_gate.py on fake before/after trees in temp folders."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import release_gate

ok = True


def check(name, condition):
    global ok
    print(("ok   " if condition else "FAIL ") + name)
    ok = ok and condition


def write(path, text):
    full = os.path.join(path, *text[0].split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text[1])


def fake_tree(root):
    os.makedirs(root, exist_ok=True)
    write(root, ("tests/run_all.py",
                 "import glob, os, sys\n"
                 "names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(__file__), 'test_*.py')))\n"
                 "for n in names:\n    print('ok    ' + n)\n"
                 "print('ok   project CLAUDE.md      17954 chars (~4488 tokens)')\n"
                 "print('%d/%d steps passed' % (len(names), len(names)))\n"
                 "sys.exit(0)\n"))
    for name in ("test_alpha.py", "test_beta.py"):
        write(root, ("tests/" + name, "raise SystemExit(0)\n"))
    for path in ("tools/check_gate_rules.py", "tools/check_parity.py",
                 "tools/check_done_reachable.py", "tools/check_tiers.py",
                 "project-template/Claude/hooks/docs_lint.py"):
        write(root, (path, "print('ok')\nraise SystemExit(0)\n"))
    write(root, ("docs/RELEASE-POLICY.md",
                 "## Protected files\n\n`tests/run_all.py`, `tools/release_gate.py`.\n\n"))
    return root


def invoke(before, after, lab, *extra):
    argv = ["--before", before, "--after", after, "--lab", lab, "--branch", "test/stable"] + list(extra)
    result = release_gate.main(argv)
    return result


with tempfile.TemporaryDirectory() as temp:
    root = os.path.join(temp, "repo")
    fake_tree(root)
    lab = os.path.join(temp, "lab")
    os.makedirs(lab, exist_ok=True)
    baseline = os.path.join(root, "plan", "gate-baseline.json")

    result = invoke(root, root, lab)
    check("untouched tree passes", result == 0)
    check("baseline not written without --raise", not os.path.isfile(baseline))

    after = os.path.join(temp, "after")
    shutil.copytree(root, after)
    os.remove(os.path.join(after, "tests", "test_beta.py"))
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        result = invoke(root, after, lab)
    check("removed test fails with its name", result == 1 and "removed test: test_beta.py" in buffer.getvalue())

    run_root = os.path.join(temp, "raise")
    fake_tree(run_root)
    check("baseline absent before raise", not os.path.isfile(os.path.join(run_root, "plan", "gate-baseline.json")))
    invoke(run_root, run_root, lab, "--raise")
    raise_baseline = os.path.join(run_root, "plan", "gate-baseline.json")
    check("baseline written by --raise", os.path.isfile(raise_baseline)
          and json.load(open(raise_baseline, encoding="utf-8"))["suite_passed"] == 2)

    changed = os.path.join(temp, "changed")
    shutil.copytree(root, changed)
    write(changed, ("tools/release_gate.py", "print('changed')\n"))
    result = invoke(root, changed, lab)
    check("protected change blocked", result == 1)
    result = invoke(root, changed, lab, "--allow-protected", "tools/release_gate.py")
    check("planner flag allows protected change", result == 0)

sys.exit(0 if ok else 1)
