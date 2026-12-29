"""T-894: after a UEFN change the background map refresh also cleans the recipes (renames, to-replay list), with no manual step.
No editor and no real recipes file: the cleanup runner is a stub."""
import json, os, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import mcp_map as m  # noqa: E402
ok = lambda c, msg: (print(("PASS " if c else "FAIL ") + msg), c or sys.exit(1))

d, proj = tempfile.mkdtemp(), tempfile.mkdtemp()
calls, code = [], [0]
catalog = os.path.join(proj, "recipes.json")
open(catalog, "w").write("{}")
installed = m.installed_recipes
ok(os.path.expanduser("~") in installed() and not installed().startswith(ROOT + os.sep), "only the installed catalog is ever rewritten, never the kit's own")
m.installed_recipes = lambda: catalog
def run(argv):
    calls.append(argv)
    return code[0]
def save(n, extra=""):
    json.dump({"tools": {"A.B/T%d%s" % (i, extra): {} for i in range(n)}}, open(os.path.join(d, "latest.json"), "w"))

save(m.MIN_TOOLS_FOR_CLEANUP - 1)
m.clean_recipes(proj, d, run)
ok(not calls, "a short (partial) map never touches the recipes")
save(m.MIN_TOOLS_FOR_CLEANUP)
code[0] = 3
m.clean_recipes(proj, d, run)
ok(calls == [["--apply", "--project", proj, "--dir", d, "--recipes", catalog]], "a new map runs the cleanup with its backup (--apply)")
code[0] = 0
m.clean_recipes(proj, d, run)
ok(len(calls) == 2, "a cleanup that did not finish is tried again")
m.clean_recipes(proj, d, run)
ok(len(calls) == 2, "the same tool list is cleaned once")
open(catalog, "w").write('{"back": 1}')
m.clean_recipes(proj, d, run)
ok(len(calls) == 3, "a catalog changed by a kit update is cleaned again")
calls.pop()
save(m.MIN_TOOLS_FOR_CLEANUP, "x")
m.clean_recipes(proj, d, run)
ok(len(calls) == 3, "a changed tool list is cleaned again")
m.clean_recipes(None, d, run)
ok(len(calls) == 3, "without a project nothing is touched")
def boom(argv):
    raise RuntimeError("x")
save(m.MIN_TOOLS_FOR_CLEANUP, "y")
m.clean_recipes(proj, d, boom)
ok(True, "a failing cleanup never breaks the refresh")
src = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp_map.py"), encoding="utf-8").read()
ok('"--project"' in src.split("def session_check", 1)[1].split("\ndef ", 1)[0], "the session-start refresh passes the project")
open(catalog, "w").write(json.dumps({"V.Device/Place%d" % i: {"status": "proven"} for i in range(3)}))
n = len(calls)
save(m.MIN_TOOLS_FOR_CLEANUP, "z")
m.clean_recipes(proj, d, run)
ok(len(calls) == n, "a map that lost a whole toolset the recipes use is partial: the recipes are not touched")
json.dump({"tools": dict({"A.B/T%d" % i: {} for i in range(m.MIN_TOOLS_FOR_CLEANUP)}, **{"V.Device/Other": {}})}, open(os.path.join(d, "latest.json"), "w"))
m.clean_recipes(proj, d, run)
ok(len(calls) == n + 1, "with the toolset there, moved tools are cleaned")
import recipes_map as rm  # noqa: E402
book = {"V.Device/A": 1, "W.Ui/Read": 2}
rows = [{"key": "V.Device/A", "new_key": None, "state": "gone"}, {"key": "W.Ui/Read", "new_key": None, "state": "unchanged"}]
ok(rm.apply_renames(book, rows)[0] == book, "owner 2026-12-29: recipes are kept, also when their tool is not in the list")
print("ALL PASS")
