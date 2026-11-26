#!/usr/bin/env python3
"""Provider catalog (pkg-417): base URLs, key names and free rules, never key values.

The shipped data/provider-catalog.json is the only source of provider prices. is_free()
returns a plain bool: an id with no known free rule is not free.
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CATALOG_PATH = os.path.join(ROOT, "data", "provider-catalog.json")
ALIASES = {"z.ai": "zai", "kilo-gateway": "kilo", "google": "gemini", "google-gemini": "gemini"}
_CACHE = {}


def load(path=None):
    target = os.path.abspath(os.fspath(path or CATALOG_PATH))
    try:
        stamp = os.path.getmtime(target)
    except OSError:
        stamp = None
    cached = _CACHE.get(target)
    if cached is not None and cached[0] == stamp:
        return cached[1]
    try:
        with open(target, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        data = {}
    data = data if isinstance(data, dict) else {}
    _CACHE[target] = (stamp, data)
    return data


def entry_for(provider, catalog=None):
    data = catalog if isinstance(catalog, dict) else load(catalog)
    name = str(provider or "").strip().lower().replace(" ", "-")
    name = ALIASES.get(name, name)
    entry = data.get(name)
    return entry if isinstance(entry, dict) else {}


def _matches(entry, field, model):
    for pattern in entry.get(field) or ():
        try:
            if re.search(str(pattern), model, re.I):
                return True
        except re.error:
            continue
    return False


def is_free(provider, model, catalog=None):
    name = str(model or "").strip()
    if not name:
        return False
    if name.lower().endswith(":free"):
        return True
    entry = entry_for(provider, catalog)
    if _matches(entry, "paid_patterns", name):
        return False
    return _matches(entry, "free_patterns", name)


def free_reason(provider, model, catalog=None):
    name = str(model or "").strip()
    if name.lower().endswith(":free"):
        return "catalog: :free suffix"
    entry = entry_for(provider, catalog)
    if _matches(entry, "paid_patterns", name):
        return "catalog: known paid model pattern"
    if _matches(entry, "free_patterns", name):
        return "catalog: free rule"
    return "unknown: price not in the free allowlist"


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    if len(args) != 2:
        print("usage: python tools/model_catalog.py PROVIDER MODEL")
        sys.exit(2)
    print("free" if is_free(args[0], args[1]) else "not-free")
