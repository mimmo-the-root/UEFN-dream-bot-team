#!/usr/bin/env python3
"""T-1036: a session of one project replaces the kit console left running by another project, and nothing else.
Temp folders and dummy local servers only, on free ports."""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import console_restart  # noqa: E402
import uefn_guard  # noqa: E402

FAKE = r'''
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
port, project, kit = int(sys.argv[1]), sys.argv[2], sys.argv[3]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        b = json.dumps({"project": project, "kit_id": kit, "pid": os.getpid()}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", port), H).serve_forever()
'''
fails, procs = [], []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def server(script_name, project, kit="k"):
    path = os.path.join(tempfile.mkdtemp(prefix="t1036-"), script_name)
    open(path, "w").write(FAKE)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    proc = subprocess.Popen([sys.executable, path, str(port), project, kit], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs.append(proc)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
            break
        except OSError:
            time.sleep(0.2)
    return proc, port


def gone(proc):
    for _ in range(20):
        if proc.poll() is not None:
            return True
        time.sleep(0.2)
    return False


mine = tempfile.mkdtemp(prefix="t1036-mine-")
theirs = tempfile.mkdtemp(prefix="t1036-theirs-")
try:
    other, port = server("agent-console-server.py", theirs)
    pid, note = console_restart.stop_old(mine, port)
    check("another project's kit console is stopped", pid == other.pid and gone(other), note)
    nokit, port = server("agent-console-server.py", theirs, "")
    pid, note = console_restart.stop_old(mine, port)
    check("a server with no kit id is left alone", pid is None and nokit.poll() is None, note)
    look, port = server("other-server.py", theirs)
    pid, note = console_restart.stop_old(mine, port)
    check("a process that is not a kit console server is left alone", pid is None and look.poll() is None, note)

    # the session-start script: the block that adds the answering console to the list of servers to stop
    if os.name == "nt":
        ps1 = open(os.path.join(HOOKS, "session-start-reminder.ps1"), encoding="utf-8").read()
        block = ps1.split("# T-849 begin", 1)[1].split("# T-849 end", 1)[0].split("\n", 1)[1]
        con, _p = server("agent-console-server.py", theirs)
        for label, who_pid, kit, expected in (("another project's console", con.pid, "k", True),
                                              ("a server with no kit id", con.pid, "", False),
                                              ("a process that is not a console", look.pid, "k", False)):
            script = ("$servers=@(); $thisProject='C:\\mine'; $who=[pscustomobject]@{project='C:\\theirs';pid=%d;kit_id='%s'}\n%s\n"
                      "@($servers | ForEach-Object { $_.ProcessId }) -join ','") % (who_pid, kit, block)
            out = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=60).stdout.strip()
            check("session start: %s %s" % (label, "is stopped" if expected else "is left alone"),
                  (out == str(who_pid)) if expected else (out == ""), out)

    # the real server: project A's console is running, project B runs its own restart script
    labs = []
    for name in ("a", "b"):
        lab = os.path.join(tempfile.mkdtemp(prefix="t1036-%s-" % name), "Claude")
        shutil.copytree(os.path.join(ROOT, "project-template", "Claude", "hooks"), os.path.join(lab, "hooks"),
                        ignore=shutil.ignore_patterns("__pycache__", "_bak*"))
        shutil.copy(os.path.join(ROOT, "project-template", "Claude", "KIT-VERSION"), lab)
        os.makedirs(os.path.join(lab, "logs"))
        os.makedirs(os.path.join(lab, "docs"))
        labs.append(lab)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    env = dict(os.environ, USERPROFILE=os.path.dirname(labs[0]), HOME=os.path.dirname(labs[0]), UEFN_NO_ROUTER="1",
               KIT_CONSOLE_PORT=str(port))
    a = subprocess.Popen([sys.executable, os.path.join(labs[0], "hooks", "agent-console-server.py"), str(port)],
                         cwd=os.path.dirname(labs[0]), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs.append(a)
    for _ in range(60):
        if uefn_guard.whoami(port):
            break
        time.sleep(0.25)
    out = subprocess.run([sys.executable, os.path.join(labs[1], "hooks", "console_restart.py")], env=env,
                         capture_output=True, text=True, timeout=60)
    who = uefn_guard.whoami(port) or {}
    check("real server: A's console is stopped and B's answers on the same port",
          gone(a) and "t1036-b-" in str(who.get("project", "")),"%s | %s" % (out.stdout.strip(), who.get("project")))
    if str(who.get("pid", "")).isdigit() and "t1036-" in str(who.get("project", "")):
        os.kill(int(who["pid"]), 15)   # the server this test started
finally:
    for p in procs:
        if p.poll() is None:
            p.kill()
print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
