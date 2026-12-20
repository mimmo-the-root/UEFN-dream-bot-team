#!/usr/bin/env python3
"""deny_rules.py - T-809 deny rules v2. Rules are read from Claude/config/deny-rules.json.
verdict(tool): reason to refuse an unreal-mcp tool whose NAME has a blocked token ('' to allow). Whole tokens only
(camelCase/snake split), so Transform never matches 'rm'.
missing(project): rule ids not in force (settings.json deny strings, or the rules file itself)."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def _rules(project=None):
    p = os.path.join(project or os.path.join(HERE, "..", ".."), "Claude", "config", "deny-rules.json")
    try:
        return json.load(open(p, encoding="utf-8-sig")).get("rules", [])
    except (OSError, ValueError):
        return []


def tokens(name):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name or ""))
    return set(t for t in re.split(r"[^A-Za-z0-9]+", s.lower()) if t)


def verdict(tool, project=None):
    toks = tokens(tool)
    for r in _rules(project):
        if r.get("enabled") and r.get("token") and r["token"] in toks:
            return "Refused by the kit (deny rule %s): %s Do not work around this refusal." % (r["id"], r.get("description", ""))
    return ""


def missing(project):
    rules = _rules(project)
    if not rules:
        return ["deny-rules.json"]
    try:
        deny = json.load(open(os.path.join(project, ".claude", "settings.json"), encoding="utf-8-sig")).get("permissions", {}).get("deny", [])
    except (OSError, ValueError):
        deny = []
    return [r["id"] for r in rules if r.get("enabled") and str(r.get("enforced_in", "")).startswith("settings.json") and r["pattern"] not in deny]
