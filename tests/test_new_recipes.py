import os
"""The "Editor tools" tab counts the recipes proven since the last release; a held one does not go out."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tools")); sys.path.insert(0, os.path.join(R, "project-template", "Claude", "hooks"))
import new_recipes as N
import recipes_status as RS
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
now = {"a": {"status": "proven"}, "b": {"status": "proven"}, "c": {"status": "unverified"}, "d": {"status": "proven"}}
old = {"a": {"status": "proven"}, "b": {"status": "unverified"}, "c": {"status": "unverified"}}
ok(N.new_since(now, old) == {"b": "unverified", "d": "unverified"}, "new = proven now, not proven at the last release")
ok(RS.to_release(["x"], {"new": {"b": "unverified"}}) == ["b", "x"], "the tab adds the local ones and the ones already in the kit")
ok(RS.to_release(["x"], None) == ["x"], "no release file: only the local ones")
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks", "agent-console-skills.html"), encoding="utf-8").read()
ok(not [l for l in html.split("\n") if "pd.maintainer" in l and "mt=" in l], "loadMcp does not hide the translation function mt()")
ok('<details id="mcpRec"' in html and "__mcpRecOpen" in html, "the new recipes list opens and closes and stays as left")
ok(RS.unknown_tools(["Ed.Sub/Get", "Ed/Set", "New.Sub/Go"], {"Ed/Get", "Ed/Set"}) == ["New.Sub/Go"], "a tool is new only if the kit knows neither spelling")
print("new recipes tests OK")
