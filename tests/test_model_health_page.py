#!/usr/bin/env python3
"""T-228 / pkg-421: Models page health table. GET /model-health returns model_health.summary() per provider (fake store in a temp dir,
no key values), POST /model-health/record feeds the Test keys answer through record_from_check, the page shows the table. Temp dirs only."""
import http.server
import importlib.util
import json
import os
import shutil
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
import model_health as mh  # noqa: E402

tmp = tempfile.mkdtemp(prefix="mhpage_")
# since 1.124.84 the page counts only the models in the provider's current list, which the router keeps in lists.json under its home folder:
# point that home to a folder of this run (inside the kit's git-ignored local-evidence), never to the real ~/.dream-router
_home = os.path.join(root, "local-evidence", "test-home-model-health-page-%d" % os.getpid())
os.makedirs(_home, exist_ok=True)
os.environ["DREAM_ROUTER_HOME"] = _home
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
spec = importlib.util.spec_from_file_location("console_server", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(srv)
sys.argv = saved
srv.PROJECT_DIR = tmp
store_path = os.path.join(tmp, "data", "model-health.json")
os.environ["DREAM_HEALTH_PATH"] = store_path   # the console reads the one per-machine store; the test points it at its own file

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if (detail and not ok) else ""))
    if not ok:
        fails.append(name)


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


httpd = S(("127.0.0.1", 0), srv.Handler)
base = "http://127.0.0.1:%d" % httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()


def call(method, path, body=None, action=True):
    h = {"Content-Type": "application/json", "Origin": base}
    if action:
        h["X-Router-Action"] = "1"
    req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(), method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# no store yet: empty answer, not an error
st, d = call("GET", "/model-health")
check("no store: 200 with zero counts", st == 200 and d.get("summary", {}).get("total") == 0 and d.get("providers") == [], d)

# fixture store
NOW = time.time()
fx = {}
mh.record_result(fx, "groq", "a", {"ok": True}, NOW)
mh.record_result(fx, "groq", "b", 429, NOW)
mh.record_result(fx, "openrouter", "c", 404, NOW)
mh.record_result(fx, "openrouter", "d", 402, NOW)
mh.ensure(fx, "openrouter", "e")
mh.ensure(fx, "google", "f")
mh.save(store_path, fx)
st, d = call("GET", "/model-health")
s = d.get("summary", {})
check("summary counts match the fixture", st == 200 and (s.get("total"), s.get("working"), s.get("failing"), s.get("untested")) == (6, 1, 3, 2), s)
check("summary equals model_health.summary()", s == mh.summary(mh.load(store_path)))
byp = {p["provider"]: p for p in d.get("providers", [])}
check("per provider counts", byp["groq"]["working"] == 1 and byp["groq"]["failing"] == 1 and byp["openrouter"]["untested"] == 1 and byp["google"]["untested"] == 1, byp)
check("failing by error class", byp["groq"]["errors"] == {"quota_429": 1} and byp["openrouter"]["errors"] == {"gone_404": 1} and byp["openrouter"]["paid"] == 1, byp)   # T-859: paid is not failing
check("next retest is the earliest next_test, permanent ones skipped", byp["groq"]["next_retest"] == min(fx["groq/a"]["next_test"], fx["groq/b"]["next_test"]), byp["groq"])
check("a due model counts as an overdue test", byp["google"]["overdue"] == 1 and byp["google"]["next_retest"] is None, byp["google"])
check("overall next retest present", isinstance(d.get("next_retest"), (int, float)))
check("API carries the keeper line", str(d.get("keeper", "")).startswith("keeper: last run "), d.get("keeper"))
check("no key values in the answer", "SENTINEL" not in json.dumps(d)
      and not any(word in json.dumps(d).lower() for word in ("bearer ", "api_key=")), json.dumps(d)[:200])

# record from Test keys
before = mh.load(store_path)
st, d = call("POST", "/model-health/record", {"results": [
    {"provider": "groq", "ok": True, "model": "a"},
    {"provider": "cohere", "ok": False, "why": "at its limit right now", "model": "x"},
    {"provider": "mistral", "ok": False, "why": "no key"}]})
after = mh.load(store_path)
check("record: 2 recorded, no-key skipped", st == 200 and d.get("recorded") == 2, d)
check("record: cohere failing quota_429", after.get("cohere/x", {}).get("error_class") == "quota_429")
check("record: groq/a tests_count grew", after["groq/a"]["tests_count"] == before["groq/a"]["tests_count"] + 1)
check("record without X-Router-Action refused", call("POST", "/model-health/record", {"results": []}, action=False)[0] == 403)
check("record with bad body refused", call("POST", "/model-health/record", {"results": "x"})[0] == 400)

# page
page = open(os.path.join(hooks, "agent-console-models.html"), encoding="utf-8").read()
check("page has the health table", 'id="healthTbl"' in page and "/model-health" in page)
check("page table sits under Providers and keys (inside provBody)", page.index('id="provs"') < page.index('id="healthTbl"'))
check("Test keys posts the results to /model-health/record", "/model-health/record" in page.split('$("testKeys").onclick', 1)[1])
health_fn = page.split("function renderHealth(d){", 1)[-1].split("function loadHealth()", 1)[0]
check("health table has a needs key column", "Needs key" in health_fn and "needs_key" in health_fn)
check("page shows the keeper line", "keeper:" in health_fn and "calls today" in health_fn)
check("page marks never-probed models as queued", "queued for the keeper" in health_fn)

httpd.shutdown()
if fails:
    print("FAIL: " + ", ".join(fails))
    sys.exit(1)
shutil.rmtree(_home, ignore_errors=True)   # T-845: kept only when a check fails
shutil.rmtree(tmp, ignore_errors=True)
print("model health page tests OK")
