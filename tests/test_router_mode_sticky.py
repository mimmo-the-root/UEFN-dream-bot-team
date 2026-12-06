"""A routing.json that is locked/half-written for a moment must not turn the chosen mode into the default 'auto' (MIXED)."""
import os, sys, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
import dream_router as dr

def check(what, ok):
    print(("PASS " if ok else "FAIL ") + what)
    assert ok, what

p = os.path.join(home, "routing.json")
json.dump({"enabled": True, "mode": "free"}, open(p, "w"))
check("reads free", dr.settings()["mode"] == "free")

orig = dr._read_json
def locked(name, default, keep=False):
    if name == "routing.json":
        e = dr.StateReadError(name); e.corrupt = False; raise e
    return orig(name, default, keep)
dr._read_json = locked
check("a locked file keeps free, not auto", dr.settings()["mode"] == "free")
dr._read_json = orig

open(p, "w").write("{not json")
check("a damaged file keeps the last good mode", dr.settings()["mode"] == "free")
print("ok router_mode_sticky")
