"""T-755: a fresh install (no saved map) says that the tool list shipped with the kit is the 43.00 baseline, that the real list is read at the first connect,
and that nothing is proven on the user's UEFN yet. The count comes from the shipped file, not from a typed number."""
import json, os, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = tempfile.mkdtemp(); os.environ["UEFN_KIT_MCP_DIR"] = os.path.join(d, "no-map"); os.environ["HOME"] = d; os.environ["USERPROFILE"] = d
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import mcp_map
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
s = mcp_map.summary()
k = json.load(open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp-known-tools.json"), encoding="utf-8-sig"))
ok(s["available"] is False and s["reason"].startswith("No map yet."), "no saved map: still not available, same first sentence")
ok("%s baseline (%s tools)" % (k["uefn"], k["count"]) in s["reason"], "the reason names the baseline of the shipped file and its tool count")
ok("read from the gateway at the first connect" in s["reason"] and "recipes come proven" in s["reason"] and "earlier" not in s["reason"], "it says the real list is read at the first connect and the recipes stay proven")
os.makedirs(os.environ["UEFN_KIT_MCP_DIR"]); json.dump({"last_error": {"when": "now", "text": "UEFN closed"}}, open(os.path.join(os.environ["UEFN_KIT_MCP_DIR"], "auto.json"), "w"))
s2 = mcp_map.summary()
ok("The last attempt (now) failed: UEFN closed" in s2["reason"] and "baseline" in s2["reason"], "the failed-attempt message keeps its text and gets the same sentence")
print("OK")
