#!/usr/bin/env python3
"""repair_recipes.py - automatic repair of recipes after an MCP diff (T-182).

  python tools/repair_recipes.py --before OLD_TOOLS.json --after NEW_TOOLS.json [--recipes recipes.json] [--inbox DIR] [--write]

OLD/NEW are tool lists with schemas ({"tools": [{"name", "inputSchema"}]}). The diff is the one of tools/mcp_discovery.py.
For every recipe whose tool changed: an argument the tool no longer has is mapped to the new argument with the most similar name
(one to one, never a coin flip); a retyped argument is noted. A repaired recipe gets `args43`, status `replay`, and one relay package
in the inbox so Cod re-checks it live. A recipe with no safe mapping, or one that was already queued and still does not fit, is marked
not working (status `avoid`, `not_working: true`) and is not sent again. Without --write nothing is changed."""
import argparse
import difflib
import json
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mcp_discovery as D  # noqa: E402

RECIPES = os.path.join(HERE, "..", "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json")
MIN_RATIO = 0.6
SKIP = ("avoid", "note")


def props_of(schema):
    s = schema.get("inputSchema", schema) if isinstance(schema, dict) else {}
    return (s.get("properties") or {}) if isinstance(s, dict) else {}


def norm(x):
    return re.sub(r"[_\W]", "", str(x)).lower()


def similar(old, candidates):
    """The one candidate whose name is clearly the closest to `old`, or None."""
    scored = sorted(((difflib.SequenceMatcher(None, norm(old), norm(c)).ratio(), c) for c in candidates), reverse=True)
    if not scored or scored[0][0] < MIN_RATIO:
        return None
    if len(scored) > 1 and scored[0][0] - scored[1][0] < 0.1:
        return None
    return scored[0][1]


def map_args(args, before_props, after_props):
    """(new args dict, retyped {name: type}) or (None, reason) when an argument has no safe counterpart."""
    free = [p for p in after_props if p not in args]
    out, retyped = {}, {}
    for name, val in args.items():
        if name in after_props:
            new = name
        else:
            new = similar(name, free)
            if new is None:
                return None, "no counterpart for %s" % name
            free.remove(new)
        out[new] = val
        old_t = (before_props.get(name) or {}).get("type")
        new_t = (after_props.get(new) or {}).get("type")
        if old_t and new_t and old_t != new_t:
            retyped[new] = new_t
    return out, retyped


def package(num, key, tool, rec):
    return ("id: pkg-%d\ntitle: Live re-check of repaired recipe %s\nrisk: low\nneeds_owner: no\nneeds_mcp: yes\nworker: cod\nparallel: yes\n"
            "approved: yes\nafter: \nkind: check\n"
            "do: Replay the recipe %s once against the live tool %s with the arguments %s (read-only tools only; a writing tool only in the lab). "
            "If it answers, set its status to proven in recipes.json; if it fails, write the error in the result and leave it `replay`.\n"
            "ACCEPTANCE: one live call with these arguments, answer or exact error quoted.\n"
            "report: max 3 lines.\n") % (num, key, key, tool, json.dumps(rec["args43"], ensure_ascii=False, sort_keys=True))


def next_id(inbox, first_id):
    if first_id is not None:
        return first_id
    top = 0
    base = os.path.dirname(os.path.abspath(inbox))
    for sub in ("inbox", "running", "done", "outbox"):
        p = os.path.join(base, sub)
        if os.path.isdir(p):
            for f in os.listdir(p):
                m = re.match(r"(\d+)-", f)
                if m:
                    top = max(top, int(m.group(1)))
    return top + 1


def repair(recipes, before, after, diff, inbox, first_id=None, write=True):
    """Repairs `recipes` in place; returns {"repaired": [...], "not_working": [...], "queued": [files]}."""
    moved = {r["from"]: r["to"] for r in diff.get("renamed", [])}
    touched = set(diff.get("schema_changed", [])) | set(moved)
    res = {"repaired": [], "not_working": [], "queued": []}
    num = next_id(inbox, first_id)
    for key in sorted(recipes):
        rec = recipes[key]
        if not isinstance(rec, dict) or rec.get("status") in SKIP or rec.get("not_working"):
            continue
        base = key.split("#")[0]
        old_tool = rec.get("tool43") if rec.get("tool43") in before else base
        if old_tool not in touched:
            continue
        tool = moved.get(old_tool, old_tool)
        args = rec.get("args43") or rec.get("args")
        if tool not in after or not isinstance(args, dict):
            continue
        aprops, bprops = props_of(after[tool]), props_of(before.get(old_tool, {}))
        fits = all(a in aprops for a in args)
        if rec.get("repair_queued"):
            if not fits:
                rec.update(status="avoid", not_working=True, reason="still broken after repair")
                res["not_working"].append(key)
            continue
        new, extra = map_args(args, bprops, aprops)
        if new is None:
            rec.update(status="avoid", not_working=True, reason=extra)
            res["not_working"].append(key)
            continue
        if new == args and not extra and tool == old_tool:
            continue
        rec["args43"], rec["tool43"], rec["status"], rec["repair_queued"] = new, tool, "replay", True
        if extra:
            rec["retyped"] = extra
        slug = re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-")[:40]
        name = "%d-repair-%s.md" % (num, slug)
        if write:
            os.makedirs(inbox, exist_ok=True)
            with open(os.path.join(inbox, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(package(num, key, tool, rec))
        res["queued"].append(name)
        res["repaired"].append(key)
        num += 1
    return res


def load_schemas(path):
    data = D.read_json(path)
    rows = data.get("tools", data) if isinstance(data, dict) else data
    if isinstance(rows, dict):
        return {k: v for k, v in rows.items()}
    return {r["name"]: r for r in rows if isinstance(r, dict) and r.get("name")}


def cli(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--before", required=True)
    p.add_argument("--after", required=True)
    p.add_argument("--recipes", default=RECIPES)
    p.add_argument("--inbox", required=True)
    p.add_argument("--names", default=D.DEFAULT_NAMES)
    p.add_argument("--first-id", type=int, default=None)
    p.add_argument("--write", action="store_true")
    a = p.parse_args(argv)
    before, after = load_schemas(a.before), load_schemas(a.after)
    diff = D.compare({k: D.schema_hash(props_of(v)) for k, v in before.items()},
                     {k: D.schema_hash(props_of(v)) for k, v in after.items()}, None, D.rename_table(a.names))
    recipes = D.read_json(a.recipes)
    res = repair(recipes, before, after, diff, a.inbox, a.first_id, write=a.write)
    if a.write:
        with open(a.recipes, "w", encoding="utf-8", newline="\n") as f:
            json.dump(recipes, f, indent=2, ensure_ascii=False)
    print(_msg("repair_recipes.repaired_and_queued_marked_not") % (len(res["repaired"]), len(res["not_working"]), "" if a.write else " (dry run, nothing written)"))
    for k in res["repaired"]:
        print("  repaired: " + k)
    for k in res["not_working"]:
        print(_msg("repair_recipes.not_working") + k)
    return 0


if __name__ == "__main__":
    sys.exit(cli())
