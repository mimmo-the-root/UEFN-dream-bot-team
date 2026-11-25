"""free_tokens.py counts free tokens by provider and exposes them on the console."""
import importlib.util
import http.server
import json
import os
import socketserver
import sys
import tempfile
import threading
import urllib.request
from datetime import datetime, timezone

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(root, "tools"))
import free_tokens as ft

NOW = datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)


def seed(tmp):
    claude = os.path.join(tmp, "Claude")
    os.makedirs(os.path.join(claude, "logs"), exist_ok=True)
    os.makedirs(os.path.join(claude, "plan", "telemetry"), exist_ok=True)
    os.makedirs(os.path.join(claude, "community"), exist_ok=True)
    router = os.path.join(tmp, "routing.json")
    with open(router, "w", encoding="utf-8") as handle:
        json.dump({"free_tier": ["openrouter", "opencode"], "chain": ["p1"]}, handle)
    runs = os.path.join(claude, "plan", "telemetry", "runs.jsonl")
    with open(runs, "w", encoding="utf-8") as handle:
        for row in [
            {"src": "opencode_telemetry", "worker": "opencode", "provider": "opencode", "model": "big-pickle",
             "ts": "2026-11-25T10:00:00Z", "tokens_in": 10, "tokens_out": 5, "tokens_cache": 3},
            {"src": "telemetry_run", "agent": "coder", "provider": "openrouter", "model": "qwen",
             "ts": "2026-11-25T09:00:00Z", "tokens_in": 20, "tokens_out": 7, "tokens_cache": 2},
            {"src": "telemetry_run", "agent": "coder", "provider": "openrouter", "model": "qwen",
             "ts": "2026-11-05T09:00:00Z", "tokens_in": 1, "tokens_out": 1, "tokens_cache": 0},
            {"src": "telemetry_run", "agent": "coder", "provider": "paid1", "model": "sonnet",
             "ts": "2026-11-25T09:00:00Z", "tokens_in": 100, "tokens_out": 100, "tokens_cache": 0},
        ]:
            handle.write(json.dumps(row) + "\n")
    ledger = os.path.join(claude, "logs", "token-ledger.json")
    with open(ledger, "w", encoding="utf-8") as handle:
        json.dump({"tasks": {"T-1": {"provider": "openrouter", "model": "qwen", "day": "2026-11-24",
                                     "tokens": {"input": 4, "output": 2, "cache": {"read": 1, "write": 1}}}}}, handle)
    return runs, ledger, router


def test_free_tokens_sums_per_provider_and_day():
    with tempfile.TemporaryDirectory() as tmp:
        runs, ledger, router = seed(tmp)
        p = ft.compute(tmp, NOW, runs, ledger, router)
        by = {(x["provider"], x["model"]): x for x in p["by_provider"]}
        assert set(by) == {("opencode", "big-pickle"), ("openrouter", "qwen")}, p
        assert (by[("openrouter", "qwen")]["tokens_in"], by[("openrouter", "qwen")]["tokens_out"],
                by[("openrouter", "qwen")]["tokens_cache"]) == (25, 10, 4), p
        assert (by[("opencode", "big-pickle")]["tokens_in"], by[("opencode", "big-pickle")]["tokens_out"],
                by[("opencode", "big-pickle")]["tokens_cache"]) == (10, 5, 3), p
        assert p["total"] == 57 and p["today"] == 47 and p["week"] == 55, p
        assert by[("opencode", "big-pickle")]["last_used"] == "2026-11-25", p


def test_missing_sources_are_skipped():
    with tempfile.TemporaryDirectory() as tmp:
        p = ft.compute(tmp, NOW, os.path.join(tmp, "no-runs.jsonl"),
                       os.path.join(tmp, "no-ledger.json"), os.path.join(tmp, "no-routing.json"))
        assert p["today"] == 0 and p["week"] == 0 and p["total"] == 0, p
        assert p["by_provider"] == [] and p["by_day"] == {}, p


def test_console_endpoints_answer_free_tokens():
    with tempfile.TemporaryDirectory() as tmp:
        hooks = os.path.join(root, "project-template", "Claude", "hooks")
        spec = importlib.util.spec_from_file_location("free_tokens_console", os.path.join(hooks, "agent-console-server.py"))
        srv = importlib.util.module_from_spec(spec)
        saved = sys.argv
        sys.argv = ["x", "0"]
        try:
            spec.loader.exec_module(srv)
        finally:
            sys.argv = saved
        srv.ROOT = os.path.join(tmp, "Claude", "hooks")
        srv.PROJECT_DIR = tmp
        os.makedirs(os.path.join(tmp, "Claude", "community"), exist_ok=True)
        with open(os.path.join(tmp, "Claude", "community", "free-tokens.json"), "w", encoding="utf-8") as handle:
            json.dump({"today": 18, "week": 55, "total": 57, "by_provider": [{"provider": "opencode"}]}, handle)
        class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
        httpd = Server(("127.0.0.1", 0), srv.Handler)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            base = "http://127.0.0.1:%d" % httpd.server_address[1]
            free = json.loads(urllib.request.urlopen(base + "/free-tokens", timeout=5).read().decode("utf-8"))
            numbers = json.loads(urllib.request.urlopen(base + "/kit-numbers", timeout=5).read().decode("utf-8"))
        finally:
            httpd.shutdown()
            httpd.server_close()
        assert free["today"] == 18 and free["total"] == 57, free
        assert numbers["free_tokens_today"] == 18 and numbers["free_tokens_total"] == 57, numbers


test_free_tokens_sums_per_provider_and_day()
test_missing_sources_are_skipped()
test_console_endpoints_answer_free_tokens()
print("free_tokens ok")
