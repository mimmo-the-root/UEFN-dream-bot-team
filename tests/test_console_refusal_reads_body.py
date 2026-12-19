#!/usr/bin/env python3
"""T-758: a POST the console refuses (403 forbidden origin) must still reach the client as a 403.
Before the fix the server answered without reading the request body; on Windows the socket then closed with unread bytes, sent a TCP reset and
the client failed at random with ConnectionAbortedError WinError 10053. Here: 300 refused POSTs with a 50 KB body, all must be 403, 0 connection errors;
plus raw-socket checks of odd Content-Length values and the Connection: close header."""
import json, os, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SERVER = os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py")
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


# the failure showed when server and client share one process (as the console tests do), so that is where the 300 POSTs run
import importlib.util, http.server, socketserver, threading
tmp = tempfile.mkdtemp(prefix="refusal-inproc-")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
os.environ["UEFN_KIT_NO_CONSOLE"] = "1"
spec = importlib.util.spec_from_file_location("console_server", SERVER)
mod = importlib.util.module_from_spec(spec)
saved = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(mod)
sys.argv = saved


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


httpd = S(("127.0.0.1", 0), mod.Handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
ibase = "http://127.0.0.1:%d" % httpd.server_address[1]
body = json.dumps({"results": [], "pad": "x" * 50000}).encode()
got403, errors = 0, {}
for _ in range(300):
    try:
        urllib.request.urlopen(urllib.request.Request(ibase + "/model-health/record", data=body, method="POST",
                               headers={"Content-Type": "application/json"}), timeout=10).read()
    except urllib.error.HTTPError as e:
        if e.code == 403 and json.loads(e.read()).get("error") == "forbidden origin":
            got403 += 1
    except Exception as e:
        k = type(e).__name__ + "/" + str(getattr(e, "winerror", None) or getattr(getattr(e, "reason", None), "winerror", None))
        errors[k] = errors.get(k, 0) + 1
httpd.shutdown()
check("300 refused POSTs with a 50 KB body: 300 of 300 are 403, 0 connection errors", got403 == 300 and not errors, (got403, errors))

s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
lab = tempfile.mkdtemp(prefix="refusal-")
env = dict(os.environ, UEFN_FAB_LAB=lab, UEFN_KIT_NO_CONSOLE="1", CLAUDE_PROJECT_DIR=lab)
srv = subprocess.Popen([sys.executable, SERVER, str(port)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
base = "http://127.0.0.1:%d" % port
try:
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/session", timeout=1).close(); break
        except Exception:
            time.sleep(0.2)
    else:
        raise AssertionError("console server did not start")
    def raw(headers):
        c = socket.create_connection(("127.0.0.1", port), timeout=10)
        c.sendall(("POST /model-health/record HTTP/1.0\r\n" + headers + "\r\n").encode())
        data = b""
        while True:
            try:
                d = c.recv(65536)
            except OSError as e:
                return "ERR %s" % e
            if not d:
                break
            data += d
        c.close()
        return data.decode("latin-1")

    for label, h in (("no Content-Length", ""), ("negative Content-Length", "Content-Length: -5\r\n"),
                     ("non-numeric Content-Length", "Content-Length: abc\r\n"), ("huge Content-Length, no body", "Content-Length: 99999999\r\n")):
        t0 = time.time(); r = raw(h)
        check("refusal with " + label + ": 403, Connection: close", r.startswith("HTTP/1.0 403") and "Connection: close" in r and "forbidden origin" in r, r[:120])
        check("refusal with " + label + " answers within 5 s", time.time() - t0 < 5, time.time() - t0)
finally:
    srv.terminate()
    try:
        srv.wait(timeout=5)
    except subprocess.TimeoutExpired:
        srv.kill()
if fails:
    print("FAIL: " + ", ".join(fails)); sys.exit(1)
print("console refusal reads body tests OK")
