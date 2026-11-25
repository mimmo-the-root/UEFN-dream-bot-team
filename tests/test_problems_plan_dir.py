#!/usr/bin/env python3
"""T-239: GET /problems must read the live Claude/plan folder (not Content/plan), keep the old layout, and merge both without duplicates."""
import contextlib
import importlib.util
import http.server
import json
import os
import socketserver
import sys
import tempfile
import threading
import urllib.error
import urllib.request

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")


def load_server(tmp):
    os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
    os.environ["CLAUDE_PROJECT_DIR"] = tmp
    spec = importlib.util.spec_from_file_location("problems_plan_dir_console", os.path.join(hooks, "agent-console-server.py"))
    srv = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = ["x", "0"]
    try:
        spec.loader.exec_module(srv)
    finally:
        sys.argv = saved
    srv.ROOT = os.path.join(tmp, "Claude", "hooks")
    srv.PROJECT_DIR = tmp
    return srv


def write_problems(folder, lines):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "PROBLEMS-FROM-COD.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("".join(line + "\n" for line in lines))


@contextlib.contextmanager
def running(srv):
    class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    httpd = Server(("127.0.0.1", 0), srv.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % httpd.server_address[1]

    def call(path, body=None):
        headers = {"Content-Type": "application/json", "X-Router-Action": "1", "Origin": base}
        req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode("utf-8"), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8") or "{}")

    try:
        yield call
    finally:
        httpd.shutdown()
        httpd.server_close()


def get_problems(call):
    status, data = call("/problems")
    assert status == 200, (status, data)
    return data


def texts(data):
    return [item["text"] for item in data["items"]]


def test_problems_read_live_claude_plan():
    with tempfile.TemporaryDirectory(prefix="problemsplan_") as tmp:
        os.makedirs(os.path.join(tmp, "Claude", "hooks"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "Claude", "relay"), exist_ok=True)
        live = os.path.join(tmp, "Claude", "plan")
        write_problems(live, ["2026-11-25|Live ref|Live problem from Claude plan",
                              "2026-11-24|Live done|Handled live line [HANDLED 2026-11-24 10:00]"])
        srv = load_server(tmp)
        assert srv.plan_dir() == live, srv.plan_dir()
        with running(srv) as call:
            data = get_problems(call)
        assert data["open"] == 1 and data["closed"] == 1, data
        assert texts(data) == ["2026-11-25|Live ref|Live problem from Claude plan",
                               "2026-11-24|Live done|Handled live line"], data


def test_problems_merge_both_folders_without_duplicates():
    with tempfile.TemporaryDirectory(prefix="problemsplan_") as tmp:
        os.makedirs(os.path.join(tmp, "Claude", "hooks"), exist_ok=True)
        shared = "2026-11-25|Shared ref|Problem present in both folders"
        write_problems(os.path.join(tmp, "Claude", "plan"), [shared])
        write_problems(os.path.join(tmp, "plan"), [shared, "2026-11-25|Old ref|Legacy-only problem"])
        srv = load_server(tmp)
        with running(srv) as call:
            data = get_problems(call)
        assert data["open"] == 2, data
        assert sorted(texts(data)) == sorted([shared, "2026-11-25|Old ref|Legacy-only problem"]), data


def test_old_layout_still_works_and_marks_handled():
    with tempfile.TemporaryDirectory(prefix="problemsplan_") as tmp:
        os.makedirs(os.path.join(tmp, "Claude", "hooks"), exist_ok=True)
        old = os.path.join(tmp, "plan")
        line = "2026-11-25|Old ref|Old layout problem"
        write_problems(old, [line])
        srv = load_server(tmp)
        assert srv.plan_dir() == old, srv.plan_dir()
        with running(srv) as call:
            data = get_problems(call)
            assert data["open"] == 1 and texts(data) == [line], data
            lid = data["items"][0]["line_id"]
            status, marked = call("/problems/handled", {"line_id": lid})
            assert status == 200 and marked["marked"] is True, (status, marked)
            data = get_problems(call)
        assert data["open"] == 0 and data["closed"] == 1, data
        with open(os.path.join(old, "PROBLEMS-FROM-COD.md"), encoding="utf-8") as handle:
            assert "[HANDLED " in handle.read()


test_problems_read_live_claude_plan()
test_problems_merge_both_folders_without_duplicates()
test_old_layout_still_works_and_marks_handled()
print("problems plan dir ok")
