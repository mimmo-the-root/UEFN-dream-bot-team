"""The console server does `import problems_summary` from the hooks folder; the module lived only in tools/, so the Problems list was empty on the PC."""
import os, sys, tempfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
assert os.path.isfile(os.path.join(hooks, "problems_summary.py")), "problems_summary.py missing in project-template/Claude/hooks"
sys.path.insert(0, hooks)
import problems_summary as p
d = tempfile.mkdtemp()
open(os.path.join(d, "PROBLEMS-FROM-COD.md"), "w").write("# h\n2026-11-25 15:41 | integrate | r1/pkg-351 | tests failed | x | NONE\n")
r = p.summarize(d)
assert r["files"]["PROBLEMS-FROM-COD.md"]["items"], r
print("PASS problems_summary importable from the hooks folder")
