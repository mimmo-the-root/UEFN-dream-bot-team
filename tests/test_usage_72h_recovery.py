#!/usr/bin/env python3
"""T-737: a damaged usage-72h.json (zero bytes after a power cut) must not stop the 72 hour counting. Fake home folder, no network."""
import os, sys, json, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOME = tempfile.mkdtemp(prefix="usage72-")
os.environ["DREAM_ROUTER_HOME"] = HOME
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
import dream_router as dr
dr.HOME = HOME
dr.record_run = lambda *a, **k: None
bad = []
def check(n, c):
    print(("ok    " if c else "FAIL  ") + n)
    if not c: bad.append(n)
open(os.path.join(HOME, "usage-72h.json"), "wb").write(b"\0" * 4096)   # what the real file looked like
dr.record_usage("groq", "m1", 100, 20)
dr.record_usage("groq", "m1", 50, 10, ok=False)
dr.record_usage("kilo", "k:free", 7, 3)
r = json.load(open(os.path.join(HOME, "usage-72h.json")))
b = list(r["groq/m1"]["hours"].values())[0]
check("the 72 hour file counts again: 2 requests, 1 error, 150 in, 30 out", b[:4] == [150, 30, 2, 1])
check("a second provider is counted", "kilo/k:free" in r)
check("the damaged file is kept aside, not deleted", any(n.startswith("usage-72h.json.bad-") and os.path.getsize(os.path.join(HOME, n)) == 4096 for n in os.listdir(HOME)))
rows = dr.recent_models()
check("the Models list shows both models", {x["model"] for x in rows} >= {"m1", "k:free"})
# a file that is only locked/unreadable must not be moved or emptied
orig = dr._read_json
def locked(name, default, keep=False):
    if name == "usage-72h.json":
        e = dr.StateReadError(name); e.corrupt = False; raise e
    return orig(name, default, keep)
dr._read_json = locked
before = open(os.path.join(HOME, "usage-72h.json"), "rb").read()
dr.record_usage("groq", "m1", 1, 1)
dr._read_json = orig
check("a locked file is left untouched", open(os.path.join(HOME, "usage-72h.json"), "rb").read() == before)
print("FAILED: %s" % bad if bad else "ALL PASS"); sys.exit(1 if bad else 0)
