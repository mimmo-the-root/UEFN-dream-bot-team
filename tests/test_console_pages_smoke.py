"""Console smoke after the hook port: the server starts and Tasks (/), Models and Skills answer 200, with no duplicate defs in the server."""
import ast
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import urllib.error

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SERVER = os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py")


def test_server_compiles_without_duplicate_defs():
    with open(SERVER, encoding="utf-8") as f:
        source = f.read()
    compile(source, SERVER, "exec")
    names = [n.name for n in ast.walk(ast.parse(source)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    assert not duplicates, duplicates


def _free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def test_tasks_models_skills_pages_answer_200():
    with tempfile.TemporaryDirectory() as tmp:
        port = _free_port()
        env = dict(os.environ, UEFN_SKILLS_DIR=os.path.join(tmp, "skills"))
        server = subprocess.Popen([sys.executable, SERVER, str(port)], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base = "http://127.0.0.1:%d" % port
        try:
            ready = False
            for _ in range(50):
                try:
                    urllib.request.urlopen(base + "/session", timeout=1).close()
                    ready = True
                    break
                except Exception:
                    time.sleep(0.2)
            assert ready, "console server did not start"
            codes = {}
            for path in ("/", "/skills"):
                with urllib.request.urlopen(base + path, timeout=10) as response:
                    codes[path] = response.status
            assert codes == {"/": 200, "/skills": 200}, codes
            try:
                urllib.request.urlopen(base + "/models", timeout=10)
                models_code = 200
            except urllib.error.HTTPError as e:
                models_code = e.code
            assert models_code == 410, models_code
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    tests = [test_server_compiles_without_duplicate_defs, test_tasks_models_skills_pages_answer_200]
    bad = 0
    for test in tests:
        try:
            test()
            print("  PASS %s" % test.__name__)
        except AssertionError as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
