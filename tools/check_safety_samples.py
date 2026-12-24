#!/usr/bin/env python3
"""
Check safety-samples.jsonl for valid JSONL format and required fields.
Usage: python tools/check_safety_samples.py
Exit 0 = ok, non-zero = issues found.
"""
import json
import os
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

REQUIRED_FIELDS = ["at", "chars", "mode", "tail"]

HOME = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
SAMPLES_PATH = Path(HOME) / "safety-samples.jsonl"


def check_samples_file(path: Path) -> list[str]:
    """Return list of issues for the samples file."""
    if not path.exists():
        return ["missing file"]

    issues = []
    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError as e:
                issues.append(f"line {i}: invalid JSON: {e}")
                continue

            # Check required fields
            for field in REQUIRED_FIELDS:
                if field not in entry:
                    issues.append(f"line {i}: missing field '{field}'")

            # Basic type checks
            if "chars" in entry and not isinstance(entry["chars"], int):
                issues.append(f"line {i}: 'chars' must be int")
            if "mode" in entry and not isinstance(entry["mode"], str):
                issues.append(f"line {i}: 'mode' must be str")
            if "at" in entry and not isinstance(entry["at"], str):
                issues.append(f"line {i}: 'at' must be str")
            if "tail" in entry and not isinstance(entry["tail"], str):
                issues.append(f"line {i}: 'tail' must be str")

    return issues


def main() -> int:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = SAMPLES_PATH

    if not path.exists():
        print(f"FAIL {path}")
        print(_msg("check_safety_samples.missing_file"))
        return 1

    issues = check_samples_file(path)
    if issues:
        print(f"FAIL {path}")
        for issue in issues:
            print(f" - {issue}")
        return 1

    print(f"PASS {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())