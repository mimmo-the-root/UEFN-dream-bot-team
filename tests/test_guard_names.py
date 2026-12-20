"""M-11 / T-813: every tool name in mcp-avoid.json, mcp-rejection-hints.json and the recipes exists in the saved MCP map
or is in hooks/guard-names-allowlist.json with a reason. Offline: reads the saved map file, never calls the editor.
Without a saved map on this computer the live check is skipped (the logic tests below still run)."""
import json, os, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(root, "project-template", "Claude", "hooks")
RECIPES = os.path.join(root, "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json")
sys.path.insert(0, HOOKS)
import guard_names as g  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

# logic, on a tiny fake map and fake guard files
with tempfile.TemporaryDirectory() as d:
    mp = os.path.join(d, "latest.json")
    json.dump({"tools": {"A.B/Real": "x", "A.B/Other": "y"}}, open(mp, "w"))
    json.dump({"avoid": {"A.B/Real": {}, "Old/Gone": {}}}, open(os.path.join(d, "mcp-avoid.json"), "w"))
    json.dump({"A.B.Real": ["p"], "A.B.Missing": ["p"]}, open(os.path.join(d, "mcp-rejection-hints.json"), "w"))
    json.dump({"allow": [{"reason": "r", "names": ["A.B/Missing"]}]}, open(os.path.join(d, "guard-names-allowlist.json"), "w"))
    bad, counts, allowed = g.stale(mp, d)
    ok(bad["mcp-avoid.json"] == ["Old/Gone"], "a stale avoid name is reported")
    ok(bad["mcp-rejection-hints.json"] == [] and allowed["mcp-rejection-hints.json"] == 1, "dotted hint names are matched; an allowlisted name passes")
    ok(g.stale(os.path.join(d, "nope.json"), d) is None, "no saved map -> not assessed, not a pass")

# live: the real guard files against the saved map of this computer
r = g.stale(None, HOOKS, RECIPES)
if r is None:
    print("SKIP no saved MCP map on this computer (run /mcp-snapshot): live guard-name check not assessed")
else:
    bad, counts, allowed = r
    stale = [(f, k) for f, ks in bad.items() for k in ks]
    for f, k in stale:
        print("STALE %s: %s" % (f, k))
    ok(not stale, "no stale tool name in the guard files and recipes (%s; allowlisted: %s)" % (counts, allowed))
    al = json.load(open(os.path.join(HOOKS, "guard-names-allowlist.json"), encoding="utf-8"))["allow"]
    ok(all(e.get("reason") and e.get("names") for e in al), "every allowlist entry has a reason")
print("OK test_guard_names")
