#!/usr/bin/env python3
"""T-193: promote a rejection reason seen at least twice into docs/RELEASE-LESSONS.md.

Usage:
  python tools/promote_lessons.py --rejections PATH --lessons PATH [--day YYYY-MM-DD] [--json]

PATH is JSONL (one rejection per line) or a JSON list; each row has a "reason" field.
A repeated reason becomes one lesson line. Reasons that name a gate safety rule also
carry `CHECK: <rule>`, enforced by tools/check_gate_rules.py.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import date

THRESHOLD = 2
CHECKABLE = {
    "python -c": "python -c",
    "node -e": "node -e",
    "drive-letter path": "drive-letter path",
    "drive letter path": "drive-letter path",
    "absolute output": "absolute output",
    "parent output": "parent output",
    "relative output": "relative output",
}
PERSONAL_PATH = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/|/home/)[^\\/\s\"'<>%$]+", re.I)  # privacy-scan: allow


def scrub(text):
    return PERSONAL_PATH.sub("***anonymized***", (text or "").strip())


def canonical(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def read_rejections(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = f.read()
    try:
        rows = json.loads(raw)
        if isinstance(rows, dict):
            rows = [rows]
    except ValueError:
        rows = []
        for line in raw.splitlines():
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    out = []
    for row in rows:
        if isinstance(row, dict):
            reason = row.get("reason") or row.get("why") or ""
        else:
            reason = row if isinstance(row, str) else ""
        if reason:
            out.append(scrub(reason))
    return out


def check_key(reason):
    low = canonical(reason)
    return next((v for k, v in CHECKABLE.items() if k in low), None)


def read_lessons(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read().replace("\r\n", "\n")
    except OSError:
        return ""


def reason_of(line):
    parts = line.split(" | ")
    return parts[2].strip() if len(parts) >= 3 else line.strip()


def lesson_lines(text):
    return [l[2:].strip() for l in text.splitlines() if l.startswith("- ")]


def promote(reasons, lessons_text, day=None):
    counts = Counter(canonical(r) for r in reasons)
    first = {}
    for r in reasons:
        first.setdefault(canonical(r), r)
    existing = {canonical(reason_of(l)) for l in lesson_lines(lessons_text)}
    added = []
    for key, n in counts.items():
        if n < THRESHOLD or key in existing:
            continue
        reason = first[key]
        ckey = check_key(reason)
        added.append("- %s | seen %d times | %s%s" % (
            day or date.today().isoformat(), n, reason,
            (" | CHECK: %s" % ckey) if ckey else ""))
    return added


def append_lessons(path, added):
    text = read_lessons(path)
    if not text.strip():
        text = ("# Release lessons\n\nPromoted from rejection reasons seen twice. "
                "Read this before cutting a release.\n")
    if not text.endswith("\n"):
        text += "\n"
    text += "\n".join(added) + "\n"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main(argv=None):
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--rejections", required=True)
    p.add_argument("--lessons", default=os.path.join(root, "docs", "RELEASE-LESSONS.md"))
    p.add_argument("--day")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    reasons = read_rejections(a.rejections)
    added = promote(reasons, read_lessons(a.lessons), a.day)
    if added:
        append_lessons(a.lessons, added)
    if a.json:
        print(json.dumps({"seen": len(reasons), "promoted": added}, ensure_ascii=False))
    else:
        print("PROMOTED %d" % len(added))
        for line in added:
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
