#!/usr/bin/env python3
"""One shared definition of the ROADMAP status words that mean "closed without being done" (out of scope).

A row whose Status starts with one of these words is not open work, not Done, and not counted in the percentage.
The pages (agent-console-docs.html statusBucket, the red-counter filters) use the same word list.
"""
import re

OUT_OF_SCOPE_WORDS = ("out of scope", "fuori scope", "withdrawn", "ritirato", "ritirata", "cancelled", "canceled", "dropped")
OUT_OF_SCOPE_RE = re.compile(r"^(out of scope|fuori scope|withdrawn|ritirat[oaie]|cancel+ed|dropped)\b", re.I)


def is_out_of_scope(status):
    return bool(OUT_OF_SCOPE_RE.match((status or "").strip()))
