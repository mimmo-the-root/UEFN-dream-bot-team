#!/usr/bin/env python3
"""KEEPER-4: candidate order, growing delay, 404/410 becomes permanent until relisted, paid flag worked out on every read.
Fake providers only: nothing here calls the network."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_catalog as mc  # noqa: E402
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402
import router_select as rs  # noqa: E402

mk.mh.router_table = lambda p=None: p or {}
mk.mh.router_keys = lambda k=None: k or {}
H = 3600
NOW = 1_800_000_000.0
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


# 3a. order: never tested, working to refresh (oldest first), failed; permanent never
s = {}
mh.ensure(s, "a", "new1")
mh.record_result(s, "a", "w_old", {"ok": True}, NOW - 5 * 86400)
mh.record_result(s, "a", "w_new", {"ok": True}, NOW - 2 * 86400)
mh.record_result(s, "a", "f_old", 503, NOW - 4 * 86400)
mh.record_result(s, "a", "paid", 402, NOW - 9 * 86400)
for _ in range(3):
    mh.record_result(s, "a", "gone", 404, NOW - 9 * 86400)
order = [r["model"] for r in mh.due(s, NOW)]
check("order: new, working oldest first, then failed", order == ["new1", "w_old", "w_new", "f_old"], str(order))
check("permanent (402 and gone three times) are never due", "paid" not in order and "gone" not in order)

# 3b. the delay doubles at every failure, 1 h up to 24 h (an unknown error used to stay at 1 h for ever)
s = {}
steps = [mh.record_result(s, "p", "m", "weird", NOW)["next_test"] - NOW for _ in range(7)]
check("1h doubled at each failure up to 24h", steps == [H, 2 * H, 4 * H, 8 * H, 16 * H, 24 * H, 24 * H], str(steps))
for _ in range(14):
    r = mh.record_result(s, "p", "m", "weird", NOW)
check("after 21 failures the delay is 24h, not 1h", r["fail_streak"] == 21 and r["next_test"] - NOW == 24 * H)
check("a 400 answer is an ordinary failure with growing delay", mh.classify(400)[1] == "other")

# 3c. 404 / 410 three times in a row: permanent until the sweep lists it again
s = {}
a = mh.record_result(s, "p", "g", 404, NOW)
b = mh.record_result(s, "p", "g", 410, NOW)
check("404 then 410: still retried, delay grows", not b["permanent"] and a["error_class"] == b["error_class"] == "gone_404" and b["next_test"] - NOW == 2 * H)
c = mh.record_result(s, "p", "g", 404, NOW)
check("third gone in a row: permanent, no next test", c["permanent"] is True and c["next_test"] is None and mh.due(s, NOW + 99 * 86400) == [])
s2 = {}
mh.record_result(s2, "p", "g", 404, NOW)
mh.record_result(s2, "p", "g", 404, NOW)
mh.record_result(s2, "p", "g", 503, NOW)
r = mh.record_result(s2, "p", "g", 404, NOW)
check("404, 404, other, 404 is not three in a row", not r["permanent"] and r["gone_streak"] == 1)
mh.record_result(s, "p", "paid", 402, NOW)
back = mh.relist(s, "p", ["g", "paid", "other"], NOW + 5)
check("the sweep listing it again brings a gone model back", back == 1 and s["p/g"]["permanent"] is False and s["p/g"]["state"] == "untested"
      and mh.due(s, NOW + 10)[0]["model"] == "g")
check("a paid (402) permanent model is not brought back", s["p/paid"]["permanent"] is True)
check("a model the sweep does not list stays permanent", mh.relist({"p/x": dict(mh.ensure({}, "p", "x"), permanent=True, error_class="gone_404")}, "p", ["y"], NOW) == 0)

# 3d. the keeper keeps the HTTP status (it was lost: every 404 was stored as "other" and retried every hour)
base = tempfile.mkdtemp(prefix="keeper-cand-")
lab = os.path.join(base, "Claude")
os.makedirs(os.path.join(lab, "logs"))
data = os.path.join(base, "data")
os.makedirs(data)
cat = os.path.join(data, "c.json")
json.dump({"kilo": {"models": ["m:free"]}}, open(cat, "w"))
paths = {"health": os.path.join(data, "h.json"), "state": os.path.join(data, "s.json"), "catalog": cat,
         "activity": os.path.join(lab, "logs", "a.jsonl"), "decision": os.path.join(lab, "logs", "d.jsonl")}
calls = []
for i in range(5):
    mk.run_once(lab=lab, paths=paths, settings=dict(mk.DEFAULT_SETTINGS, spacing_min=0), catalog=mk.catalog_entries(cat),
                caller=lambda p, m, t: (calls.append(m) or {"status": 404}), now=NOW + i * 4 * 86400, standalone=True)
rec = mh.load(paths["health"])["kilo/m:free"]
check("a 404 from the keeper is stored as gone_404, not other", rec["error_class"] == "gone_404", str(rec))
check("three 404 in a row: permanent, and the keeper stops calling it", rec["permanent"] is True and len(calls) == 3, str(len(calls)))

# 4. paid worked out on every read
check("groq gpt-oss-120b is free", mc.price_class("groq", "openai/gpt-oss-120b")[0] == "free")
check("ollama is paid", mc.price_class("ollama", "qwen3-coder:480b")[0] == "paid")
check("a model with no data is unknown", mc.price_class("groq", "orpheus-v1-english")[0] == "unknown")
check("listing price above zero is paid, zero is free", mc.price_class("x", "m", {}, {"paid": True})[0] == "paid" and mc.price_class("x", "m", {}, {"price": "free"})[0] == "free")
check("catalog paid wins over a free-looking listing", mc.price_class("ollama", "qwen3", None, {"price": "free"})[0] == "paid")
check("the old stored flag is ignored: groq gpt-oss with paid=True is not paid", rs.is_paid({"provider": "groq", "model": "openai/gpt-oss-120b", "paid": True}) is False)
check("ollama is paid without any stored flag", rs.is_paid({"provider": "ollama", "model": "qwen3-coder:480b"}) is True)
free, why = mk.is_free("groq", "openai/gpt-oss-120b", mc.entry_for("groq"))
check("the keeper accepts groq gpt-oss-120b", free is True, why)
free, why = mk.is_free("groq", "orpheus-v1-english", mc.entry_for("groq"))
check("the keeper refuses a model with no price data", free is False and why.startswith("unknown"), why)
calls = []
json.dump({"mystery": {"models": ["no-data-model"]}}, open(cat, "w"))
os.remove(paths["health"])
res = mk.run_once(lab=lab, paths=paths, settings=dict(mk.DEFAULT_SETTINGS, spacing_min=0), catalog=mk.catalog_entries(cat),
                  caller=lambda p, m, t: (calls.append(m) or {"ok": True, "text": "OK\n5\n1,2,3"}), now=NOW, standalone=True)
check("an unknown model is never called", calls == [] and res.get("probe") is None)

# 2. shipping: update-my-profile.cmd copies the keeper and every module it imports; a clean profile finds the script
import re
import shutil
import subprocess
cmd = open(os.path.join(ROOT, "update-my-profile.cmd"), encoding="utf-8", errors="replace").read()
m = re.search(r"for %%F in \(([^)]*model_keeper\.py[^)]*)\) do copy", cmd)
shipped = m.group(1).split() if m else []
d = re.search(r"for %%F in \(([^)]*provider-catalog\.json[^)]*)\) do", cmd)
shipped_data = d.group(1).split() if d else []
need, stack = set(), ["model_keeper", "model_sweep"]
while stack:
    name = stack.pop()
    f = os.path.join(ROOT, "tools", name + ".py")
    if name in need or not os.path.isfile(f):
        continue
    need.add(name)
    stack += re.findall(r"^\s*(?:import|from)\s+([A-Za-z_]\w*)", open(f, encoding="utf-8").read(), re.M)
check("the profile script ships every module the keeper imports", {n + ".py" for n in need} <= set(shipped), str({n + ".py" for n in need} - set(shipped)))
check("the profile script ships the catalog the keeper reads", "provider-catalog.json" in shipped_data, str(shipped_data))
sim = os.path.join(ROOT, "data", "sim-profile-candidates")   # inside the kit project, not in Temp
shutil.rmtree(sim, ignore_errors=True)
prof = os.path.join(sim, ".claude")   # a stand-in for ~/.claude
os.makedirs(os.path.join(prof, "kit-template", "tools"))
os.makedirs(os.path.join(prof, "kit-template", "data"))
for f in shipped:
    shutil.copyfile(os.path.join(ROOT, "tools", f), os.path.join(prof, "kit-template", "tools", f))
for f in shipped_data:
    if os.path.isfile(os.path.join(ROOT, "data", f)):
        shutil.copyfile(os.path.join(ROOT, "data", f), os.path.join(prof, "kit-template", "data", f))
proj = os.path.join(sim, "project")
os.makedirs(os.path.join(proj, "Claude", "config"))
os.makedirs(os.path.join(proj, "Claude", "logs"))
json.dump({"pipeline": {"enabled": False}}, open(os.path.join(proj, "Claude", "config", "kit-settings.json"), "w"))   # no model_keeper block, no tools folder
probe = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import model_keeper, model_sweep, model_route; "
                        "print(model_keeper.mc.CATALOG_PATH); print(len(model_keeper.catalog_entries(model_keeper.mc.CATALOG_PATH)))",
                        os.path.join(prof, "kit-template", "tools")], capture_output=True, text=True)
check("a clean profile imports the keeper and reads its catalog", probe.returncode == 0 and "kit-template" in probe.stdout and int(probe.stdout.split()[-1]) > 0, probe.stderr[-300:] + probe.stdout)
ps = shutil.which("powershell")
if ps:
    env = dict(os.environ, USERPROFILE=sim)
    os.makedirs(os.path.join(proj, "Claude", "hooks"))   # the starter as an installed project has it, far from the kit's tools folder
    hook = os.path.join(proj, "Claude", "hooks", "ensure-keeper.ps1")
    shutil.copyfile(os.path.join(ROOT, "project-template", "Claude", "hooks", "ensure-keeper.ps1"), hook)
    out = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", hook, "-ProjectDir", proj, "-Resolve"], capture_output=True, text=True, env=env)
    check("ensure-keeper.ps1 finds the shipped script on a clean profile (no model_keeper.script)", out.stdout.strip().endswith(os.path.join("kit-template", "tools", "model_keeper.py")), out.stdout + out.stderr)
    open(os.path.join(proj, "Claude", "KEEPER-STOP"), "w").close()
    out = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", hook, "-ProjectDir", proj, "-Resolve"], capture_output=True, text=True, env=env)
    check("KEEPER-STOP still wins", out.stdout.strip() == "")
shutil.rmtree(sim, ignore_errors=True)

# 5. a model the sweep found (not in the catalog) is called at its provider's address, not with "no base_url"
json.dump({"kilo": {"base_url": "https://example.invalid/v1", "auth": {"type": "keyless"}, "models": ["listed:free"]}}, open(cat, "w"))
os.remove(paths["health"])
store = {}
mh.record_result(store, "kilo", "found-by-sweep:free", {"ok": True}, NOW - 5 * 86400)   # working, from the sweep, not in the catalog
mh.record_result(store, "kilo", "listed:free", {"ok": True}, NOW + 40 * 86400)   # the catalog model was just tested: not due
mh.save(paths["health"], store)
seen = []
entries = mk.catalog_entries(cat)
real = mk.http_caller(entries, providers={}, keys={})
mk.urllib.request.urlopen = lambda req, timeout=0: (_ for _ in ()).throw(mk.urllib.error.HTTPError(req.full_url, 404, "x", None, None))
res = mk.run_once(lab=lab, paths=paths, settings=dict(mk.DEFAULT_SETTINGS, spacing_min=0), catalog=entries,
                  caller=lambda p, m, t: (seen.append(m) or real(p, m, t)), now=NOW + 40 * 86400, standalone=True)
rec = mh.load(paths["health"])["kilo/found-by-sweep:free"]
check("a model from the sweep (not in the catalog) is really called", seen == ["found-by-sweep:free"] and rec["error_class"] == "gone_404", str(rec))

if fails:
    print("FAILED:", fails)
    sys.exit(1)
print("ALL PASS")
