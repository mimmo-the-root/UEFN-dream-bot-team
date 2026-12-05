#!/usr/bin/env python3
"""pkg-440: queue depth for Cod and OpenCode on the Architecture and Tasks pages."""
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
sys.path.insert(0, HOOKS)
import queue_depth as qd

NOW = int(time.time())
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


def mklab():
    root = tempfile.mkdtemp(prefix="console-queue-")
    lab = os.path.join(root, "Claude")
    for sub in ("relay/inbox", "relay/running", "relay/done", "relay/outbox", "logs"):
        os.makedirs(os.path.join(lab, sub))
    return root, lab


def pkg(lab, state, name, worker, extra="", age=None):
    path = os.path.join(lab, "relay", state, name)
    with open(path, "w", newline="\n") as f:
        f.write("id: %s\nworker: %s\n%sdo: job\n" % (name[:3], worker, extra))
    if age is not None:
        stamp = time.time() - age
        os.utime(path, (stamp, stamp))
    return path


def free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def start(root):
    port = free_port()
    env = dict(os.environ, UEFN_FAB_LAB=root, UEFN_KIT_NO_CONSOLE="1")
    server = subprocess.Popen([sys.executable, SERVER, str(port)], env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = "http://127.0.0.1:%d" % port
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/session", timeout=1).close()
            return server, base
        except Exception:
            time.sleep(0.2)
    server.terminate()
    raise AssertionError("console server did not start")


def stop(server):
    server.terminate()
    try:
        server.wait(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()


root, lab = mklab()
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(root, "global.json")
pkg(lab, "inbox", "501-cod-a.md", "cod", "parallel: yes\n")
pkg(lab, "inbox", "502-cod-b.md", "cod")
pkg(lab, "running", "500-cod-run.md", "cod")
os.makedirs(os.path.join(lab, "relay", "lease"), exist_ok=True)   # T-603: running needs a valid lease
with open(os.path.join(lab, "relay", "lease", "500.json"), "w") as _f:
    json.dump({"worker": "cod", "state": "running", "claimed_at": NOW - 30, "cursor": {"calls": 1, "commit": "", "moved_at": NOW - 30}}, _f)
pkg(lab, "done", "499-cod-done.md", "cod", age=600)
pkg(lab, "outbox", "498-cod.result.md", "cod", age=900)
pkg(lab, "inbox", "510-oc-a.md", "opencode", "parallel: yes\n", age=1800)
pkg(lab, "done", "511-oc-done.md", "opencode", age=300)
with open(os.path.join(lab, "logs", "watchdog-decisions.jsonl"), "w", newline="\n") as f:
    for age, worker, inbox, running, ready, decision in (
            (1800, "opencode", 1, 0, 1, "quiet-wait"),
            (300, "opencode", 1, 0, 1, "quiet-wait"),
            (10, "cod", 2, 1, 1, "busy")):
        f.write(json.dumps({"ts": NOW - age, "worker": worker, "inbox_count": inbox,
                            "running_count": running, "ready_count": ready,
                            "decision": decision, "reason": "fake"}) + "\n")

cod = qd.payload(lab, now=NOW)["workers"]["cod"]
oc = qd.payload(lab, now=NOW)["workers"]["opencode"]
check("cod counts come from the relay folders", (cod["inbox"], cod["running"], cod["ready"], cod["done_today"]) == (2, 1, 1, 2), cod)
check("cod with work running is not idle", cod["idle_since"] == 0, cod)
check("opencode counts come from the relay folders", (oc["inbox"], oc["running"], oc["ready"], oc["done_today"]) == (1, 0, 1, 1), oc)
check("idle since comes from watchdog decisions", abs(oc["idle_since"] - (NOW - 1800)) <= 2, oc)
check("one ready command is orange", cod["level"] == "orange" and oc["level"] == "orange", (cod, oc))

other_root, other = mklab()
for i in range(3):
    pkg(other, "inbox", "60%d-oc.md" % i, "cod", "parallel: yes\n", age=120)
pkg(other, "inbox", "610-oc-blocked.md", "opencode", "after: 999\n", age=600)
os.remove(os.path.join(other, "logs", "watchdog-decisions.jsonl")) if os.path.isfile(os.path.join(other, "logs", "watchdog-decisions.jsonl")) else None
levels = qd.payload(other, now=NOW)["workers"]
check("three ready commands are green", levels["cod"]["level"] == "green", levels["cod"])
check("zero ready commands are red", levels["opencode"]["level"] == "red", levels["opencode"])
check("idle since falls back to the oldest waiting command", abs(levels["cod"]["idle_since"] - (NOW - 120)) <= 2, levels["cod"])

server, base = start(root)
try:
    with urllib.request.urlopen(base + "/health", timeout=10) as response:
        health = json.loads(response.read().decode("utf-8"))
    with urllib.request.urlopen(base + "/queue-depth", timeout=10) as response:
        queue = json.loads(response.read().decode("utf-8"))
        cache = response.headers.get("Cache-Control", "").lower()
    check("the queue endpoint answers", queue.get("ok") is True and "workers" in queue, queue)
    check("the queue endpoint has no-cache", "no-store" in cache, cache)
    check("the queue endpoint carries the build id", queue.get("build_id") == health.get("build_id"), (queue.get("build_id"), health.get("build_id")))
    check("the endpoint reports both workers", set(queue.get("workers", {})) == {"cod", "opencode"}, queue.get("workers", {}))
    check("the endpoint reports the numbers", (queue["workers"]["cod"]["inbox"], queue["workers"]["opencode"]["done_today"]) == (2, 1), queue["workers"])
    pages = {}
    for path in ("/", "/docs", "/flow"):
        with urllib.request.urlopen(base + path, timeout=10) as response:
            pages[path] = response.read().decode("utf-8")
            check(path + " has no-cache", "no-store" in response.headers.get("Cache-Control", "").lower())
    for path, card in (("/", "queueTasks"), ("/docs", "queueTasks"), ("/flow", "archQueue")):
        html = pages[path]
        check(path + " has the queue card", 'id="' + card + '"' in html)
        check(path + " reads the queue endpoint", "/queue-depth" in html)
        check(path + " names the five numbers and both workers",
              all(x in html for x in ("inbox", "running", "ready", "done today", "idle since", "Cod", "OpenCode")))
    check("the build id is still injected in every page", all(health["build_id"] in pages[p] for p in pages))
    check("the Architecture build banner is untouched",
          'id="archBuildBanner"' in pages["/flow"] and "new version: press Ctrl+F5" in pages["/flow"])
finally:
    stop(server)

print("\nAll console queue depth tests OK" if not fails else "\nFAILURES: " + ", ".join(fails))
sys.exit(1 if fails else 0)
