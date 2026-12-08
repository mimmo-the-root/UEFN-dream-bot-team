#!/usr/bin/env python3
"""T-714: in Free mode the auto-mode safety check goes only to free models that can answer it. A model that answers 400 / model_unavailable is
left out of safety checks (remembered, with expiry), a 429 rests it, and the SAME request goes to the next free model before any error.
If none answers the router still fails closed (all_failed 529). Other requests are unchanged. Fake providers, no network."""
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(home, "claude-settings.json")
for _k in ("DREAM_ROUTER_LAB", "UEFN_LAB", "CLAUDE_PROJECT_DIR"):
    os.environ.pop(_k, None)
os.environ["DREAM_ROUTER_CALLS"] = os.path.join(home, "router-calls.jsonl")
import dream_router as dr  # noqa: E402

dr.check_all = lambda: []
dr.PORT = 1
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


CALLS = []
BEHAVE = {}   # provider path -> "ok" | "400" | "429" | "unavailable"


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj, hdr=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        for k, v in (hdr or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._send(200, {"data": [{"id": "good-model"}]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        who = self.path.split("/")[1]
        CALLS.append(who)
        how = BEHAVE.get(who, "ok")
        if how == "400":
            return self._send(400, {"error": {"message": "bad request shape"}})
        if how == "unavailable":
            return self._send(400, {"error": {"message": "model_unavailable"}})
        if how == "429":
            return self._send(429, {"error": {"message": "rate limit"}}, {"Retry-After": "120"})
        self._send(200, {"choices": [{"message": {"role": "assistant", "content": "<block>no</block>"}, "finish_reason": "stop"}],
                         "usage": {"prompt_tokens": 10, "completion_tokens": 3}})


fake = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=fake.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d" % fake.server_port
json.dump({n: {"base": base + "/" + n, "key": n.upper() + "_KEY", "prefer": ["good"]} for n in ("pa", "pb", "pc")}, open(os.path.join(home, "providers.json"), "w"))
for n in ("pa", "pb", "pc"):
    dr.save_key(n.upper() + "_KEY", n + "-key-1234567")


def settings(**extra):
    cfg = {"chain": ["pa", "pb", "pc"], "mode": "free", "spread": False, "pinning": False, "explore": 0, "router_v2": False}
    cfg.update(extra)
    json.dump(cfg, open(os.path.join(home, "routing.json"), "w"))


def reset():
    CALLS.clear()
    BEHAVE.clear()
    for k in ("cooldown", "breaker", "lockout", "bad", "mcool", "safety_cool", "safety_excl"):
        dr.STATE[k] = {}
    dr.STATE["last_ok"] = None
    dr.STATE["models"] = {}
    for f in ("safety-excluded.json", "classifier.log"):
        try:
            os.remove(os.path.join(home, f))
        except OSError:
            pass


SAFETY = {"model": "x", "max_tokens": 50, "system": "You are a security monitor for autonomous AI coding agents.",
          "messages": [{"role": "user", "content": "<transcript>user: list files\nBash ls</transcript> secret-prompt-text"}]}
WORK = {"model": "x", "max_tokens": 50, "messages": [{"role": "user", "content": "hello"}]}

check("the request is recognised as a safety check", dr.is_safety_check(SAFETY) and not dr.is_safety_check(WORK))

# 1. 400 model_unavailable, then ok: same request goes on to the next model, the bad one is excluded and not asked again
reset(); settings()
BEHAVE["pa"] = "unavailable"
out, via, errors = dr.route(dict(SAFETY))
check("400 then ok: the same request is answered by the next free model", via.startswith("pb/"), via)
check("400 then ok: the answer is the model's own verdict (nothing invented)", "<block>no</block>" in json.dumps(out["content"]))
check("400: the model is excluded from safety checks", dr.safety_blocked("pa/good-model"))
check("400: the exclusion is saved with an expiry", "pa/good-model" in json.load(open(os.path.join(home, "safety-excluded.json"))))
CALLS.clear()
dr.route(dict(SAFETY))
check("the excluded model is not asked again for a safety check", "pa" not in CALLS and CALLS[:1] == ["pb"], str(CALLS))

# 2. 429 then ok
reset(); settings()
BEHAVE["pa"] = "429"
out, via, errors = dr.route(dict(SAFETY))
check("429 then ok: the same request goes to the next free model", via.startswith("pb/"), via)
check("429: the model rests for safety checks", dr.safety_blocked("pa/good-model"))
check("429: it is a rest, not an exclusion file entry", not os.path.isfile(os.path.join(home, "safety-excluded.json")))

# 3. every model fails: still fails closed
reset(); settings()
for n in ("pa", "pb", "pc"):
    BEHAVE[n] = "400"
try:
    dr.route(dict(SAFETY))
    check("all fail: an error is raised (fail closed)", False, "route returned an answer")
except dr.ProviderError as e:
    check("all fail: all_failed 529, no verdict invented", e.kind == "all_failed" and e.status == 529, "%s %s" % (e.kind, e.status))

# 4. a request that is not a safety check is unchanged
reset(); settings()
BEHAVE["pa"] = "400"
out, via, errors = dr.route(dict(WORK))
check("non-safety: the model that answers 400 is not excluded or rested", not dr.safety_blocked("pa/good-model"))
check("non-safety: routed as before (pa tried first, next provider answers)", CALLS[:1] == ["pa"] and via.startswith("pb/"), "%s %s" % (CALLS, via))
CALLS.clear()
BEHAVE["pa"] = "ok"
dr.STATE["bad"] = {}; dr.STATE["cooldown"] = {}; dr.STATE["last_ok"] = None
dr.route(dict(WORK))
check("non-safety: a model excluded for safety checks still serves normal work", CALLS[:1] == ["pa"], str(CALLS))

# 5. classifier_log: off by default, then on; no key and no prompt text
reset(); settings()
BEHAVE["pa"] = "400"
dr.route(dict(SAFETY))
check("classifier_log is off by default: no file", not os.path.isfile(os.path.join(home, "classifier.log")))
check("classifier_log default is False", dr.DEFAULT_SETTINGS.get("classifier_log") is False)
reset(); settings(classifier_log=True)
BEHAVE["pa"] = "400"
dr.route(dict(SAFETY))
lines = [json.loads(l) for l in open(os.path.join(home, "classifier.log"), encoding="utf-8").read().splitlines() if l.strip()]
check("classifier_log: one line per attempt with time, mode, model, status, usable",
      len(lines) == 2 and all({"at", "mode", "model", "status", "usable"} <= set(l) for l in lines), str(lines))
check("classifier_log: the 400 is not usable, the answer with a verdict is usable", lines[0]["status"] == 400 and lines[0]["usable"] is False and lines[1]["status"] == 200 and lines[1]["usable"] is True, str(lines))
raw = open(os.path.join(home, "classifier.log"), encoding="utf-8").read()
check("classifier_log: no key and no prompt text", "key-1234567" not in raw and "secret-prompt-text" not in raw and "transcript" not in raw)

# 6. a request with tools is never treated as a safety check
reset(); settings(classifier_log=True)
BEHAVE["pa"] = "400"
dr.route(dict(WORK, tools=[{"name": "Read", "description": "r", "input_schema": {"type": "object"}}]))
check("a request with tools writes no classifier line and no exclusion", not os.path.isfile(os.path.join(home, "classifier.log")) and not dr.safety_blocked("pa/good-model"))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
