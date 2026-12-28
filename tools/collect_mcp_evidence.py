#!/usr/bin/env python3
"""collect_mcp_evidence.py - the UEFN MCP recipes your own work proved join the kit at each release.

Run by publish.ps1 on the maintainer's computer (and by hand: `python tools/collect_mcp_evidence.py [--dry]`).
Reads what your work proved: the evidence store in your profile (~/.claude/mcp-evidence.json, which every UEFN call feeds as it happens, so a project deleted from the disk loses nothing) plus the ledgers still on disk (registered projects, Fab lab folders). It sets to "proven" in the
kit's recipes.json every recipe that worked at least once in real work or in a replay and is not proven there yet. For an existing recipe
only the status changes. A tool that mcp_lab.py proved on the current UEFN build and that has NO recipe gets one (marked "auto"): tool
name, argument names that are in the tool schema, placeholder values. No value, path or project name from a ledger ever enters the kit.
It never lowers a status.
Then update-my-profile.cmd gives the new statuses to everybody who updates the kit.
"""
import json, os, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("UEFN_KIT_REPO") or os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(HERE, "..")), "project-template", "Claude", "hooks"))
import recipes_status as RS

RECIPES = os.path.join(REPO, "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json")


HOOKS = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "project-template", "Claude", "hooks")


def _flat(name):
    """"Toolset.Class/Tool" and "Toolset/Tool" are the same tool."""
    ts, _, tool = name.partition("/")
    return ts.split(".")[0] + "/" + tool


def _spellings(name, table):
    """Every way a recipe or a private mark may write this tool: full and short toolset, and the 43.00 name table both ways."""
    out = {name} | {old for old, new in table.items() if new == name}
    if name in table:
        out.add(table[name])
    return out | {_flat(n) for n in out}


def _load(name, default):
    try:
        with open(os.path.join(HOOKS, name), encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _lab_proofs(paths, cur):
    """{"Toolset/Tool": argument names of the latest call} for the tools whose latest mcp_lab.py outcome on this UEFN build is ok."""
    last = {}
    for path in paths:
        for line in RS.log_archive.lines(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("by") != "mcp_lab" or r.get("uefn") != cur or r.get("r") not in ("ok", "rejected") or not r.get("toolset") or not r.get("tool"):
                continue
            args = RS.parse_args(r.get("args"))
            last["%s/%s" % (r["toolset"], r["tool"])] = (r["r"], list(args) if isinstance(args, dict) else [])
    return {k: names for k, (outcome, names) in last.items() if outcome == "ok"}


def missing_recipes(recipes, paths, cur, held):
    """New recipes for proven tools that have none. Only tools of the shipped schema table (mcp-required-args.json), so a toolset of one
    project never gets in; never a tool of mcp-avoid.json or one the owner keeps private."""
    if not cur:
        return {}
    import toolset_diff
    table = toolset_diff.names_43()
    try:
        with open(os.path.join(toolset_diff.default_dir(), "latest.json"), encoding="utf-8") as f:
            server = json.load(f).get("tools") or {}
    except (OSError, ValueError):
        return {}
    shipped = _load("mcp-required-args.json", {})
    have = set()
    for key in recipes:
        if not RS.is_note(key):
            have |= _spellings(key.split("#")[0], table)
    blocked = set()
    for key in list(_load("mcp-avoid.json", {}).get("avoid") or {}) + list(held):
        blocked |= _spellings(key, table)
    out = {}
    for name, names in sorted(_lab_proofs(paths, cur).items()):
        entry, schema = server.get(name), shipped.get(name.replace("/", "."))
        if not entry or schema is None or _spellings(name, table) & (have | blocked):
            continue
        hints, known = schema.get("h") or {}, set(entry.get("pn") or []) | set(schema.get("r") or [])
        use = sorted((set(names) & known) | set(schema.get("r") or []))
        out[name] = {"args": {n: hints.get(n, "<%s>" % n) for n in use}, "writes": entry.get("a") != "read", "status": "proven", "auto": True}
    return out


def collect(dry=False, recipes_path=None, extra=()):
    path = recipes_path or RECIPES
    if not os.path.isfile(path):
        print(_msg("collect_mcp_evidence.collect_mcp_evidence_no_recipes") % path)
        return []
    recipes = json.load(open(path, encoding="utf-8"))
    paths = RS.ledger_paths(extra)
    # A recipe becomes "proven" for everybody only on a proof made on the UEFN build the kit maps now (the build of the saved map) AND written by the guarded
    # wrapper mcp_lab.py (a replay or a battery run on purpose). The rows the work hook notes from ordinary calls and the profile store (no build in it) never count:
    # a call made while working is not a validation. Without a saved map nothing is proven.
    cur = RS.current_uefn()
    merged = RS.merge(recipes, RS.all_evidence(paths, cur, "mcp_lab") if cur else {})
    print(_msg("collect_mcp_evidence.collect_mcp_evidence_counting_only") % (cur or "none"))
    try:   # what the owner keeps private on the Knowledge page (UEFN MCP tab) never goes out
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
        import skills_lib
        held = set(skills_lib.load_hold()["mcp"])
    except Exception:
        held = set()
    try:
        with open(os.path.join(REPO, "project-template", "Claude", "hooks", "recipes-release.json"), encoding="utf-8") as f:
            released = json.load(f).get("new") or {}
    except (OSError, ValueError):
        released = {}
    back = [k for k in held if k in released and k in recipes and recipes[k].get("status") == "proven"] if not recipes_path else []
    for k in back:
        recipes[k]["status"] = released[k]
    if back and not dry:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(recipes, indent=2, ensure_ascii=False) + "\n")
    added = missing_recipes(recipes, paths, cur, held)
    hidden = [k for k in held if recipes.get(k, {}).get("auto")]   # marked private after it was added and before the release: take it out
    for k in hidden:
        del recipes[k]
    merged = {k: v for k, v in merged.items() if k in recipes}
    new = sorted(k for k, v in merged.items() if v["status"] == "proven" and v["ok"] and recipes[k].get("status") != "proven" and k not in held)
    for k in new:
        recipes[k]["status"] = "proven"
    recipes.update(added)
    if (new or added or hidden) and not dry:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(recipes, f, indent=2, ensure_ascii=False)   # the same layout as the file in the repo, so a release only changes the status lines
    print(_msg("collect_mcp_evidence.collect_mcp_evidence_ledger_s") % (len(paths), len(new), "would become" if dry else "became"))
    for k in new[:10]:
        print("  + " + k)
    if len(new) > 10:
        print(_msg("collect_mcp_evidence.and_more") % (len(new) - 10))
    print("  %d recipe(s) %s for proven tools that had none" % (len(added), "would be added" if dry else "added"))
    return sorted(new + list(added))


if __name__ == "__main__":
    collect(dry="--dry" in sys.argv[1:])
