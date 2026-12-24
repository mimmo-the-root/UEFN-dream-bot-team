#!/usr/bin/env python3
"""guard_names.py - every tool name in the guard files must exist in the saved MCP map (offline, zero AI tokens, no editor call).

Files checked: mcp-avoid.json (keys of "avoid"), mcp-rejection-hints.json (keys), and the recipes file (keys, when found).
A name is fine when it is in the saved map (latest.json), or is the 43.00 name of a tool that is (mcp-names-43.json),
or is listed in guard-names-allowlist.json with a reason. Everything else is stale.
Recipe keys that are not tool names (a space, or the "recipe/" prefix) and the "#variant" suffix are ignored.

Usage: python guard_names.py [--map latest.json] [--recipes recipes.json]   (exit 1 when stale names exist)
Without a saved map the check cannot run: prints NOT ASSESSED, exit 0 (never a pass, never a failure).
"""
import json, os, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolset_diff as td  # noqa: E402


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def slash(key):
    """mcp-rejection-hints writes Toolset.Class.Tool; the map writes Toolset.Class/Tool."""
    key = key.split("#")[0]
    return key if "/" in key else (key.rsplit(".", 1)[0] + "/" + key.rsplit(".", 1)[1] if "." in key else key)


def guard_keys(hooks_dir=HERE, recipes=None):
    """{file label: [keys]} for the files that exist."""
    out = {}
    p = os.path.join(hooks_dir, "mcp-avoid.json")
    if os.path.isfile(p):
        out["mcp-avoid.json"] = list(_load(p).get("avoid", {}))
    p = os.path.join(hooks_dir, "mcp-rejection-hints.json")
    if os.path.isfile(p):
        out["mcp-rejection-hints.json"] = list(_load(p))
    if recipes and os.path.isfile(recipes):
        out["recipes.json"] = [k for k in _load(recipes) if " " not in k and not k.startswith("recipe/")]
    return out


def allowlist(hooks_dir=HERE):
    p = os.path.join(hooks_dir, "guard-names-allowlist.json")
    if not os.path.isfile(p):
        return {}
    return {n: e.get("reason", "") for e in _load(p).get("allow", []) for n in e.get("names", [])}


def map_tools(map_path=None):
    p = map_path or os.path.join(td.default_dir(), "latest.json")
    if not os.path.isfile(p):
        return None
    return set(_load(p).get("tools", {}))


def stale(map_path=None, hooks_dir=HERE, recipes=None):
    """(stale {file: [names]}, counts {file: checked}, allowed {file: n}) or None when there is no saved map."""
    tools = map_tools(map_path)
    if tools is None:
        return None
    table, allow = td.names_43(), allowlist(hooks_dir)
    bad, counts, allowed = {}, {}, {}
    for label, keys in guard_keys(hooks_dir, recipes).items():
        counts[label], allowed[label], bad[label] = len(keys), 0, []
        for k in keys:
            s = slash(k)
            if s in tools or table.get(s) in tools or table.get(k) in tools:
                continue
            if k in allow or s in allow:
                allowed[label] += 1
            else:
                bad[label].append(k)
    return bad, counts, allowed


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--map")
    ap.add_argument("--recipes")
    ap.add_argument("--hooks")
    a = ap.parse_args(argv)
    r = stale(a.map, a.hooks or HERE, a.recipes)
    if r is None:
        print("NOT ASSESSED: no saved MCP map (run /mcp-snapshot with UEFN open).")
        return 0
    bad, counts, allowed = r
    for label in counts:
        print(_msg("guard_names.names_stale_allowed") % (label, counts[label], len(bad[label]), allowed[label]))
        for k in bad[label]:
            print("  STALE %s" % k)
    return 1 if any(bad.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
