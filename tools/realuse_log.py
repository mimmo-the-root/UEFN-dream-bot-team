#!/usr/bin/env python3
"""Daily real-use log (T-153): appends ONE row per date to plan/REALUSE-LOG.md.

The six numbers come from plan/robustness.json (written by tools/robustness_report.py);
a missing or unreadable number is written as "unknown", never invented.
A second run for the same date changes nothing.

Usage: python tools/realuse_log.py [--date YYYY-MM-DD] [--notes "what was worked on"]
                                   [--robustness FILE] [--log FILE]
"""
import argparse
import json
import os
import sys
from datetime import datetime
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYS = ["blocked_windows_per_day", "owner_interventions_per_day", "context_losses_per_package",
        "paid_token_share", "first_pass_acceptance_free", "weekly_pro_use"]
HEADER = ("# Real-use log\n\n"
          "One row per day, appended by tools/realuse_log.py from plan/robustness.json.\n\n"
          "| Date | Blocked windows/day | Owner interventions/day | Context losses/package | "
          "Paid token share | First-pass acceptance (free) | Weekly Pro use | Notes |\n"
          "|---|---|---|---|---|---|---|---|\n")


def read_numbers(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        data = {}
    numbers = data.get("numbers", data) if isinstance(data, dict) else {}
    out = []
    for key in KEYS:
        value = numbers.get(key, "unknown") if isinstance(numbers, dict) else "unknown"
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            value = "unknown"
        out.append(str(value))
    return out


def has_row(text, date):
    return any(line.startswith("| %s |" % date) for line in text.splitlines())


def append_row(log, date, numbers, notes):
    text = ""
    if os.path.exists(log):
        with open(log, encoding="utf-8", newline="") as handle:
            text = handle.read().replace("\r\n", "\n")
    if has_row(text, date):
        return False
    if not text.strip():
        text = HEADER
    notes = " ".join(str(notes).replace("|", "/").split())
    row = "| %s | %s | %s |\n" % (date, " | ".join(numbers), notes)
    os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
    with open(log, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text.rstrip("\n") + "\n" + row)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    ap.add_argument("--notes", default="daily real-use entry")
    ap.add_argument("--robustness", default=os.path.join(ROOT, "plan", "robustness.json"))
    ap.add_argument("--log", default=os.path.join(ROOT, "plan", "REALUSE-LOG.md"))
    args = ap.parse_args(argv)
    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        print(_msg("realuse_log.bad_date_expected_yyyy_mm"), file=sys.stderr)
        return 2
    added = append_row(args.log, args.date, read_numbers(args.robustness), args.notes)
    print(("appended row for %s" if added else "row for %s already present, nothing changed") % args.date)
    return 0


if __name__ == "__main__":
    sys.exit(main())
