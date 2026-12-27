#!/usr/bin/env python3
"""collect_mcp_evidence.py - the UEFN MCP recipes your own work proved join the kit at each release.

Run by publish.ps1 on the maintainer's computer (and by hand: `python tools/collect_mcp_evidence.py [--dry]`).
Reads what your work proved: the evidence store in your profile (~/.claude/mcp-evidence.json, which every UEFN call feeds as it happens, so a project deleted from the disk loses nothing) plus the ledgers still on disk (registered projects, Fab lab folders). It sets to "proven" in the
kit's recipes.json every recipe that worked at least once in real work or in a replay and is not proven there yet. Only the status of a
recipe changes: no arguments, paths or project names are read into the kit. It never lowers a status and never adds a recipe.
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
    new = sorted(k for k, v in merged.items() if v["status"] == "proven" and v["ok"] and recipes[k].get("status") != "proven" and k not in held)
    for k in new:
        recipes[k]["status"] = "proven"
    if new and not dry:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(recipes, f, indent=2, ensure_ascii=False)   # the same layout as the file in the repo, so a release only changes the status lines
    print(_msg("collect_mcp_evidence.collect_mcp_evidence_ledger_s") % (len(paths), len(new), "would become" if dry else "became"))
    for k in new[:10]:
        print("  + " + k)
    if len(new) > 10:
        print(_msg("collect_mcp_evidence.and_more") % (len(new) - 10))
    return new


if __name__ == "__main__":
    collect(dry="--dry" in sys.argv[1:])
