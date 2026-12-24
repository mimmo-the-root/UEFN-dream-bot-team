#!/usr/bin/env python3
"""T-718: why the plan answered 429. Fake upstream only; temporary router home; no real keys or login.
Usage limit (status rejected + reset) pauses until the reset; a short rate limit pauses for retry-after; a 429 with no headers pauses 60 s.
The reason, model, retry-after and reset reach errors.log and the state view; no token or prompt text does."""
import json
import os
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(home, "claude-settings.json")
os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "1"
import dream_router as dr  # noqa: E402

NEXT = {}


class Up(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(n)
        body = json.dumps({"type": "error", "error": {"type": NEXT["type"], "message": NEXT["msg"]}}).encode()
        self.send_response(429)
        for k, v in NEXT["headers"].items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


up = ThreadingHTTPServer(("127.0.0.1", 0), Up)
threading.Thread(target=up.serve_forever, daemon=True).start()
dr.UPSTREAM = "http://127.0.0.1:%d" % up.server_port
SECRET = "sk-ant-SECRETSECRET123"


class H:
    headers = {"Authorization": "Bearer real-login-token", "Content-Type": "application/json"}
    path, command = "/v1/messages", "POST"


def run(headers, etype="rate_limit_error", msg="slow down"):
    with open(os.path.join(home, "routing.json"), "w") as f:
        json.dump({"mode": "auto", "chain": ["ok"]}, f)
    dr.STATE["plan_until"], dr.STATE["plan_why"] = 0, ""
    NEXT.update(headers=headers, type=etype, msg=msg)
    t0 = time.time()
    assert dr.forward_plan(H(), b'{"messages":[{"content":"PROMPTTEXT"}]}', "claude-x") == "limit"
    return dr.STATE["plan_until"] - t0


def last_error():
    return json.loads(open(os.path.join(home, "errors.log"), encoding="utf-8").read().splitlines()[-1])


def test_usage_limit_pauses_until_reset():
    reset = str(int(time.time()) + 3 * 3600)
    w = run({"anthropic-ratelimit-unified-status": "rejected", "anthropic-ratelimit-unified-reset": reset, "retry-after": "30"},
            msg="usage limit " + SECRET)
    assert 3 * 3600 - 30 < w < 3 * 3600 + 30, w
    e = last_error()
    assert e["provider"] == "claude-plan" and e["model"] == "claude-x" and e["kind"] == "rate_limit_error", e
    assert e["unified_reset"] == reset and e["retry_after"] == "30" and e["paused_s"] > 3600, e
    assert "usage limit reached" in dr.STATE["plan_why"], dr.STATE["plan_why"]


def test_the_full_window_is_named():
    reset = str(int(time.time()) + 3600)
    for short, name in (("5h", "5 hours"), ("7d", "7 days")):
        run({"anthropic-ratelimit-unified-status": "rejected", "anthropic-ratelimit-unified-reset": reset,
             "anthropic-ratelimit-unified-%s-utilization" % short: "1.0", "anthropic-ratelimit-unified-%s-reset" % short: reset})
        assert dr.STATE["plan_why"].startswith("usage limit reached (%s window)" % name), dr.STATE["plan_why"]
        assert last_error()["window"] == name and dr.plan_record()["window"] == name, last_error()


def test_short_rate_limit_pauses_for_retry_after():
    reset = str(int(time.time()) + 3 * 3600)
    w = run({"retry-after": "120", "anthropic-ratelimit-unified-status": "allowed", "anthropic-ratelimit-unified-reset": reset})
    assert 110 < w < 130, w
    assert dr.STATE["plan_why"].startswith("rate limit"), dr.STATE["plan_why"]


def test_429_without_headers_pauses_60_seconds():
    w = run({})
    assert 55 < w < 70, w
    assert last_error()["paused_s"] in (59, 60), last_error()


def test_nothing_secret_in_log_or_state():
    run({"anthropic-ratelimit-unified-status": "rejected"}, msg="bad key " + SECRET)
    raw = open(os.path.join(home, "errors.log"), encoding="utf-8").read() + dr.STATE["plan_why"]
    assert SECRET not in raw and "PROMPTTEXT" not in raw and "real-login-token" not in raw, raw


def test_free_still_never_forwards():
    with open(os.path.join(home, "routing.json"), "w") as f:
        json.dump({"mode": "free", "chain": ["ok"]}, f)
    NEXT.update(headers={}, type="x", msg="x")
    assert dr.forward_plan(H(), b"{}", "x") == "unavailable"


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    bad = []
    for n, f in tests:
        try:
            f()
            print("ok   " + n)
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc()
            bad.append(n); print("FAIL %s: %r" % (n, e))
    if bad:
        return 1
    print("\nPASS plan_429: %d/%d cases" % (len(tests), len(tests)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
