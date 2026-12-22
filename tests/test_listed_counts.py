#!/usr/bin/env python3
"""KEEPER-7: the Models page counts only the models in the provider's CURRENT list: working + not working + untested == listed,
no max(0, ...), records that left the list are kept in the table but not counted. Fake data in temp folders only."""
import importlib.util
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOME = tempfile.mkdtemp(prefix="listed-router-")
os.environ["DREAM_ROUTER_HOME"] = HOME
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
import model_health as mh  # noqa: E402
import dream_router as dr  # noqa: E402

dr.HOME = HOME
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


# a provider list of 10, a table with 14 records: 4 of them left the list
LISTED = ["m%d" % i for i in range(10)] + ["models/gemini-x"]
store = {}
for i, state in enumerate(["working", "working", "failing", "failing", "failing", "untested-needs-key"]):
    store["p/m%d" % i] = {"provider": "p", "model": "m%d" % i, "state": state, "error_class": "other" if state == "failing" else ""}
store["p/gemini-x"] = {"provider": "p", "model": "models/gemini-x", "state": "failing", "error_class": "other"}   # recorded with the prefix, listed with it too
for i in range(20, 24):
    store["p/m%d" % i] = {"provider": "p", "model": "m%d" % i, "state": "failing", "error_class": "gone_404"}   # no longer listed
store["q/m0"] = {"provider": "q", "model": "m0", "state": "working"}                                          # another provider: never counted
ids = {mh._norm_id(i) for i in LISTED}
c = mh.listed_counts(store, "p", ids)
check("working + failing + untested == listed", c["working"] + c["failing"] + c["needs_key"] + c["untested"] == c["listed"] == 11, str(c))
check("2 working, 4 failing (the prefixed one included), 1 needs key, the rest untested (no record counts as untested)",
      (c["working"], c["failing"], c["needs_key"], c["untested"]) == (2, 4, 1, 4), str(c))
check("records that left the list stay in the table but are not counted", len(store) == 12 and c["failing"] == 4)

# the router writes the current list, and reads it for its own counts
dr.STATE.setdefault("perf", {})
dr.STATE["perf"].update({"p/m0": {"ok": 1}, "p/m1": {"ok": 2}, "p/gone": {"ok": 3}, "p/m2": {"fail": 1}, "p/gone2": {"fail": 5}})
dr.STATE["bad"] = {}
dr._scan_model_status = lambda name, s: (set(), set())
ids_written = dr._note_list("p", LISTED + ["m0"])   # a duplicate and a "models/" prefix are cleaned
lists = mh.read_lists(HOME)
check("lists.json holds the current list, once each, without the models/ prefix", sorted(lists.get("p", [])) == sorted(ids) and len(ids_written) == 11, str(lists))
n_ok, n_bad, n_untested = dr._model_counts("p", 99, {})
check("router counts: only listed models, untested is exact", (n_ok, n_bad, n_untested) == (2, 1, 8) and n_ok + n_bad + n_untested == 11, str((n_ok, n_bad, n_untested)))
dr.STATE["lists"].pop("p")
check("after a restart the router reads lists.json", dr._current_ids("p") == ids)

# the console view uses the same rule
hooks = os.path.join(ROOT, "project-template", "Claude", "hooks")
tmp = tempfile.mkdtemp(prefix="listed-console-")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
spec = importlib.util.spec_from_file_location("console_server_l", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(srv)
sys.argv = saved
srv.PROJECT_DIR = tmp
os.makedirs(os.path.join(tmp, "data"))
os.environ["DREAM_HEALTH_PATH"] = os.path.join(tmp, "data", "model-health.json")   # the console reads the one per-machine store; point it at the fake one
mh.save(os.environ["DREAM_HEALTH_PATH"], store)
view = srv._model_health_view()
row = [r for r in view["providers"] if r["provider"] == "p"][0]
check("the console row: working + failing + untested == listed", row["working"] + row["failing"] + row["needs_key"] + row["untested"] == row["listed"] == 11, str(row))
check("the console error breakdown ignores records that left the list", row["errors"] == {"other": 4}, str(row["errors"]))
check("a provider with no list yet keeps the old counts and has no 'listed'", [r for r in view["providers"] if r["provider"] == "q"][0].get("listed") is None)

# OpenRouter-like: 441 listed, 449 records (2 working + 447 failing), 8 of them not in the list
big_store = {}
listed = ["or/m%d" % i for i in range(441)]
for i in range(2):
    big_store["openrouter/" + listed[i]] = {"provider": "openrouter", "model": listed[i], "state": "working"}
for i in range(2, 441 - 60):
    big_store["openrouter/" + listed[i]] = {"provider": "openrouter", "model": listed[i], "state": "failing", "error_class": "other"}
for i in range(8):
    big_store["openrouter/old%d" % i] = {"provider": "openrouter", "model": "old%d" % i, "state": "failing", "error_class": "gone_404"}
cc = mh.listed_counts(big_store, "openrouter", set(listed))
check("OpenRouter-like: the three counts add up to the 441 listed models", cc["working"] + cc["failing"] + cc["untested"] == 441 == cc["listed"] and cc["failing"] == 379 - 0 and cc["untested"] == 60, str(cc))

# the page uses them
page = open(os.path.join(hooks, "agent-console-models.html"), encoding="utf-8").read()
check("the page takes the listed counts and has no Math.max(0, n-o-b)", "hp.listed" in page and "Math.max(0,n-o-b)" not in page)

if fails:
    print("FAILED:", fails)
    sys.exit(1)
print("ALL PASS")
