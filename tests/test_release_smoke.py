#!/usr/bin/env python3
"""T-158: owner-PC smoke result lists nine pages and kit-doctor; a failing page blocks the stable label."""
import importlib.util
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location("release_smoke", os.path.join(ROOT, "tools", "release_smoke.py"))
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


def fake_server(bad=()):
    bad = set(bad)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == "/whoami":
                body = json.dumps({"project": "test", "kit_version": "1.0", "started_at": "now"}).encode("utf-8")
            elif path == "/architecture":
                body = json.dumps({"map": {}, "nodes": [], "registry": {}, "tracks": []}).encode("utf-8")
            else:
                body = b"ok"
            status = 500 if path in bad else 200
            self.send_response(status)
            self.send_header("Content-Type", "application/json" if path in ("/whoami", "/architecture") else "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, "http://127.0.0.1:%d" % server.server_port


def run_smoke(base, out, project, skip_doctor=True):
    args = ["--project", project, "--base-url", base, "--out", out]
    if skip_doctor:
        args.append("--skip-doctor")
    return smoke.main(args)


def test_failing_page_blocks_stable_label():
    server, base = fake_server(bad=("/score",))
    try:
        with tempfile.TemporaryDirectory() as root:
            out = os.path.join(root, "smoke.md")
            assert run_smoke(base, out, root) == 1
            text = open(out, encoding="utf-8").read()
            assert "- /score 500" in text, text
            assert "stable: blocked" in text and "pages not at 200: /score" in text, text
            assert smoke.check_result(out) == 1
    finally:
        server.shutdown()


def test_clean_pages_are_eligible_and_check_passes():
    server, base = fake_server()
    try:
        with tempfile.TemporaryDirectory() as root:
            out = os.path.join(root, "smoke.md")
            assert run_smoke(base, out, root) == 0
            text = open(out, encoding="utf-8").read()
            for path in smoke.PAGES:
                assert "- %s 200" % path in text, (path, text)
            assert "architecture: answers" in text and "kit-doctor: clean" in text, text
            assert "stable: eligible" in text, text
            assert smoke.check_result(out) == 0
    finally:
        server.shutdown()


def test_doctor_problem_also_blocks_stable():
    server, base = fake_server()
    original = smoke.doctor
    smoke.doctor = lambda project: {"ok": False, "summary": "kit-doctor: 2 problem(s), 0 fixed.", "first": "PROBLEM stale file", "problems": 2}
    try:
        with tempfile.TemporaryDirectory() as root:
            out = os.path.join(root, "smoke.md")
            assert run_smoke(base, out, root, skip_doctor=False) == 1
            text = open(out, encoding="utf-8").read()
            assert "kit-doctor is not clean" in text and "stable: blocked" in text, text
    finally:
        smoke.doctor = original
        server.shutdown()


def test_report_sanitizes_personal_paths():
    address = "nobody@" + "example.invalid"
    text = smoke.sanitize(r"C:\Users\someone\a.txt " + address)
    assert "someone" not in text and "nobody" not in text and "***anonymized***" in text, text


def main():
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_") and callable(fn)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as exc:  # noqa: BLE001
            failed.append(name)
            print("FAIL %s: %s" % (name, exc))
    print("release_smoke: %d/%d cases passed" % (len(tests) - len(failed), len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
