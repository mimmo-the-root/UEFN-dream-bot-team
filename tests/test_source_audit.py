#!/usr/bin/env python3
"""T-043: the source audit has one section per source, a quote, a coverage line, and no copied AGPL code marker."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SOURCE-AUDIT.md"
SOURCES = (
    "Source A - editor tooling",
    "Source B - skill harness",
    "Source C - game project list",
    "Source D - local gateway ideas",
    "Source E - schema-only reference",
    "Local scan",
)


def main():
    text = DOC.read_text(encoding="utf-8")
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    heads = [p.splitlines()[0].strip() for p in parts]
    assert heads == list(SOURCES), "expected one section per source, found %r" % (heads,)
    for part in parts:
        name = part.splitlines()[0].strip()
        for label, pattern in (("LICENSE:", r"^LICENSE:"), ("a quote", r"^> "), ("Coverage:", r"^Coverage:"), ("Not copied:", r"^Not copied:")):
            assert re.search(pattern, part, re.M), "%s: no %s line" % (name, label)
    assert "Copied AGPL code: none" in text, "the audit must state that no AGPL code was copied"
    assert "COPIED-AGPL-CODE" not in text, "the copied AGPL code marker must not appear"
    print("source audit ok")


if __name__ == "__main__":
    main()
