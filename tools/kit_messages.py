#!/usr/bin/env python3
"""kit_messages.py - the messages a tool shows the user, read from the English catalog.

  from kit_messages import t
  print(t("parse_nofit.cannot_read", path=p, error=e))

The catalog is i18n/en/messages.json (flat keys; values may use {name} placeholders).
A missing key or a missing catalog is an error, not a silent blank line.
Keys whose text tests or other tools parse (FAIL, PASS, NOFIT, log lines) stay English in every language.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CATALOG = os.path.join(ROOT, "i18n", "en", "messages.json")
_cache = None


def _catalog():
    global _cache
    if _cache is None:
        with open(CATALOG, encoding="utf-8") as fh:
            _cache = json.load(fh)
    return _cache


def t(key, **values):
    """Return the English text of key, with {name} placeholders filled from values."""
    text = _catalog()[key]
    return text.format(**values) if values else text
