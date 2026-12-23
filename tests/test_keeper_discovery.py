#!/usr/bin/env python3
"""KEEPER-5: the keeper loop reads provider model lists (never a model call), registers new free text models as never tested,
and the Models page shows one status line. Fake lists only; a clean profile is simulated inside the kit (data/sim-profile-discovery, its own: steps run in parallel), then removed."""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_keeper as mk  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def item(mid, inp=("text",), out=("text",), price="0", **extra):
    row = {"id": mid, "architecture": {"input_modalities": list(inp), "output_modalities": list(out)},
           "pricing": {"prompt": price, "completion": price}}
    row.update(extra)
    return row


LISTING = [
    item("a/free-one:free"), item("a/free-two:free"), item("a/zero-price"),                       # free text
    item("a/vision-free:free", inp=("text", "image", "video")),                                     # image/video IN, text out: still text
    item("g/music", inp=("text",), out=("text", "audio")),                                           # price zero but audio out: not text
    item("g/image-gen:free", out=("image", "text")),
    item("a/paid-text", price="0.000002"),                                                          # paid
    {"id": "a/no-modality:free", "pricing": {"prompt": "0", "completion": "0"}},                    # no modality field: doubt, not registered
    "a/plain-string-id:free",                                                                       # a bare id: no signals at all
    item("a/old-style", price="0", **{}),
]
LISTING[-1]["architecture"] = {"modality": "text+image->text"}

# 1. the rules on one listing
store = {}
listed, free_text, registered = mk.discover_provider("kilo", {"base_url": "https://x.invalid/v1", "auth": {"type": "keyless"}}, LISTING, store, 100.0)
names = sorted(k.split("/", 1)[1] for k in store)
check("registers every free model, paid and conflicting ones not (T-783: non-text ones too, marked non_text)", names == ["a/free-one:free", "a/free-two:free", "a/no-modality:free", "a/old-style", "a/vision-free:free", "a/zero-price", "g/image-gen:free", "g/music"], str(names))
check("only models proven text are free text; the rest are marked non_text", sorted(k.split("/", 1)[1] for k, r in store.items() if r.get("non_text")) == ["a/no-modality:free", "g/image-gen:free", "g/music"])
check("counts: 9 dict rows listed, 5 free text, 8 new", (listed, free_text, registered) == (9, 5, 8), str((listed, free_text, registered)))
check("new models are never tested and due at once", all(r["state"] == "untested" and r["tests_count"] == 0 for r in store.values()))
check("paid and bare ids are not registered",
      not any(n in store_keys for store_keys in [" ".join(store)] for n in ("paid-text", "plain-string")))

# 1b. KEEPER-6: signals that disagree are not registered, unless the catalog's :free / free_patterns settles it
cat_entry = {"base_url": "https://x.invalid/v1", "auth": {"type": "keyless"}, "free_patterns": ["^known/"]}
CONFLICT = [
    item("c/zero-and-isfree", isFree=True),                    # agree: price zero + isFree true -> registered
    item("c/zero-no-flag"),                                     # price zero, no isFree field: only one signal -> registered
    item("c/zero-but-not-free", isFree=False),                  # price zero but isFree false -> left out
    item("c/not-free-flag:free", isFree=False),                 # the :free suffix settles it -> registered
    item("known/rule-model", isFree=False),                     # a catalog free_patterns rule settles it -> registered
    item("c/free-flag-but-priced", price="0.000001", isFree=True),   # isFree true but a price above zero -> left out
]
store = {}
listed, free_text, registered = mk.discover_provider("kilo", cat_entry, CONFLICT, store, 100.0)
names = sorted(k.split("/", 1)[1] for k in store)
check("conflicting signals are not registered; agreeing ones, :free and free_patterns are",
      names == ["c/not-free-flag:free", "c/zero-and-isfree", "c/zero-no-flag", "known/rule-model"], str(names))

# 2. the loop in a clean profile: no keys, no health data. Run from the shipped module folder, as another user would
sim = os.path.join(ROOT, "data", "sim-profile-discovery")
shutil.rmtree(sim, ignore_errors=True)
prof = os.path.join(sim, ".claude", "kit-template")
os.makedirs(os.path.join(prof, "tools"))
os.makedirs(os.path.join(prof, "data"))
cmd = open(os.path.join(ROOT, "update-my-profile.cmd"), encoding="utf-8", errors="replace").read()
files = re.search(r"for %%F in \(([^)]*model_keeper\.py[^)]*)\) do copy", cmd).group(1).split()
for f in files:
    shutil.copyfile(os.path.join(ROOT, "tools", f), os.path.join(prof, "tools", f))
shutil.copyfile(os.path.join(ROOT, "data", "provider-catalog.json"), os.path.join(prof, "data", "provider-catalog.json"))
lab = os.path.join(sim, "project", "Claude")
os.makedirs(os.path.join(lab, "logs"))
os.makedirs(os.path.join(lab, "config"))
os.makedirs(os.path.join(sim, "project", "data"))
router = os.path.join(sim, "router")
os.makedirs(router)
json.dump(LISTING, open(os.path.join(sim, "kilo-listing.json"), "w"))
runner = r'''
import json, os, sys, time
sys.path.insert(0, sys.argv[1])
import model_keeper as mk
mk.mh.router_table = lambda p=None: p or {}      # a clean profile: no router table, no keys
mk.mh.router_keys = lambda k=None: k or {}
mk.mh.read_key = lambda name: None
lab, listing = sys.argv[2], json.load(open(sys.argv[3]))
reads, calls = [], []
def list_fn(provider, entry):
    reads.append(provider)
    return listing if provider == "kilo" else []
def caller(provider, model, prompt):
    calls.append((provider, model))
    return {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 3}
t = [1_800_000_000.0]
clock = lambda: t[0]
sleep = lambda s: t.__setitem__(0, t[0] + max(s, 0.001))
code = mk.loop(lab, interval_min=10, max_cycles=1, caller=caller, sleep=sleep, clock=clock, router=sys.argv[4], log=lambda m: None, list_fn=list_fn)
v = mk.view(lab, clock())
h = json.load(open(os.path.join(os.path.dirname(lab), "data", "model-health.json")))
print(json.dumps({"code": code, "reads": reads, "calls": calls, "states": sorted(r["state"] for r in h.values()), "discovered": sum(1 for r in h.values() if r.get("discovered")),
                  "line": v["discovery"]["text"], "keeper": v["text"]}))
'''
paths_arg = os.path.join(prof, "tools")
proc = subprocess.run([sys.executable, "-I", "-c", runner, paths_arg, lab, os.path.join(sim, "kilo-listing.json"), router], capture_output=True, text=True,
                      env=dict(os.environ, DREAM_HEALTH_PATH=os.path.join(sim, "project", "data", "model-health.json")))
try:
    res = json.loads(proc.stdout.strip().splitlines()[-1])
except Exception:
    res = {}
check("the clean profile runs the loop", proc.returncode == 0 and res.get("code") == 0, proc.stderr[-400:])
check("it read only the Kilo list (the one provider that needs no key)", res.get("reads") == ["kilo"], str(res.get("reads")))
check("8 free models registered (5 text, 3 non-text never probed), one of them probed, the rest still never tested",
      res.get("discovered") == 8 and len(res.get("calls", [])) == 1 and res["states"].count("working") == 1, str(res))
check("the probe is a model of the list, never a paid or non-text one", res.get("calls") and res["calls"][0][1] in ("a/free-one:free", "a/free-two:free", "a/old-style", "a/vision-free:free", "a/zero-price", "recursive/flint-v1.1:free"), str(res.get("calls")))
line = res.get("line", "")
check("status line, no key: checked / found / working, and the key hint",
      re.match(r"^Discovering free models: \d+ of 5 checked, \d+ working\. Add a provider key to find more$", line) is not None, line)
check("no key value was printed", "KEY" not in proc.stdout.upper().replace("KEEPER", "") or "=" not in proc.stdout)

# 3. the page has the line and the console serves it
page = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-models.html"), encoding="utf-8").read()
check("the Models page has the discovery line element and fills it", 'id="discoveryLine"' in page and "d.discovery" in page)
srv = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"), encoding="utf-8").read()
check("the console state carries the keeper view (with discovery)", "mk.view(" in srv or "_model_keeper_state" in srv)
shutil.rmtree(sim, ignore_errors=True)
check("the simulated profile is removed", not os.path.exists(sim))

# 4. once a day, at start when nothing works, and on a new key
import tempfile
base = tempfile.mkdtemp(prefix="keeper-disc-")
lab2 = os.path.join(base, "Claude")
os.makedirs(os.path.join(lab2, "logs"))
data = os.path.join(base, "data")
os.makedirs(data)
cat = os.path.join(data, "c.json")
json.dump({"kilo": {"base_url": "https://x.invalid/v1", "auth": {"type": "keyless"}, "models": ["m:free"]},
           "needkey": {"base_url": "https://y.invalid/v1", "auth": {"type": "bearer", "key_env": "NEEDKEY_API_KEY"}, "key_env": "NEEDKEY_API_KEY", "models": ["n:free"]},
           "zenmux": {"base_url": "https://z.invalid/v1", "auth": {"type": "keyless"}, "models": ["z"]}}, open(cat, "w"))
paths = {"health": os.path.join(data, "h.json"), "state": os.path.join(data, "s.json"), "catalog": cat,
         "activity": os.path.join(lab2, "logs", "a.jsonl"), "decision": os.path.join(lab2, "logs", "d.jsonl")}
mk.mh.router_table = lambda p=None: p or {}
have = {}
mk.mh.router_keys = lambda k=None: dict(have)
mk.mh.read_key = lambda name: have.get(name)
reads = []
fl = lambda provider, entry: (reads.append(provider) or [item("%s/x:free" % provider)])
T = 1_800_000_000.0
mk.discover(lab2, paths, None, None, None, T, list_fn=fl)
check("first round: only the provider that needs no key; a paid provider is never read", reads == ["kilo"], str(reads))
mk.discover(lab2, paths, None, None, None, T + 3600, list_fn=fl)
check("the same day: not read again", reads == ["kilo"], str(reads))
have["NEEDKEY_API_KEY"] = "test-value"
mk.discover(lab2, paths, None, None, None, T + 7200, list_fn=fl)
check("a key added later: the next round reads that provider's list too", reads == ["kilo", "needkey"], str(reads))
mk.discover(lab2, paths, None, None, None, T + 86400 + 7300, list_fn=fl)
check("a day later: both are read again", reads == ["kilo", "needkey", "kilo", "needkey"], str(reads))
broken = []
def bad(provider, entry):
    broken.append(provider)
    raise OSError("403")
os.remove(paths["state"])
mk.discover(lab2, paths, None, None, None, T, list_fn=bad)
mk.discover(lab2, paths, None, None, None, T + 600, list_fn=bad)
check("a list that fails is not asked again for an hour", broken == ["kilo", "needkey"], str(broken))
mk.discover(lab2, paths, None, None, None, T + 3700, list_fn=bad)
check("then it is tried again", len(broken) == 4, str(broken))

if fails:
    print("FAILED:", fails)
    sys.exit(1)
print("ALL PASS")
