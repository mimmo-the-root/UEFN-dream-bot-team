"""T-859: the Models page totals add up. The page's own count functions are run in node with fake data: working + failing + paid +
needs key + untested = the total in the top line, over the providers shown there only. Skips when node is not installed."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
node = shutil.which("node")
if not node:
    print("ok model_totals (skipped: node not installed)")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402

store = {
    "a": {"provider": "p", "model": "w", "state": "working"},
    "b": {"provider": "p", "model": "f", "state": "failing", "error_class": "timeout"},
    "c": {"provider": "p", "model": "paid", "state": "failing", "error_class": "paid_402"},
    "d": {"provider": "p", "model": "key", "state": mh.NEEDS_KEY_STATE},
    "e": {"provider": "p", "model": "removed", "state": "failing"},
}
listed = mh.listed_counts(store, "p", {"w", "f", "paid", "key", "never"})
assert listed == {"listed": 5, "working": 1, "failing": 1, "paid": 1, "needs_key": 1, "untested": 1}, listed

page = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-models.html"), encoding="utf-8").read()
funcs = page[page.index("function provCounts("):page.index("function renderAvail(")]
hps = {"p": dict(listed, overdue=2, next_retest=None), "gone": {"working": 9, "failing": 9, "overdue": 9}}
shown = [{"name": "p", "models_count": 7}, {"name": "nolist", "models_count": 3}, {"name": "uncounted"}]
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(funcs + "console.log(JSON.stringify(healthTotals(%s,%s)))" % (json.dumps(shown), json.dumps(hps)))
r = subprocess.run([node, f.name], capture_output=True, text=True)
os.unlink(f.name)
assert r.returncode == 0, r.stderr
t = json.loads(r.stdout)
assert t["n"] == 8 == t["w"] + t["f"] + t["p"] + t["k"] + t["u"], t
assert (t["w"], t["f"], t["p"], t["k"], t["u"], t["overdue"]) == (1, 1, 1, 1, 4, 2), t
print("ok model_totals")
