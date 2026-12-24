#!/usr/bin/env python3
"""build_required_args.py - T-735: write hooks/mcp-required-args.json from the SERVER's input schemas (describe_tools results),
keyed by the current full tool name (Toolset.Class.Tool). One entry per tool, also when nothing is required, so the pre-flight can tell
"the schema says nothing is required" from "no schema known".
Usage: python tools/build_required_args.py <schemas.json> [--out <file>]   (schemas.json = {full name: {"inputSchema": {...}}})"""
import json, os, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "..", "project-template", "Claude", "hooks", "mcp-required-args.json")


def placeholder(prop, name):
    t = (prop or {}).get("type")
    if t == "boolean":
        return False
    if t in ("integer", "number"):
        return 0
    if t == "array":
        return []
    if t == "object":
        return {}
    return "<%s>" % name


def build(schemas):
    out = {}
    for full in sorted(schemas):
        sc = (schemas[full] or {}).get("inputSchema") or {}
        props = sc.get("properties") or {}
        req = [r for r in (sc.get("required") or []) if isinstance(r, str)]
        out[full] = {"r": req, "h": {r: placeholder(props.get(r), r) for r in req}}
    return out


def main(argv):
    if not argv:
        print(__doc__); return 2
    src = argv[0]
    out = argv[argv.index("--out") + 1] if "--out" in argv else DEFAULT_OUT
    data = build(json.load(open(src, encoding="utf-8")))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(1 for v in data.values() if v["r"])
    print(_msg("build_required_args.tools_with_required_arguments_written") % (len(data), n, os.path.relpath(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
