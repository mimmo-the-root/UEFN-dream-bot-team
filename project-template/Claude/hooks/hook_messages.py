#!/usr/bin/env python3
"""hook_messages.py - the messages a hook shows the user, read from the English catalog next to it.

  from hook_messages import t

The catalog is hook_messages.json in this folder (flat keys; {name} and %s placeholders).
It sits beside the hooks so the two are always copied into a project together.
A missing key or a missing catalog is an error, not a silent blank line.
"""
import json
import os

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hook_messages.json")
_cache = None


def t(key, **values):
    """Return the English text of key, with {name} placeholders filled from values."""
    global _cache
    if _cache is None:
        with open(CATALOG, encoding="utf-8") as fh:
            _cache = json.load(fh)
    text = _cache[key]
    return text.format(**values) if values else text
