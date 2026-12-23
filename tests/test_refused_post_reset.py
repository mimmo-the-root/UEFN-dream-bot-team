#!/usr/bin/env python3
"""T-850: a refused POST (403/404) must answer with its status, never reset the connection. On Windows, closing a socket
that still holds unread request bytes sends a TCP reset (WinError 10054). Both servers, big body, many times."""
import http.client, http.server, importlib.util, os, sys, tempfile, threading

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


def run(handler, cases):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    bad = []
    try:
        for path, headers, want in cases:
            got = []
            for _ in range(TIMES):
                c = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
                try:
                    c.request("POST", path, BODY, dict(headers, **{"Content-Type": "application/json"}))
                    r = c.getresponse()
                    r.read()
                    got.append(r.status)
                except OSError as e:
                    got.append(type(e).__name__)
                finally:
                    c.close()
            wrong = [g for g in got if g != want]
            print("%s %s %s: %d of %d wrong %s" % ("FAIL" if wrong else "PASS", path, want, len(wrong), TIMES, sorted({str(w) for w in wrong})))
            bad += wrong
    finally:
        httpd.shutdown()
        httpd.server_close()
    return bad


bad = run(dr.Handler, [(p, EVIL, 403) for p in ("/router/settings", "/router/mode", "/router/quit", "/router/history", "/router/check", "/router/keys")])
bad += run(srv.Handler, [(p, EVIL, 403) for p in ("/config", "/config/undo", "/config/reset", "/debug-bundle", "/review-decision", "/quit")]
           + [("/problems/handled", {}, 404)])
if bad:
    sys.exit(1)
print("refused post reset tests OK")
