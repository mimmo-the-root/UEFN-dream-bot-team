#!/usr/bin/env python3
"""Header check before a relay/later package is promoted into relay/inbox.

Run with no arguments for the self-check, or with package paths to check files.
"""
import re
import sys

FIELDS = ("worker", "parallel", "approved")


def header_problems(text):
    """Return the list of missing or invalid promotion header fields."""
    problems = []
    for name in FIELDS:
        match = re.search(r"(?mi)^%s:[ \t]*(\S.*)$" % name, text)
        if not match:
            problems.append("missing %s:" % name)
            continue
        value = match.group(1).strip().lower()
        if name == "worker" and value not in ("cod", "opencode"):
            problems.append("worker must be cod or opencode")
        if name == "parallel" and value not in ("yes", "no"):
            problems.append("parallel must be yes or no")
        if name == "approved" and value != "yes":
            problems.append("approved must be yes")
    if not re.search(r"(?m)^GROUND RULES\b", text):
        problems.append("missing GROUND RULES")
    return problems


GOOD = """id: pkg-900
title: sample package
worker: opencode
parallel: no
approved: yes
after: 899
kind: code
do: a small change
GROUND RULES (owner 2026-11-26): work alone, test first
report: max 3 lines
"""


def self_check():
    fails = []

    def need(condition, message):
        if not condition:
            fails.append(message)

    need(header_problems(GOOD) == [], "a complete header must pass")
    need(header_problems(GOOD.replace("worker: opencode\n", "")) == ["missing worker:"], "missing worker must fail")
    need("parallel must be yes or no" in header_problems(GOOD.replace("parallel: no", "parallel: maybe")), "bad parallel must fail")
    need("approved must be yes" in header_problems(GOOD.replace("approved: yes", "approved: no")), "unapproved must fail")
    need(header_problems(GOOD.replace("GROUND RULES (owner", "RULES (owner")) == ["missing GROUND RULES"], "missing ground rules must fail")
    return fails


def main(argv):
    if not argv:
        fails = self_check()
        if fails:
            print("FAIL later promotion header check")
            for failure in fails:
                print(" - " + failure)
            return 1
        print("PASS later promotion header check")
        return 0
    bad = 0
    for path in argv:
        try:
            with open(path, encoding="utf-8") as handle:
                problems = header_problems(handle.read())
        except OSError as error:
            print("FAIL %s: %s" % (path, error))
            bad += 1
            continue
        if problems:
            print("FAIL %s" % path)
            for problem in problems:
                print(" - " + problem)
            bad += 1
        else:
            print("PASS %s" % path)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
