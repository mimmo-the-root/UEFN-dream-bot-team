#!/usr/bin/env python3
"""T-695: console pipeline status (green/yellow/red rules), start/stop control, header check, page block.
Fake lab in a temp dir; no process is started or killed."""
import http.server
import importlib.util
import json
import os
import socketserver
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, os.path.join(root, "tools"))
tmp = tempfile.mkdtemp(prefix="pipestatus_")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ.pop("PIPELINE_GUARDIAN", None)
os.environ.pop("UEFN_LAB", None)

spec = importlib.util.spec_from_file_location("console_server", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(srv)
sys.argv = saved
srv.PROJECT_DIR = tmp
lab = os.path.join(tmp, "Claude")
logs = os.path.join(lab, "logs")
os.makedirs(logs, exist_ok=True)

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


ALIVE = os.getpid()
DEAD = 2 ** 30 + 7
NOW = 1_800_000_000.0


def setup(pid=ALIVE, age=60, interval=5, steps=None, lock=ALIVE, stop=False, lock_age=0):
    steps = [{"name": "orchestrate", "result": "ok", "elapsed": 3.0}] if steps is None else steps
    hb = {"pid": pid, "cycle": 4, "interval_min": interval, "status": "idle", "steps": steps, "ts": NOW - age}
    with open(os.path.join(logs, "pipeline-guardian.json"), "w") as f:
        json.dump(hb, f)
    lp = os.path.join(logs, "pipeline-guardian.lock")
    if lock is None:
        if os.path.exists(lp):
            os.remove(lp)
    else:
        with open(lp, "w") as f:
            json.dump({"pid": lock}, f)
        os.utime(lp, (NOW - lock_age, NOW - lock_age))
    sp = os.path.join(lab, "STOP")
    if stop:
        open(sp, "w").close()
    elif os.path.exists(sp):
        os.remove(sp)


def state(**kw):
    setup(**kw)
    return srv.pipeline_status(lab, now=NOW, router_path=os.path.join(tmp, "nope.json"))


# ---- rules table: (label, kwargs, expected)
table = [
    ("green: alive, fresh, all ok", {}, "green"),
    ("green: age just under 2.5 intervals", {"age": 5 * 60 * 2.4}, "green"),
    ("yellow: component failed", {"steps": [{"name": "watchdog", "result": "failed (rc=1)", "elapsed": 1}]}, "yellow"),
    ("yellow: component WARN", {"steps": [{"name": "dc_auto", "result": "WARN", "elapsed": 1}]}, "yellow"),
    ("yellow: step slower than 600 s", {"steps": [{"name": "pm_routine", "result": "ok", "elapsed": 601}]}, "yellow"),
    ("yellow: lock hung", {"interval": 1, "age": 60, "lock_age": 2000}, "yellow"),
    ("yellow: heartbeat 3 intervals old", {"age": 5 * 60 * 3}, "yellow"),
    ("red: guardian pid dead", {"pid": DEAD, "lock": DEAD}, "red"),
    ("red: heartbeat older than 4 intervals", {"age": 5 * 60 * 4.5}, "red"),
    ("red: STOP file present", {"stop": True}, "red"),
    ("red: lock pid dead", {"lock": DEAD}, "red"),
]
for label, kw, want in table:
    got = state(**kw)
    check("%s -> %s (got %s)" % (label, want, got["state"]), got["state"] == want and bool(got["reason"]))

d = state(steps=[{"name": "a", "result": "ok", "elapsed": 2.5}, {"name": "b", "result": "WARN", "elapsed": 7}])
check("shape: guardian/lock/stop_file/components/router keys",
      all(k in d for k in ("state", "reason", "guardian", "lock", "stop_file", "components", "router"))
      and set(d["guardian"]) == {"pid", "alive", "cycle", "status", "interval_min", "last_cycle_age_s"}
      and set(d["lock"]) == {"pid", "alive", "state", "present", "manual", "age_s"} and d["router"] == {"up": False})
check("components carry name/result/elapsed_s", d["components"][1] == {"name": "b", "result": "WARN", "elapsed_s": 7})
os.remove(os.path.join(logs, "pipeline-guardian.json"))
d = srv.pipeline_status(lab, now=NOW)
check("live lock, no heartbeat -> first cycle in progress", d["state"] == "yellow" and "first cycle in progress" in d["reason"] and d["guardian"]["alive"])
os.utime(os.path.join(logs, "pipeline-guardian.lock"), (NOW - 3600, NOW - 3600))
check("first cycle open too long -> looks stuck", "Looks stuck" in srv.pipeline_status(lab, now=NOW)["reason"])
os.remove(os.path.join(logs, "pipeline-guardian.lock"))
check("no heartbeat, no lock -> red, not a crash", srv.pipeline_status(lab, now=NOW)["state"] == "red")

# ---- control (function level, fake launcher, never kills)
for p in (os.path.join(lab, "STOP"),):
    if os.path.exists(p):
        os.remove(p)
c, r = srv.pipeline_control("stop", lab=lab, who="test")
check("stop writes STOP", c == 200 and os.path.isfile(os.path.join(lab, "STOP")))
setup()  # alive guardian, no STOP
open(os.path.join(lab, "STOP"), "w").close()
launched = []
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: launched.append(a))
check("start with a live guardian and STOP cancels the stop", c == 200 and not launched and not os.path.isfile(os.path.join(lab, "STOP")))
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: launched.append(a))
check("start refused while a guardian is alive", c == 409 and not launched and "already running" in r["error"])
os.makedirs(os.path.join(lab, "plan"), exist_ok=True)
open(os.path.join(lab, "plan", "START-KIT-GUARDIAN-LOOP.cmd"), "w").write("@echo off\n")
setup(pid=DEAD, lock=DEAD, stop=True)
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: launched.append(a))
check("T-795 start ignores an old launcher .cmd and builds the guardian command itself",
      c == 200 and not os.path.exists(os.path.join(lab, "STOP")) and len(launched) == 1 and isinstance(launched[0][0], list)
      and launched[0][0][0] == sys.executable and launched[0][0][2:] == ["supervise", "--lab", lab])
check("T-795 the ignored launcher is said in the log", "old launcher ignored" in open(os.path.join(logs, "pipeline-guardian.log"), encoding="utf-8").read())
# the guardian exits at once: ok:false with the last guardian log line, no real process
setup(pid=DEAD, lock=None, stop=True)
with open(os.path.join(logs, "pipeline-guardian.log"), "a", encoding="utf-8") as f:
    f.write("2026-12-20 10:00:00 guardian error: boom\n")
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: None, wait_s=0.3, sleep=lambda s: time.sleep(0.05))
check("T-795 guardian exits at once -> ok:false with a plain reason", c == 500 and r.get("ok") is False and "exited at once" in r["error"] and "boom" in r["error"])
check("T-795 the same reason is in the log", "start failed: The guardian exited at once" in open(os.path.join(logs, "pipeline-guardian.log"), encoding="utf-8").read())
# the guardian shows a live pid after the launch: ok:true
setup(pid=DEAD, lock=None, stop=True)
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: setup(lock=ALIVE), wait_s=1.0, sleep=lambda s: time.sleep(0.05))
check("T-795 a live pid after the launch -> ok:true", c == 200 and r.get("ok") is True and r.get("launched") is True)
# a lab path with spaces and a missing lab
spaced = os.path.join(tmp, "my lab with spaces", "Claude")
os.makedirs(spaced, exist_ok=True)
got = []
c, r = srv.pipeline_control("start", lab=spaced, who="test", launcher=lambda *a: got.append(a))
check("T-795 lab with spaces is passed as one argument", c == 200 and got and got[0][0][-1] == spaced and got[0][0][-2] == "--lab")
c, r = srv.pipeline_control("start", lab=os.path.join(tmp, "no such lab"), who="test", launcher=lambda *a: got.append(a))
check("T-795 a lab folder that does not exist -> ok:false, nothing launched", c == 500 and r.get("ok") is False and "does not exist" in r["error"] and len(got) == 1)
setup(pid=DEAD, lock=DEAD, stop=True)
# no launcher file in the project (the kit folder itself): Start runs the guardian directly, it does not stop at "start file not found"
os.remove(os.path.join(lab, "plan", "START-KIT-GUARDIAN-LOOP.cmd"))
setup(pid=DEAD, lock=DEAD, stop=True)
direct = []
c, r = srv.pipeline_control("start", lab=lab, who="test", launcher=lambda *a: direct.append(a))
check("start without a launcher file runs pipeline_guardian.py supervise on the lab",
      c == 200 and r.get("launched") is True and len(direct) == 1 and isinstance(direct[0][0], list)
      and direct[0][0][1].endswith("pipeline_guardian.py") and direct[0][0][2:] == ["supervise", "--lab", lab] and not os.path.exists(os.path.join(lab, "STOP")))
check("bad action -> 400", srv.pipeline_control("kill", lab=lab)[0] == 400)
log = open(os.path.join(logs, "pipeline-guardian.log"), encoding="utf-8").read()
check("every action logged with who", log.count("(by test)") >= 3 and "stop requested" in log and "start refused" in log)
check("no kill code in the control path", "os.kill" not in open(os.path.join(hooks, "agent-console-server.py"), encoding="utf-8").read().split("def pipeline_control")[1].split("def _config_leaves")[0])


# ---- HTTP: endpoint + header check
class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


httpd = S(("127.0.0.1", 0), srv.Handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d" % httpd.server_address[1]


def http(method, path, body=None, hdr=None):
    h = {"Content-Type": "application/json"}
    h.update(hdr or {})
    req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(), method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


try:
    setup()
    c, d = http("GET", "/pipeline-status")
    check("GET /pipeline-status 200 with state", c == 200 and d.get("state") in ("green", "yellow", "red"))
    c, d = http("POST", "/pipeline-control", {"action": "stop"})
    check("POST without X-Skills-Action refused", c == 403 and not os.path.exists(os.path.join(lab, "STOP")))
    c, d = http("POST", "/pipeline-control", {"action": "stop"}, {"X-Skills-Action": "1", "Origin": "http://evil.example"})
    check("POST from a foreign origin refused", c == 403)
    c, d = http("POST", "/pipeline-control", {"action": "stop"}, {"X-Skills-Action": "1"})
    check("POST stop with header -> STOP written", c == 200 and os.path.isfile(os.path.join(lab, "STOP")))
    os.remove(os.path.join(lab, "STOP"))
    c, d = http("POST", "/pipeline-control", {"action": "start"}, {"X-Skills-Action": "1"})
    check("POST start refused while alive (409)", c == 409)
finally:
    httpd.shutdown()

# ---- page
page = open(os.path.join(hooks, "agent-console-docs.html"), encoding="utf-8").read()
check("page has the pipeline block", 'id="pipeBlock"' in page and 'id="pipeSwitch"' in page and 'id="pipeDot"' in page)
check("one accessible switch replaced Stop and Start", 'role="switch"' in page and 'aria-checked="false"' in page and 'id="pipeStop"' not in page and 'id="pipeStart"' not in page)
check("switch position comes from the server state, with a stopping state", 'setSwitch(!alive ? "off" : (d.stop_file ? "stopping" : "on"))' in page)
check("page names both endpoints and the header", "/pipeline-status" in page and "/pipeline-control" in page and "X-Skills-Action" in page)
check("page refreshes every 15 s with no-store and confirms turning off", "15000" in page and 'cache: "no-store"' in page and "confirm(" in page)
check("block sits after the loop bar, before the tabs", page.index('id="loopBar"') < page.index('id="pipeBlock"') < page.index('id="pageTabs"'))

print("\n%d failed" % len(fails))
sys.exit(1 if fails else 0)
