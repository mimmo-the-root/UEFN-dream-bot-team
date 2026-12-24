#!/usr/bin/env python3
"""Restart the Agent Console server of THIS project and say which server came up.

Usage (from the project folder, the one that contains Claude/):  python Claude/hooks/console_restart.py
It stops this project's own console server only (never another program or another project's console, T-725), starts the full Python
server (the PowerShell one only when Python's server file is missing) and prints one line with the answer of /whoami.
Exit code 0 = a new server answers, 1 = it does not answer. No other side effect.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE))
PORT = int(os.environ.get("KIT_CONSOLE_PORT") or "8765")


def whoami():
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/whoami" % PORT, timeout=2) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def stop_old(project=PROJECT, port=PORT):
    """T-725: stop THIS project's own console server and nothing else (checked by /whoami project, kit id, pid and the command line).
    A foreign process that holds the port, or another project's console, is never stopped. Returns (pid or None, note)."""
    try:
        sys.path.insert(0, HERE)
        import uefn_guard
        pid, note = uefn_guard.stop_own_console(project, port)
    except Exception as e:   # no guard, no kill
        return None, "console not stopped (%s)" % str(e)[:80]
    time.sleep(0.8)
    return pid, note


def start_new():
    py = os.path.join(HERE, "agent-console-server.py")
    ps1 = os.path.join(HERE, "agent-console-server.ps1")
    kw = dict(cwd=PROJECT, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.name == "nt":
        kw.update(creationflags=0x00000008 | 0x08000000, close_fds=True)   # DETACHED_PROCESS | CREATE_NO_WINDOW
    else:
        kw.update(start_new_session=True)
    if os.path.isfile(py):
        subprocess.Popen([sys.executable, py] + ([str(PORT)] if PORT != 8765 else []), **kw)
        return "Python"
    if os.name == "nt" and os.path.isfile(ps1):
        subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1], **kw)
        return "PowerShell"
    return ""


def main():
    before = whoami()
    _pid, note = stop_old()
    if _pid is None and before is not None:   # something answers on the port and it is not ours: starting a second server would fail
        print(_msg("console_restart.console_not_restarted") % note)
        return 1
    kind = start_new()
    if not kind:
        print(_msg("console_restart.console_not_restarted_no_server") % HERE)
        return 1
    for _ in range(30):
        time.sleep(0.5)
        w = whoami()
        if w and (not before or w.get("started_at") != before.get("started_at")):
            print(_msg("console_restart.console_restarted_server_started_at") % (kind, w.get("started_at"), w.get("kit_version")))
            return 0
    print(_msg("console_restart.console_started_server_but_whoami") % kind)
    return 1


if __name__ == "__main__":
    sys.exit(main())
