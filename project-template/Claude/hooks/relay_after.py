#!/usr/bin/env python3
"""Shared helper for parsing `after:` headers in relay packages.

Both relay_plan.py and relay_lease.py must use this to avoid the old bug where
re.search(r"^after:\s*(\S+)") captured only the first numeric ID.

Usage:
    from relay_after import parse_after_ids

    ids = parse_after_ids("after: 493 505")  # -> ["493", "505"]
    ids = parse_after_ids("after: 494, 506")  # -> ["494", "506"]
    ids = parse_after_ids("after:010")  # -> ["010"]
"""
import re


def parse_after_ids(after_header: str) -> list[str]:
    """Extract all 3-digit package IDs from an `after:` header value.

    Accepts formats like:
    - "493 505"
    - "494, 506"
    - "010,011 012"
    - "001, 099"

    Returns empty list if no IDs found or header is empty/None.
    """
    if not after_header:
        return []
    # Match 3-digit sequences (package IDs are always 3 digits, zero-padded)
    return re.findall(r"\d{3}", after_header)


def unmet_after_ids(after_header: str, done_ids: set[str]) -> list[str]:
    """Return the subset of after: IDs that are NOT in the done set.

    Returns empty list if all after: IDs are satisfied (in done_ids).
    """
    all_ids = parse_after_ids(after_header)
    return [x for x in all_ids if x not in done_ids]


if __name__ == "__main__":
    # Quick self-test
    tests = [
        ("after: 493 505", ["493", "505"]),
        ("after: 494, 506", ["494", "506"]),
        ("after:010", ["010"]),
        ("after: 001, 099", ["001", "099"]),
        ("after: 010,011 012", ["010", "011", "012"]),
        ("", []),
        ("no ids here", []),
        ("after:", []),
    ]
    for inp, expected in tests:
        out = parse_after_ids(inp)
        assert out == expected, f"parse_after_ids({inp!r}) = {out!r}, expected {expected!r}"
    print("parse_after_ids: all self-tests passed")

    # Test unmet_after_ids
    done = {"001", "099"}
    assert unmet_after_ids("after: 001, 099", done) == []
    assert unmet_after_ids("after: 001, 099", {"001"}) == ["099"]
    assert unmet_after_ids("after: 001, 099", set()) == ["001", "099"]
    print("unmet_after_ids: all self-tests passed")