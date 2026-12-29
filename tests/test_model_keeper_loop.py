#!/usr/bin/env python3
"""KEEPER-1: the model keeper loop runs by itself, free models only, with a hard cap, a stop file, one process per project,
and the free router chain never holds deepseek or zenmux. Fake providers only: nothing here calls the network."""
import importlib.util
import json
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_keeper as mk  # noqa: E402

mk.mh.router_table = lambda p=None: p or {}   # never read the real router or its keys in a test
mk.mh.router_keys = lambda k=None: k or {}
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


class Clock:
    def __init__(self, t=1_800_000_000.0):
        self.t = t

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += max(s, 0.001)


def setup(catalog):
    base = tempfile.mkdtemp(prefix="keeper-loop-")
    lab = os.path.join(base, "Claude")
    os.makedirs(os.path.join(lab, "logs"))
    os.makedirs(os.path.join(lab, "config"))
    data = os.path.join(base, "data")
    os.makedirs(data)
    router = os.path.join(base, "router")
    os.makedirs(router)
    cat = os.path.join(data, "provider-catalog.json")
    json.dump(catalog, open(cat, "w"))
    paths = {"health": os.path.join(data, "h.json"), "state": os.path.join(data, "s.json"), "catalog": cat,
             "activity": os.path.join(lab, "logs", "cod-activity.jsonl"), "decision": os.path.join(lab, "logs", "model-keeper.jsonl")}
    return lab, paths, router


def run(lab, paths, router, calls, cycles=1, cap=None, interval=10, clock=None):
    clock = clock or Clock()

    def caller(provider, model, prompt):
        calls.append((provider, model))
        return {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 5}
    code = mk.loop(lab, interval_min=interval, max_cycles=cycles, cap=cap, caller=caller, sleep=clock.sleep, clock=clock,
                   router=router, log=lambda m: None, paths=paths)
    return code, clock


# 0. the heartbeat is written once per cycle, never every few seconds: a file in the project folder becomes a revision
lab, paths, router = setup({"a": ["m1:free"]})
beats, real_beat = [], mk.write_beat
mk.write_beat = lambda *a: (beats.append(a), real_beat(*a))
run(lab, paths, router, [], cycles=3)
mk.write_beat = real_beat
check("one heartbeat per waiting cycle", len(beats) == 2, "written %d times" % len(beats))

# 1. only free models are ever called: paid providers and paid ids are refused before any call
lab, paths, router = setup({"a": ["m1:free"], "zenmux": ["z-ai/glm-4.7-flash-free"], "deepseek": ["deepseek-flash"], "paidprov": ["gpt-4o"]})
calls = []
code, _ = run(lab, paths, router, calls, cycles=4)
check("the loop calls only the free model", code == 0 and calls and set(calls) == {("a", "m1:free")}, str(calls))
check("no paid provider is ever called", not any(p in ("zenmux", "deepseek", "paidprov") for p, _ in calls))

# 2. the cap: 100 in the code, a test run can only lower it
lab, paths, router = setup({"p%d" % i: ["m:free"] for i in range(140)})
calls = []
run(lab, paths, router, calls, cycles=140, cap=10000, interval=1)
check("the cap is 100 a day and the command cannot raise it", len(calls) == mk.MAX_DAILY_CALLS == 100, str(len(calls)))
lab, paths, router = setup({"p%d" % i: ["m:free"] for i in range(8)})
calls = []
run(lab, paths, router, calls, cycles=8, cap=3, interval=1)
check("a lower cap holds (3)", len(calls) == 3, str(len(calls)))

# 3. KEEPER-STOP: no start, no call, no lock left; and it is Claude/STOP that is not used
lab, paths, router = setup({"a": ["m1:free"]})
open(os.path.join(lab, "KEEPER-STOP"), "w").write("x")
calls = []
code, _ = run(lab, paths, router, calls)
check("KEEPER-STOP present: does not start", code == 0 and calls == [] and not os.path.isfile(mk.lock_path(lab)))
os.remove(os.path.join(lab, "KEEPER-STOP"))
open(os.path.join(lab, "STOP"), "w").write("x")   # the pipeline's file: the keeper ignores it
code, _ = run(lab, paths, router, calls)
check("Claude/STOP (the pipeline) does not stop the keeper", code == 0 and len(calls) == 1, str(calls))
# stop file appearing while it waits
lab, paths, router = setup({"a": ["m1:free"], "b": ["m2:free"]})
clock = Clock()
state = {"n": 0}
orig_sleep = clock.sleep


def sleep_then_stop(s):
    state["n"] += 1
    if state["n"] == 3:
        open(os.path.join(lab, "KEEPER-STOP"), "w").write("x")
    orig_sleep(s)
calls = []
code = mk.loop(lab, interval_min=10, max_cycles=None, caller=lambda p, m, t: (calls.append((p, m)) or {"ok": True, "text": "OK\n5\n1,2,3"}),
               sleep=sleep_then_stop, clock=clock, router=router, log=lambda m: None, paths=paths)
check("a KEEPER-STOP created while it waits ends the loop", code == 0 and len(calls) == 1 and not os.path.isfile(mk.lock_path(lab)), str(calls))

# 4. the router mode never stops the keeper, and in every mode it still picks only free models
for mode in ("paid", "mixed", "plan", "auto", "safe", "free"):
    lab, paths, router = setup({"a": ["m1:free"], "zenmux": ["z-ai/glm-4.7-flash-free"], "deepseek": ["deepseek-flash"], "paidprov": ["gpt-4o"]})
    json.dump({"mode": mode}, open(os.path.join(router, "routing.json"), "w"))
    calls = []
    code, _ = run(lab, paths, router, calls, cycles=3)
    check("router in %s mode: the loop runs and calls only the free model" % mode, code == 0 and calls and set(calls) == {("a", "m1:free")}, "%s %s" % (code, calls))
check("no code path refuses a router mode any more", not hasattr(mk, "ROUTER_REFUSED_MODES"))

# 5. one process per project
lab, paths, router = setup({"a": ["m1:free"]})
open(mk.lock_path(lab), "w").write(str(os.getppid()))   # a live process of this project holds the lock
calls = []
code, _ = run(lab, paths, router, calls)
check("a live lock: exit 3, no call", code == 3 and calls == [])
check("a lock that is not ours is left in place", os.path.isfile(mk.lock_path(lab)))
open(mk.lock_path(lab), "w").write("99999999")   # a dead process
code, _ = run(lab, paths, router, calls)
check("a dead lock is replaced", code == 0 and len(calls) == 1 and not os.path.isfile(mk.lock_path(lab)))
check("acquire_lock refuses a second taker", mk.acquire_lock(lab, pid=os.getppid()) and not mk.acquire_lock(lab, pid=os.getpid()))
mk.release_lock(lab, pid=os.getppid())

# 6. expired entries leave lockout.json and pauses.json at start
lab, paths, router = setup({"a": ["m1:free"]})
now = Clock.__init__.__defaults__[0]
json.dump({"x/old": now - 5000, "x/new": now + 5000}, open(os.path.join(router, "lockout.json"), "w"))
json.dump({"zai": now - 10, "gemini": now + 600}, open(os.path.join(router, "pauses.json"), "w"))
run(lab, paths, router, [])
lo, pa = json.load(open(os.path.join(router, "lockout.json"))), json.load(open(os.path.join(router, "pauses.json")))
check("expired lockout and pause entries are removed, the live ones stay", list(lo) == ["x/new"] and list(pa) == ["gemini"], "%s %s" % (lo, pa))

# 7. no "workers busy" gate in the loop
lab, paths, router = setup({"a": ["m1:free"]})
clock = Clock()
open(paths["activity"], "w").write(json.dumps({"ts": clock.t - 5}) + "\n")
calls = []
run(lab, paths, router, calls, clock=clock)
check("recent activity of the workers does not stop the loop", len(calls) == 1, str(calls))

# 8. spacing of two minutes per provider
lab, paths, router = setup({"a": ["m1:free", "m2:free"]})
clock = Clock()
times = []
code = mk.loop(lab, interval_min=1, max_cycles=3, caller=lambda p, m, t: (times.append(clock.t) or {"ok": True, "text": "OK\n5\n1,2,3"}),
               sleep=clock.sleep, clock=clock, router=router, log=lambda m: None, paths=paths)
check("two calls to one provider are at least 2 minutes apart", len(times) == 2 and times[1] - times[0] >= 120, str(times))

# 9. the switch: ON by default (KEEPER-4), writes enabled and KEEPER-STOP, nothing else
lab, paths, router = setup({"a": ["m1:free"]})
json.dump({"pipeline": {"enabled": True}, "model_keeper": {"interval_min": 10, "script": "s.py"}}, open(os.path.join(lab, "config", "kit-settings.json"), "w"))
check("on by default: no value means on", mk.read_keeper_settings(lab)["enabled"] is True)
mk.set_enabled(lab, True)
cfg = json.load(open(os.path.join(lab, "config", "kit-settings.json")))
check("switch on: enabled true, no KEEPER-STOP, other settings kept", cfg["model_keeper"]["enabled"] is True and cfg["pipeline"] == {"enabled": True} and cfg["model_keeper"]["script"] == "s.py" and not os.path.isfile(mk.stop_path(lab)))
mk.set_enabled(lab, False)
cfg = json.load(open(os.path.join(lab, "config", "kit-settings.json")))
check("switch off: enabled false and KEEPER-STOP created", cfg["model_keeper"]["enabled"] is False and os.path.isfile(mk.stop_path(lab)))
v = mk.view(lab)
check("the status line says off, last run, next, calls today of 100", v["enabled"] is False and "of 100" in v["text"] and v["cap"] == 100, v["text"])

# 10. the free router chain never holds deepseek or zenmux (the providers stay defined for the paid mode)
spec = importlib.util.spec_from_file_location("dream_router_t", os.path.join(ROOT, "user-level-hooks", "dream_router.py"))
dr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dr)
old = ["gemini", "zai", "nvidia", "openrouter", "kilo", "llm7", "groq", "ollama", "cohere", "airforce", "orcarouter", "cloudflare", "deepseek", "zenmux"]
check("the default chain has neither deepseek nor zenmux", not ({"deepseek", "zenmux"} & set(dr.DEFAULT_SETTINGS["chain"])) and len(dr.DEFAULT_SETTINGS["chain"]) == 12)
check("free_chain drops them from an old saved chain, order kept", dr.free_chain(old, dr.providers()) == old[:12])
check("deepseek and zenmux are still defined (paid mode, pinned model)", {"deepseek", "zenmux"} <= set(dr.providers()))

# 11. wiring: the template, the starter, the page and the console
rd = lambda *a: open(os.path.join(ROOT, *a), encoding="utf-8").read()
tpl = json.loads(rd("project-template", "Claude", "config", "kit-settings.json"))
check("the template has model_keeper.enabled true (KEEPER-4)", tpl["model_keeper"]["enabled"] is True)
check("the starter reads model_keeper.enabled and KEEPER-STOP, not STOP", "model_keeper.enabled" in rd("project-template", "Claude", "hooks", "ensure-keeper.ps1") and "KEEPER-STOP" in rd("project-template", "Claude", "hooks", "ensure-keeper.ps1") and '"STOP"' not in rd("project-template", "Claude", "hooks", "ensure-keeper.ps1"))
check("the session start launches the starter", rd("project-template", "Claude", "hooks", "session-start-reminder.ps1").count("ensure-keeper.ps1") == 2)
page = rd("project-template", "Claude", "hooks", "agent-console-models.html")
check("the Models page has the switch and the status line", 'id="keeperBtn"' in page and 'id="keeperLine"' in page and '"/model-keeper"' in page)
srv = rd("project-template", "Claude", "hooks", "agent-console-server.py")
check("the console serves GET and POST /model-keeper", 'path == "/model-keeper"' in srv and '"/model-keeper"' in srv)
print("ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
