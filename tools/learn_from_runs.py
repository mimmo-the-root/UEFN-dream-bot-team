#!/usr/bin/env python3
"""learn_from_runs.py - group the failures that repeat across recent relay results (T-819). Stdlib only.

  python tools/learn_from_runs.py --lab <project>/Claude

Reads the newest 50 result files in relay/done and relay/outbox plus plan/PROBLEMS*.md, and writes one file,
plan/LEARNING-DRAFT.md, with a proposal (test, doc rule or hook) for every failure seen in two or more files.
It changes nothing else: applying a proposal is a person's (or a planned task's) decision."""
import argparse
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

LIMIT = 50
MIN_FILES = 2
EVIDENCE = 3

# (title, pattern, kind of proposal, proposal). The first pattern that matches a line wins.
KINDS = (
    ("Command refused by permissions", r"refused by permissions|requires approval|needs approval|permission denied",
     "hook", "give the step one allowed script (for example a close command) instead of a raw shell command"),
    ("Package stalled or requeued", r"stall exit|requeued|metric flat|lease lost",
     "test", "cover the stall case: a worker that reports progress must not be requeued, a dead one must"),
    ("Timeout", r"timed out|timeout expired|TimeoutExpired",
     "doc rule", "state the time limit of the step in the package and run long steps in the background"),
    ("Cleanup race on Windows", r"WinError 32|being used by another process",
     "test", "temporary folders in tests ignore cleanup errors and child processes are waited for"),
    ("Generated file out of date", r"out of date|not up to date|behind CHANGELOG",
     "hook", "rebuild the generated files in the commit step, before the commit"),
    ("Uncommitted files of another package", r"uncommitted (files?|change)",
     "doc rule", "every package commits or parks its own files before it writes its result"),
    ("Gate not green", r"gate (is )?(NOT|not) green|NOT ready to publish",
     "doc rule", "run the area tests of each task before queuing the release gate"),
)
FAILING_TEST = re.compile(r"\btest_\w+\.py\b")
FAIL_WORD = re.compile(r"\bFAIL(S|ED|URE)?\b|\bfail(s|ed|ing)?\b")
NO_FAILURE = re.compile(r"\b(0|no) fail", re.I)
PRIVATE = (
    (re.compile(r"(?i)([A-Z]:[\\/]+Users[\\/]+|/(?:c/)?(?:Users|home)/)[^\\/\s\"'`:]+"), r"\1***anonymized***"),
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "***anonymized***"),
)


def anonymize(text):
    for pattern, repl in PRIVATE:
        text = pattern.sub(repl, text)
    return text


def inputs(lab):
    """(newest result files, problem files) as absolute paths."""
    results = []
    for folder in ("done", "outbox"):
        base = os.path.join(lab, "relay", folder)
        if os.path.isdir(base):
            results += [os.path.join(base, n) for n in os.listdir(base) if n.endswith(".md") and "result" in n.lower()]
    results.sort(key=lambda p: (os.path.getmtime(p), p), reverse=True)
    plan = os.path.join(lab, "plan")
    problems = []
    if os.path.isdir(plan):
        problems = sorted(os.path.join(plan, n) for n in os.listdir(plan) if n.startswith("PROBLEMS") and n.endswith(".md"))
    return results[:LIMIT], problems


def classify(line):
    """Titles of the failures one line reports."""
    found = []
    if FAIL_WORD.search(line) and not NO_FAILURE.search(line):
        found += ["Failing test %s" % name for name in FAILING_TEST.findall(line)]
    for title, pattern, _, _ in KINDS:
        if re.search(pattern, line, re.I):
            found.append(title)
            break
    return found


def group(lab, paths):
    """{title: {relative file: (line number, text)}}: one piece of evidence per file."""
    groups = {}
    for path in paths:
        rel = os.path.relpath(path, lab).replace("\\", "/")
        with open(path, encoding="utf-8", errors="replace") as f:
            for number, line in enumerate(f, 1):
                for title in classify(line):
                    groups.setdefault(title, {}).setdefault(rel, (number, anonymize(line.strip())[:160]))
    return {t: files for t, files in groups.items() if len(files) >= MIN_FILES}


def proposal(title):
    for name, _, kind, text in KINDS:
        if name == title:
            return kind, text
    return "test", "reproduce the failure of this test in isolation, then fix its cause or the test"


def draft(groups, n_results, n_problems):
    out = ["# LEARNING-DRAFT: repeated failures", "",
           "Written by tools/learn_from_runs.py from %d results and %d problem files. Nothing is applied by itself." % (n_results, n_problems),
           "A group is a pattern in the text: open the evidence before acting on it.", ""]
    for title, files in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        kind, text = proposal(title)
        out += ["## %s (%d files)" % (title, len(files)), "Proposal (%s): %s." % (kind, text)]
        out += ["- %s:%d %s" % (rel, number, line) for rel, (number, line) in sorted(files.items())[:EVIDENCE]]
        out.append("")
    if not groups:
        out.append("No failure appears in two or more files.")
    return "\n".join(out).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab", required=True, help="the project's Claude/ folder")
    lab = os.path.abspath(ap.parse_args(argv).lab)
    if not os.path.isdir(os.path.join(lab, "relay")):
        print(_msg("learn_from_runs.no_relay_folder_in") % anonymize(lab))
        return 1
    results, problems = inputs(lab)
    groups = group(lab, results + problems)
    os.makedirs(os.path.join(lab, "plan"), exist_ok=True)
    with open(os.path.join(lab, "plan", "LEARNING-DRAFT.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(draft(groups, len(results), len(problems)))
    print(_msg("learn_from_runs.results_read_problem_files_groups") % (len(results), len(problems), len(groups)))
    for title, files in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print("  %d  %s" % (len(files), title))
    return 0


if __name__ == "__main__":
    sys.exit(main())
