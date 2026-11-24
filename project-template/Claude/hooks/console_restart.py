#!/usr/bin/env python3
"""Restart the Agent Console server of THIS project and say which server came up.

Usage (from the project folder, the one that contains Claude/):  python Claude/hooks/console_restart.py
It stops whatever listens on the console port (any console server process, PowerShell or Python), starts the full Python
server (the PowerShell one only when Python's server file is missing) and prints one line with the answer of /whoami.
Exit code 0 = a new server answers, 1 = it does not answer. No other side effect.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE))
PORT = int(os.environ.get("KIT_CONSOLE_PORT") or "8765")


def whoami():
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/whoami" % PORT, timeout=2) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def stop_old():
    """Stop every console server process: by the command line (the PowerShell server owns the port as PID 4) and by the port."""
    me = os.getpid()
    if os.name == "nt":
        ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'agent-console-server' -and $_.ProcessId -ne %d } "
              "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" % me)
        try:
            subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, timeout=30)
        except Exception:
            pass
        try:
            out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, timeout=10).stdout
            for pid in {l.split()[-1] for l in out.splitlines() if (":%d " % PORT) in l and "LISTENING" in l}:
                if pid.isdigit() and pid not in ("0", "4", str(me)):
                    subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True, timeout=10)
        except Exception:
            pass
    else:
        subprocess.run("lsof -ti tcp:%d -sTCP:LISTEN | xargs -r kill" % PORT, shell=True, timeout=10)
    time.sleep(0.8)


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
    stop_old()
    kind = start_new()
    if not kind:
        print("console NOT restarted: no server file found in %s" % HERE)
        return 1
    for _ in range(30):
        time.sleep(0.5)
        w = whoami()
        if w and (not before or w.get("started_at") != before.get("started_at")):
            print("console restarted (%s server), started_at=%s, kit=%s. Press Ctrl+F5 on the console page." % (kind, w.get("started_at"), w.get("kit_version")))
            return 0
    print("console started (%s server) but /whoami does not answer yet: wait 5 seconds and run this again once." % kind)
    return 1


if __name__ == "__main__":
    sys.exit(main())
