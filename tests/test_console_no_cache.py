import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
SERVER = os.path.join(HOOKS, "agent-console-server.py")
FLOW = os.path.join(HOOKS, "agent-console-flow.html")


def _free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def _start(tmp, port):
    env = dict(os.environ, UEFN_SKILLS_DIR=os.path.join(tmp, "skills"), UEFN_KIT_NO_CONSOLE="1")
    server = subprocess.Popen([sys.executable, SERVER, str(port)], env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = "http://127.0.0.1:%d" % port
    ready = False
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/session", timeout=1).close()
            ready = True
            break
        except Exception:
            time.sleep(0.2)
    if not ready:
        server.terminate()
        raise AssertionError("console server did not start")
    return server, base


def _stop(server):
    server.terminate()
    try:
        server.wait(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()


def test_html_css_and_json_send_no_store():
    with tempfile.TemporaryDirectory() as tmp:
        port = _free_port()
        server, base = _start(tmp, port)
        try:
            for path in ("/", "/agent-console-flow.html", "/agent-console-stats.html", "/manual/index.html", "/manual/manual.css", "/health"):
                with urllib.request.urlopen(base + path, timeout=10) as response:
                    cache = response.headers.get("Cache-Control", "").lower()
                    assert "no-store" in cache, "%s Cache-Control=%r" % (path, cache)
        finally:
            _stop(server)


def test_build_id_in_health_page_and_architecture():
    with tempfile.TemporaryDirectory() as tmp:
        port = _free_port()
        server, base = _start(tmp, port)
        try:
            with urllib.request.urlopen(base + "/health", timeout=10) as response:
                health = json.loads(response.read().decode("utf-8"))
            bid = health.get("build_id", "")
            assert bid and isinstance(bid, str), health
            with urllib.request.urlopen(base + "/", timeout=10) as response:
                page = response.read().decode("utf-8")
            assert bid in page, "build id missing from console page"
            with urllib.request.urlopen(base + "/architecture", timeout=10) as response:
                arch = json.loads(response.read().decode("utf-8"))
            assert arch.get("build_id") == bid, (arch.get("build_id"), bid)
        finally:
            _stop(server)


def test_architecture_page_has_stale_build_banner():
    with open(FLOW, encoding="utf-8") as f:
        flow = f.read()
    assert "archBuildBanner" in flow
    assert "new version: press Ctrl+F5" in flow
    assert "build_id" in flow


if __name__ == "__main__":
    tests = [test_html_css_and_json_send_no_store, test_build_id_in_health_page_and_architecture,
             test_architecture_page_has_stale_build_banner]
    bad = 0
    for test in tests:
        try:
            test()
            print("  PASS %s" % test.__name__)
        except Exception as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
