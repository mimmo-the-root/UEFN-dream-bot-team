#!/usr/bin/env python3
"""Check script for T022-findings.md (pkg-240)."""

import sys
from pathlib import Path


def check_findings():
    findings_path = Path(__file__).parent.parent / "plan" / "T022-findings.md"
    if not findings_path.exists():
        print(f"FAIL: {findings_path} does not exist")
        return False

    content = findings_path.read_text()

    # Required elements
    required = [
        "writer function",
        "model_history.py",
        "write_daily_history",
        "alias map",
        "routing.json",
        "resolve_model",
        "record_model_call",
        "provider",
        "model",
    ]

    missing = []
    for req in required:
        if req.lower() not in content.lower():
            missing.append(req)

    if missing:
        print(f"FAIL: Missing required elements: {missing}")
        return False

    # Check it's under 25 lines (roughly)
    lines = content.strip().split('\n')
    if len(lines) > 50:  # generous since markdown
        print(f"WARN: Findings file has {len(lines)} lines (target: max ~25 logical lines)")

    print("PASS: findings file contains required elements")
    return True


if __name__ == "__main__":
    sys.exit(0 if check_findings() else 1)