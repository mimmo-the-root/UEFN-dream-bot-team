#!/usr/bin/env python3
"""T-850: a refused POST (403/404) must answer with its status, never reset the connection. On Windows, closing a socket
that still holds unread request bytes sends a TCP reset (WinError 10054). Both servers, big body, many times.
T-866: under heavy local traffic Windows can also stop delivering loopback bytes for 10-20 s. That is not the bug above
(its reset comes at once): a failure that took STALL_AFTER seconds is retried, at most STALLS_ALLOWED times per run."""
import http.client, http.server, importlib.util, os, sys, tempfile, threading, time

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
tmp = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = tmp
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(tmp, "claude-settings.json")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
sys.path.insert(0, os.path.join(root, "user-level-hooks"))
import dream_router as dr  # noqa: E402

dr.check_all = lambda: []
spec = importlib.util.spec_from_file_location("refused_console", os.path.join(root, "project-template", "Claude", "hooks", "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved, sys.argv = sys.argv, ["x", "0"]
try:
    spec.loader.exec_module(srv)
finally:
    sys.argv = saved
srv.PROJECT_DIR = tmp

TIMES = 30
BODY = b'{"x":"' + b"a" * 200000 + b'"}'  # over every per-route limit of 64 KB, under the drain cap
EVIL = {"Origin": "https://evil.example"}


STALL_AFTER, STALLS_ALLOWED = 5.0, 3
stalls = []


def post(port, path, headers):
    """One POST: the HTTP status, or the name of the connection error."""
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        c.request("POST", path, BODY, dict(headers, **{"Content-Type": "application/json"}))
        r = c.getresponse()
        r.read()
        return r.status
    except OSError as e:
        return type(e).__name__
    finally:
        c.close()


def checked_post(port, path, headers, send=post):
    while True:
        started = time.monotonic()
        got = send(port, path, headers)
        waited = time.monotonic() - started
        if not isinstance(got, str) or waited < STALL_AFTER or len(stalls) >= STALLS_ALLOWED:
            return got
        stalls.append(path)
        if send is post:
            print("STALL-RETRY %s: %s after %.0f s, sent again (%d of %d)" % (path, got, waited, len(stalls), STALLS_ALLOWED))


def run(handler, cases):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    bad = []
    try:
        for path, headers, want in cases:
            got = [checked_post(httpd.server_port, path, headers) for _ in range(TIMES)]
            wrong = [g for g in got if g != want]
            print("%s %s %s: %d of %d wrong %s" % ("FAIL" if wrong else "PASS", path, want, len(wrong), TIMES, sorted({str(w) for w in wrong})))
            bad += wrong
    finally:
        httpd.shutdown()
        httpd.server_close()
    return bad


# the retry rule itself: a slow error is retried, a quick one (the T-850 reset) never is, and the retries are capped
STALL_AFTER = 0.05
answers = iter([("TimeoutError", 0.1), (403, 0), ("ConnectionResetError", 0)] + [("TimeoutError", 0.1)] * 3)


def fake(port, path, headers):
    got, wait = next(answers)
    time.sleep(wait)
    return got


rule = [checked_post(0, "/fake", {}, fake) for _ in range(3)]
if rule != [403, "ConnectionResetError", "TimeoutError"] or len(stalls) != STALLS_ALLOWED:
    print("FAIL retry rule: %s, %d stalls" % (rule, len(stalls)))
    sys.exit(1)
STALL_AFTER = 5.0
stalls.clear()

bad = run(dr.Handler, [(p, EVIL, 403) for p in ("/router/settings", "/router/mode", "/router/quit", "/router/history", "/router/check", "/router/keys")])
bad += run(srv.Handler, [(p, EVIL, 403) for p in ("/config", "/config/undo", "/config/reset", "/debug-bundle", "/review-decision", "/quit")]
           + [("/problems/handled", {}, 404)])
if bad:
    sys.exit(1)
print("refused post reset tests OK")
