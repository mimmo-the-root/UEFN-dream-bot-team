#!/usr/bin/env python3
"""mcp_discovery.py - compare the live UEFN MCP tool list with the kit's known tools.

Usage:
  python tools/mcp_discovery.py --live tools.json [--trigger session_start|version_change|manual]
      [--uefn-version 43.00] [--known PATH] [--baseline PATH] [--out-dir DIR] [--date YYYY-MM-DD]
  python tools/mcp_discovery.py --before old.json --after new.json [--known PATH] [--json]

The live list is a standard tools/list reply, {"tools": [...]}, or a map of tool name to input
schema. Every schema is hashed in a canonical form (key order and whitespace do not matter).
The first run seeds the schema baseline; later runs write plan/telemetry/mcp-diff-DATE.json with
added, removed, renamed and schema_changed. A session start or a UEFN version change runs it.
Nothing is sent anywhere and no personal path is written into the output.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import date as date_type

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
DEFAULT_KNOWN = os.path.join(HOOKS, "mcp-known-tools.json")
DEFAULT_NAMES = os.path.join(HOOKS, "mcp-names-43.json")
DEFAULT_BASELINE = os.path.join(ROOT, "plan", "telemetry", "mcp-schema-baseline.json")
DEFAULT_OUT_DIR = os.path.join(ROOT, "plan", "telemetry")


def read_json(path):
    with open(path, encoding="utf-8-sig") as handle:
        return json.load(handle)


def schema_hash(schema):
    """One stable hash per schema, whatever the order of its keys or its whitespace."""
    if not isinstance(schema, (dict, list)):
        schema = {} if schema is None else str(schema)
    text = json.dumps(schema, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def normalize(data):
    """Return {tool name: schema hash} from a tools/list reply or a name-to-schema map."""
    if isinstance(data, dict) and isinstance(data.get("tools"), list):
        rows = data["tools"]
    elif isinstance(data, dict) and isinstance(data.get("toolsets"), list):
        rows = [{"name": "%s/%s" % (ts.get("name", "?"), t.get("name", "?")),
                 "inputSchema": t.get("inputSchema", t.get("schema", {}))}
                for ts in data["toolsets"] for t in (ts.get("tools") or [])]
    elif isinstance(data, list):
        rows = data
    elif isinstance(data, dict) and isinstance(data.get("tools"), dict):
        return {str(k): schema_hash(v) for k, v in sorted(data["tools"].items())}
    elif isinstance(data, dict):
        return {str(k): schema_hash(v) for k, v in sorted(data.items())}
    else:
        raise ValueError("unrecognized tool list")
    out = {}
    for row in rows:
        if not isinstance(row, dict) or not row.get("name"):
            continue
        schema = row.get("inputSchema", row.get("schema", {}))
        out[str(row["name"])] = schema_hash(schema)
    return out


def known_names(path=DEFAULT_KNOWN):
    try:
        return set(read_json(path).get("tools", {}))
    except (OSError, ValueError, AttributeError):
        return set()


def rename_table(path=DEFAULT_NAMES):
    try:
        return read_json(path).get("names", {})
    except (OSError, ValueError, AttributeError):
        return {}


def short(name):
    return re.split(r"[/.]", name)[-1].lower().replace("_", "")


def find_renames(before, after, added, removed, table):
    """Pair tools that moved to another name when the table, hash or unique short name agrees."""
    pairs, used_new, used_old = [], set(), set()
    for old in removed:
        new = table.get(old)
        if new in added and new not in used_new:
            pairs.append((old, new))
            used_new.add(new)
            used_old.add(old)
    free_new = [n for n in added if n not in used_new]
    for old in removed:
        if old in used_old:
            continue
        candidates = [n for n in free_new if short(n) == short(old) and before[old] == after[n]]
        if len(candidates) == 1:
            new = candidates[0]
            pairs.append((old, new))
            used_new.add(new)
            used_old.add(old)
            free_new.remove(new)
    return pairs


def compare(before, after, known=None, table=None):
    """The exact diff of two tool lists: added, removed, renamed, schema_changed."""
    known = set() if known is None else set(known)
    table = {} if table is None else table
    before, after = dict(before), dict(after)
    added = sorted(n for n in after if n not in before and n not in known)
    removed = sorted(n for n in before if n not in after)
    renamed = find_renames(before, after, added, removed, table)
    changed_new = {new for _old, new in renamed}
    changed_old = {old for old, _new in renamed}
    added = [n for n in added if n not in changed_new]
    removed = [n for n in removed if n not in changed_old]
    changed = sorted(n for n in before if n in after and before[n] != after[n])
    return {"added": added, "removed": removed,
            "renamed": [{"from": old, "to": new} for old, new in sorted(renamed)],
            "schema_changed": changed}


def should_run(trigger, version, baseline):
    """Session start and a version change are both triggers; either one is enough."""
    if trigger == "version_change":
        return True
    return trigger in ("session_start", "manual") or bool(version) and version != baseline.get("uefn_version", "")


def write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(obj, handle, indent=2, sort_keys=True, ensure_ascii=False)
        handle.write("\n")


def run(live, known_path=DEFAULT_KNOWN, baseline_path=DEFAULT_BASELINE, out_dir=DEFAULT_OUT_DIR,
        trigger="manual", version="", day=None, names_path=DEFAULT_NAMES):
    """Compare with the saved baseline, save the new one and write the dated diff."""
    day = day or date_type.today().isoformat()
    current = normalize(live)
    try:
        baseline = read_json(baseline_path)
    except (OSError, ValueError, AttributeError):
        baseline = {}
    first = not baseline.get("schemas")
    before = {} if first else baseline["schemas"]
    diff = compare(before, current, known_names(known_path) if first else set(),
                   rename_table(names_path))
    changed_version = bool(version) and version != baseline.get("uefn_version", "")
    if trigger != "version_change" and changed_version:
        trigger = "version_change"
    result = {"date": day, "trigger": trigger, "uefn_version": version,
              "version_changed": changed_version, "first_run": first,
              "tools": len(current), **diff}
    if should_run(trigger, version, baseline):
        write_json(os.path.join(out_dir, "mcp-diff-%s.json" % day), result)
        write_json(baseline_path, {"date": day, "uefn_version": version,
                                   "schemas": {k: current[k] for k in sorted(current)}})
    return result


def cli(argv=None):
    parser = argparse.ArgumentParser(description="Diff the live UEFN MCP tool list against the known tools")
    parser.add_argument("--live", help="JSON file with the live tool list (use - for stdin)")
    parser.add_argument("--before", help="fixture: previous tool list")
    parser.add_argument("--after", help="fixture: current tool list")
    parser.add_argument("--known", default=DEFAULT_KNOWN)
    parser.add_argument("--names", default=DEFAULT_NAMES)
    parser.add_argument("--baseline", default=DEFAULT_BASELINE)
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    parser.add_argument("--trigger", default="manual", choices=("session_start", "version_change", "manual"))
    parser.add_argument("--uefn-version", default="")
    parser.add_argument("--date", default=None)
    args = parser.parse_args(argv)
    if args.before or args.after:
        if not (args.before and args.after):
            parser.error("--before and --after go together")
        result = compare(normalize(read_json(args.before)), normalize(read_json(args.after)),
                         known_names(args.known), rename_table(args.names))
    elif args.live:
        live = json.load(sys.stdin) if args.live == "-" else read_json(args.live)
        result = run(live, args.known, args.baseline, args.out_dir, args.trigger,
                     args.uefn_version, args.date, args.names)
    else:
        parser.error("use --live or --before/--after")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(cli())
