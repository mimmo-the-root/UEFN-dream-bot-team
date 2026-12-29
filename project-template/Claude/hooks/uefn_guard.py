#!/usr/bin/env python3
"""uefn_guard.py - the two safety rules of the kit (T-725), in one place.

1. The kit acts only on UEFN projects: a .uefnproject file in the folder or in its parent, or the marker KIT-UEFN-PROJECT
   written by the kit installer. A foreign folder that merely has the same Claude/ layout is left byte for byte alone.
2. The kit stops only the console server it started: the process whose /whoami names THIS project, carries the kit id and
   a pid, and whose command line is the kit console server. Never "whatever listens on the port".

    from uefn_guard import eligible, stop_own_console
"""
import json
import os
import subprocess
import time
import urllib.request

SERVER_NAME = "agent-console-server"


def _has_project_file(folder):
    try:
        return any(n.endswith(".uefnproject") for n in os.listdir(folder))
    except OSError:
        return False


def plugin_layout_root(folder):
    """T-1064: the project root when `folder` is exactly <root>/Plugins/<name> or <root>/Plugins/<name>/Content and
    <root> holds the .uefnproject; else None. No other depth qualifies. Same rule in kit_install.py (profile)."""
    plugin = os.path.abspath(folder)
    if os.path.basename(plugin).lower() == "content":
        plugin = os.path.dirname(plugin)
    plugins = os.path.dirname(plugin)
    if os.path.basename(plugins).lower() != "plugins":
        return None
    root = os.path.dirname(plugins)
    return root if _has_project_file(root) else None


def is_uefn_project(folder):
    """True when `folder` is a UEFN project root or its Content folder (a .uefnproject file sits in it or in its parent),
    or the plugin folder or plugin Content of an old-layout project."""
    folder = os.path.abspath(folder)
    return (_has_project_file(folder) or _has_project_file(os.path.dirname(folder))
            or plugin_layout_root(folder) is not None)


def has_marker(folder):
    """True when the kit installer wrote KIT-UEFN-PROJECT here. A sync never creates it."""
    folder = os.path.abspath(folder)
    return any(os.path.isfile(os.path.join(c, "KIT-UEFN-PROJECT")) for c in (folder, os.path.join(folder, "Claude")))


def eligible(folder):
    return is_uefn_project(folder) or has_marker(folder)


def _norm(p):
    return os.path.normcase(os.path.abspath(str(p))).rstrip("\\/")


def command_line(pid):
    """Command line of a process, "" when unknown."""
    try:
        if os.name == "nt":
            ps = "(Get-CimInstance Win32_Process -Filter 'ProcessId=%d').CommandLine" % int(pid)
            return subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=15).stdout.strip()
        with open("/proc/%d/cmdline" % int(pid), "rb") as f:
            return f.read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
    except Exception:
        return ""


def whoami(port, timeout=2):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/whoami" % port, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def own_console_pid(project, port):
    """(pid, why). pid is set only when the listener on `port` is this project's kit console server."""
    who = whoami(port)
    if not isinstance(who, dict):
        return None, "nothing on port %d answers /whoami as a kit console" % port
    if _norm(who.get("project", "")) != _norm(project):
        return None, "the console on port %d belongs to another project: left alone" % port
    pid = who.get("pid")
    if not who.get("kit_id") or not str(pid).isdigit():
        return None, "the listener on port %d gives no kit id and pid: left alone" % port
    if SERVER_NAME not in command_line(pid):
        return None, "pid %s is not a kit console server process: left alone" % pid
    return int(pid), "own console"


def stop_own_console(project, port, killer=None):
    """Stop this project's own console server, and nothing else. Returns (pid or None, note)."""
    pid, why = own_console_pid(project, port)
    if pid is None:
        return None, why
    if killer is not None:
        killer(pid)
    elif os.name == "nt":
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True, timeout=10)
    else:
        os.kill(pid, 15)
    time.sleep(0.5)
    return pid, "stopped own console pid %d" % pid
