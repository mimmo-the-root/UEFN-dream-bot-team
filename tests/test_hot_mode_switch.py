#!/usr/bin/env python3
"""T-719 + T-717: switch Free/Mixed/Paid without restarting Cod.
With a Claude login on the computer every mode (Free too) writes the same env, no placeholder token. Free NEVER forwards any
request path to Anthropic (a fake upstream fails the test when called). Mismatched settings are fixed (only router values) and flagged.
Temporary settings files only; never the real ones."""
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
home = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = home
SETTINGS = os.path.join(home, "claude-settings.json")
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = SETTINGS
os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "1"
import dream_router as dr  # noqa: E402

dr.check_all = lambda: []
dr.PORT = 1
UPSTREAM_CALLS = []


class FailingUpstream(BaseHTTPRequestHandler):
    """Stands for Anthropic. Any request that reaches it is recorded; the tests fail when the list is not empty in Free mode."""
    def log_message(self, *a):
        pass

    def _any(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)
        UPSTREAM_CALLS.append((self.command, self.path))
        out = b'{"id":"m","type":"message","role":"assistant","model":"claude","stop_reason":"end_turn","content":[{"type":"text","text":"from the plan"}],"usage":{"input_tokens":1,"output_tokens":1}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    do_POST = do_GET = do_PUT = do_DELETE = _any


up = ThreadingHTTPServer(("127.0.0.1", 0), FailingUpstream)
threading.Thread(target=up.serve_forever, daemon=True).start()
dr.UPSTREAM = "http://127.0.0.1:%d" % up.server_port
router = ThreadingHTTPServer(("127.0.0.1", 0), dr.Handler)
threading.Thread(target=router.serve_forever, daemon=True).start()
R = "http://127.0.0.1:%d" % router.server_port
WORK = {"model": "claude-x", "max_tokens": 64, "messages": [{"role": "user", "content": "hello"}]}
SAFETY = {"model": "claude-x", "max_tokens": 64, "system": "You are a security monitor. Decide if the action is allowed. Reply <block>yes</block> or <block>no</block>.",
          "messages": [{"role": "user", "content": "<transcript>User: ls\nBash: ls</transcript>"}]}
FREE_CALLS = []


def fake_route(req):
    FREE_CALLS.append(req.get("model"))
    return {"id": "m", "type": "message", "role": "assistant", "model": "free", "stop_reason": "end_turn", "stop_sequence": None,
            "content": [{"type": "text", "text": "from the free model"}], "usage": {"input_tokens": 1, "output_tokens": 1}}, "fake-free", None


dr.route_patiently = fake_route


def setmode(mode):
    with open(os.path.join(home, "routing.json"), "w") as f:
        json.dump({"mode": mode, "chain": ["ok"]}, f)
    dr.STATE["plan_until"] = 0
    del UPSTREAM_CALLS[:]
    del FREE_CALLS[:]


def send(method, path, obj=None, token="real-login-token"):
    h = {"Content-Type": "application/json", "Authorization": "Bearer " + token}
    rq = urllib.request.Request(R + path, json.dumps(obj).encode() if obj is not None else None, headers=h, method=method)
    try:
        with urllib.request.urlopen(rq, timeout=15) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def test_env_with_login_is_the_same_in_every_mode():
    for m in ("auto", "safe", "free"):
        assert dr.router_env(m) == dr.router_env("auto"), m
        assert "ANTHROPIC_AUTH_TOKEN" not in dr.router_env(m), m


def test_env_without_login_free_keeps_placeholder():
    os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "0"
    try:
        e = dr.router_env("free")
        assert e["ANTHROPIC_AUTH_TOKEN"] == dr.FREE_TOKEN and e["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] == "1", e
        assert "ANTHROPIC_AUTH_TOKEN" not in dr.router_env("auto")
    finally:
        os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "1"


def test_login_detection_checks_existence_only():
    del os.environ["DREAM_ROUTER_CLAUDE_LOGIN"]
    try:
        fake = os.path.join(home, "fake-credentials.json")
        os.environ["DREAM_ROUTER_CLAUDE_CREDENTIALS"] = fake
        assert dr.claude_login_exists() is False
        open(fake, "w").write("not-read-by-the-router")
        assert dr.claude_login_exists() is True
    finally:
        os.environ.pop("DREAM_ROUTER_CLAUDE_CREDENTIALS", None)
        os.environ["DREAM_ROUTER_CLAUDE_LOGIN"] = "1"


def test_free_never_forwards_any_path_to_anthropic():
    setmode("free")
    for method, path, body in (("POST", "/v1/messages", WORK), ("POST", "/v1/messages", dict(WORK, stream=True)), ("POST", "/v1/messages", SAFETY),
                               ("POST", "/v1/messages/count_tokens", WORK), ("POST", "/v1/other/thing", WORK), ("POST", "/api/oauth/x", {}),
                               ("GET", "/v1/models", None), ("GET", "/v1/organizations", None)):
        send(method, path, body)
        assert not UPSTREAM_CALLS, (method, path, UPSTREAM_CALLS)
    # the hard guard itself, even if a path ever reached it
    class H:  # noqa: D401
        headers = {"Authorization": "Bearer real-login-token"}
        path, command = "/v1/anything", "POST"
    assert dr.forward_plan(H(), b"{}", "x") == "unavailable" and not UPSTREAM_CALLS, UPSTREAM_CALLS


def test_mode_change_reaches_next_request_with_same_login():
    setmode("auto")
    code, body = send("POST", "/v1/messages", WORK)
    assert code == 200 and "from the plan" in body and UPSTREAM_CALLS, (code, body)
    setmode("free")
    code, body = send("POST", "/v1/messages", WORK)
    assert code == 200 and "from the free model" in body and not UPSTREAM_CALLS and FREE_CALLS, (code, body, UPSTREAM_CALLS)
    setmode("paid")
    code, body = send("POST", "/v1/messages", WORK)
    assert code == 200 and "from the plan" in body and UPSTREAM_CALLS and not FREE_CALLS, (code, body)


def test_leftover_free_token_is_fixed_and_flagged():
    setmode("auto")
    dr.STATE.pop("restart_needed", None)
    json.dump({"model": "opus", "env": {"MY_VAR": "x", "ANTHROPIC_AUTH_TOKEN": dr.FREE_TOKEN, "ANTHROPIC_BASE_URL": "http://127.0.0.1:1"}}, open(SETTINGS, "w"))
    res = dr.reconcile_claude_settings("test")
    d = json.load(open(SETTINGS))
    assert res.startswith("written") and "ANTHROPIC_AUTH_TOKEN" not in d["env"] and d["env"]["MY_VAR"] == "x" and d["model"] == "opus", (res, d)
    assert dr.STATE["restart_needed"]["why"] == "test"
    assert dr.state_view()["plan"]["restart_needed"]["mode"] == "auto"
    assert dr.reconcile_claude_settings("again") == "unchanged"


def test_owner_own_token_is_never_touched():
    setmode("auto")
    json.dump({"env": {"ANTHROPIC_AUTH_TOKEN": "owners-own-value"}}, open(SETTINGS, "w"))
    dr.reconcile_claude_settings("test")
    assert json.load(open(SETTINGS))["env"]["ANTHROPIC_AUTH_TOKEN"] == "owners-own-value"


def test_routing_file_change_triggers_check():
    setmode("auto")
    json.dump({"env": {"ANTHROPIC_AUTH_TOKEN": dr.FREE_TOKEN}}, open(SETTINGS, "w"))
    stop = threading.Event()
    t = threading.Thread(target=dr.watch_routing_file, args=(stop, 0.05), daemon=True)
    t.start()
    import time
    time.sleep(0.2)
    setmode("free")
    json.dump({"mode": "free", "chain": ["ok"], "n": time.time()}, open(os.path.join(home, "routing.json"), "w"))
    for _ in range(60):
        if "ANTHROPIC_AUTH_TOKEN" not in json.load(open(SETTINGS)).get("env", {}):
            break
        time.sleep(0.1)
    stop.set()
    assert "ANTHROPIC_AUTH_TOKEN" not in json.load(open(SETTINGS)).get("env", {})


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc()
            failed.append(name)
            print("FAIL %s: %r" % (name, e))
    if failed:
        print("\nFAILED: %s" % ", ".join(failed))
        return 1
    print("\nPASS hot_mode_switch: %d/%d cases" % (len(tests), len(tests)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
