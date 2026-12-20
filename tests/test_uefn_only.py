#!/usr/bin/env python3
"""T-725: the kit acts only on UEFN projects and stops only its own console. Temp folders and dummy local servers only;
nothing of the owner's projects is touched and no real console is stopped."""
import hashlib
import os
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import uefn_guard  # noqa: E402
import sync_lab_from_repo  # noqa: E402
import kit_sync  # noqa: E402
import console_restart  # noqa: E402

fails = []
procs = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def tree_hash(root):
    h = hashlib.md5()
    for dp, dn, fn in sorted(os.walk(root)):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, root).encode())
            h.update(open(p, "rb").read())
    return h.hexdigest()


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def alive(proc):
    return proc.poll() is None


def wait_port(port, secs=10):
    end = time.time() + secs
    while time.time() < end:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
            return True
        except OSError:
            time.sleep(0.2)
    return False


def lab_in(project_root):
    content = os.path.join(project_root, "Content")
    os.makedirs(os.path.join(content, "Claude", "hooks"), exist_ok=True)
    with open(os.path.join(content, "Claude", "hooks", "old.txt"), "w") as f:
        f.write("old")
    with open(os.path.join(content, "CLAUDE.md"), "w") as f:
        f.write("mine")
    return content


# 1. a folder with the same layout but no UEFN markers is left untouched
foreign = lab_in(tempfile.mkdtemp(prefix="t725-foreign-"))
before = tree_hash(foreign)
check("is_uefn_project is false for the look-alike", not uefn_guard.is_uefn_project(foreign) and not uefn_guard.eligible(foreign))
rc = sync_lab_from_repo.main([foreign])
check("sync_lab_from_repo refuses it (rc 3) and changes nothing", rc == 3 and tree_hash(foreign) == before)
check("kit_sync agrees (same helper)", not kit_sync.eligible_for_sync(foreign) and kit_sync.is_uefn_project is uefn_guard.is_uefn_project)

# 2. a real UEFN layout (.uefnproject next to Content) is still updated
real_root = tempfile.mkdtemp(prefix="t725-real-")
open(os.path.join(real_root, "demo.uefnproject"), "w").write("{}")
real = lab_in(real_root)
check("is_uefn_project is true with a .uefnproject in the parent", uefn_guard.is_uefn_project(real))
rc = sync_lab_from_repo.main([real])
check("sync_lab_from_repo updates a real UEFN layout", rc in (0, None) and os.path.isfile(os.path.join(real, "Claude", "hooks", "uefn_guard.py")))
marker_root = tempfile.mkdtemp(prefix="t725-marker-")
os.makedirs(os.path.join(marker_root, "Claude"))
open(os.path.join(marker_root, "Claude", "KIT-UEFN-PROJECT"), "w").write("")
check("the installer's marker also counts", uefn_guard.eligible(marker_root))

# 3. a foreign process that holds the port is NOT killed
port = free_port()
foreign_srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=tempfile.gettempdir())
procs.append(foreign_srv)
check("dummy foreign listener is up", wait_port(port))
project = tempfile.mkdtemp(prefix="t725-proj-")
pid, note = uefn_guard.stop_own_console(project, port)
time.sleep(0.5)
check("foreign listener: nothing stopped, said why", pid is None and alive(foreign_srv) and "left alone" in note or "nothing on port" in note, note)
pid2, note2 = console_restart.stop_old(project, port)
check("console_restart.stop_old leaves the foreign listener alive", pid2 is None and alive(foreign_srv), note2)

# 4. another project's console (answers /whoami with a different project) is NOT killed
FAKE = r'''
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
port, project = int(sys.argv[1]), sys.argv[2]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        b = json.dumps({"project": project, "kit_id": "k", "pid": os.getpid()}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", port), H).serve_forever()
'''
hooks_dir = os.path.join(tempfile.mkdtemp(prefix="t725-own-"), "Claude", "hooks")
os.makedirs(hooks_dir)
fake = os.path.join(hooks_dir, "agent-console-server.py")
open(fake, "w").write(FAKE)
own_project = os.path.dirname(os.path.dirname(hooks_dir))
other_port = free_port()
other = subprocess.Popen([sys.executable, fake, str(other_port), os.path.join(own_project, "SOMEWHERE-ELSE")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
procs.append(other)
check("dummy console of another project is up", wait_port(other_port))
pid3, note3 = uefn_guard.stop_own_console(own_project, other_port)
time.sleep(0.5)
check("another project's console is left alone", pid3 is None and alive(other), note3)

# 5. the own console (pid, project, kit id and the kit console command line) IS stopped
own_port = free_port()
own = subprocess.Popen([sys.executable, fake, str(own_port), own_project], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
procs.append(own)
check("dummy own console is up", wait_port(own_port))
pid4, note4 = uefn_guard.stop_own_console(own_project, own_port)
for _ in range(20):
    if not alive(own):
        break
    time.sleep(0.2)
check("own console is stopped", pid4 == own.pid and not alive(own), "%s %s" % (pid4, note4))

# 6. same pid and project but a command line that is not the kit console: not stopped
not_console = os.path.join(tempfile.mkdtemp(prefix="t725-nc-"), "other-server.py")
open(not_console, "w").write(FAKE)
nc_port = free_port()
nc = subprocess.Popen([sys.executable, not_console, str(nc_port), own_project], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
procs.append(nc)
check("dummy look-alike is up", wait_port(nc_port))
pid5, note5 = uefn_guard.stop_own_console(own_project, nc_port)
time.sleep(0.5)
check("a process whose command line is not the kit console is left alone", pid5 is None and alive(nc), note5)

# 7. T-806: kit_sync.restart_console goes through the same guard: another project's console and a look-alike are NOT stopped
r_other = kit_sync.restart_console(own_project, port=other_port)
time.sleep(0.5)
check("restart_console refuses another project's console", r_other == "" and alive(other), r_other)
r_nc = kit_sync.restart_console(own_project, port=nc_port)
time.sleep(0.5)
check("restart_console refuses a process whose command line is not the kit console", r_nc == "" and alive(nc), r_nc)

# 8. T-806: the session-start path match does not accept a sibling folder that starts with the project name
import re as _re
ps1 = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "session-start-reminder.ps1"), encoding="utf-8").read()
m = _re.search(r"\$_\.CommandLine -match (\(\[regex\]::Escape\(\$projectDir\.TrimEnd\('\\', '/'\)\) \+ '(?:[^']|'')*'\))", ps1)
check("the session-start script carries the exact-folder match", m is not None)
if m and os.name == "nt":
    probe = (r"$projectDir='C:\\Games\\proj'; $cases=@('python C:\\Games\\proj\\Claude\\hooks\\agent-console-server.py','python \"C:\\Games\\proj\\Claude\\hooks\\agent-console-server.py\"',"
             r"'python C:\\Games\\proj2\\Claude\\hooks\\agent-console-server.py','python C:\\Games\\proj-old\\x.py','python c:\\games\\PROJ\\x.py'); "
             r"foreach($c in $cases){ ($c -match " + m.group(1) + r") }")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", probe], capture_output=True, text=True, timeout=60).stdout.split()
    check("own folder matches, a sibling that starts with the same name does not (proj2, proj-old)", out == ["True", "True", "False", "False", "True"], out)

for p in procs:
    if alive(p):
        p.kill()
print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
