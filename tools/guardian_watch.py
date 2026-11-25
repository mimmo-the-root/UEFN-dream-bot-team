#!/usr/bin/env python3
"""Guardian of the guardian: keeps exactly ONE pipeline guardian per lab and traces what it saw.

Usage: python tools/guardian_watch.py --lab LAB [--apply] [--json]

Runs as a pipeline component (every cycle). It lists the running processes whose command line holds pipeline_guardian.py
and "supervise" for this lab (the same lab path, or no --lab at all), counts a launcher and its child as ONE instance, and
finds the instance it runs in. Rule: the NEWEST instance survives; every older instance of the lab is killed (its launcher child too, nothing else) (Windows: taskkill /F on the pid only, never the tree). Because only older instances are killed, two guardians can
never kill each other. Run by hand (no guardian above it) it only reports. Without --apply it never kills.
Every pass appends one row to LAB/logs/guardian-watch.jsonl (time, mine, instances with pid / age / command head, action,
killed), capped at 500 rows, so a repeat can be traced to the condition that multiplied the guardian.
Exit 0 always (usage error 2). Stdlib only.
"""
import argparse
import json
import os
import subprocess
import sys
import time

CAP = 500
PS = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'pipeline_guardian' } | ForEach-Object { "
      "[pscustomobject]@{pid=[int]$_.ProcessId; ppid=[int]$_.ParentProcessId; "
      "created=[double]($_.CreationDate.ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds; cmd=$_.CommandLine} } "
      "| ConvertTo-Json -Compress")


def list_processes():
    """[{pid, ppid, created (epoch), cmd}] of every process with pipeline_guardian in its command line."""
    try:
        if os.name == "nt":
            out = subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True, timeout=60).stdout.strip()
            data = json.loads(out) if out else []
            return [data] if isinstance(data, dict) else data
        out = subprocess.run(["ps", "-eo", "pid=,ppid=,etimes=,args="], capture_output=True, text=True, timeout=30).stdout
        now, rows = time.time(), []
        for ln in out.splitlines():
            parts = ln.split(None, 3)
            if len(parts) == 4 and "pipeline_guardian" in parts[3]:
                rows.append({"pid": int(parts[0]), "ppid": int(parts[1]), "created": now - int(parts[2]), "cmd": parts[3]})
        return rows
    except Exception:
        return []


def norm(p):
    return os.path.normcase(os.path.normpath(p.replace("/", os.sep).replace("\\", os.sep))).strip('"')


def for_this_lab(cmd, lab):
    if "supervise" not in cmd or "guardian_watch" in cmd:
        return False
    low = cmd.replace("/", "\\").lower()
    if "--lab" not in low:
        return True
    return norm(lab).replace("/", "\\").lower() in low


def instances(procs, lab):
    """One entry per guardian instance: a child whose parent is also a guardian process belongs to the parent (py launcher)."""
    mine = [p for p in procs if for_this_lab(str(p.get("cmd") or ""), lab)]
    pids = {p["pid"] for p in mine}
    roots = [p for p in mine if p.get("ppid") not in pids]
    kids = {}
    for p in mine:
        if p.get("ppid") in pids:
            kids.setdefault(p["ppid"], []).append(p["pid"])
    for r in roots:
        r["children"] = kids.get(r["pid"], [])
    return sorted(roots, key=lambda x: x.get("created") or 0)


def my_instance(inst, procs_all, pid, ppid=None):
    """The instance this process runs under: walk up the parents until one is an instance (or give up)."""
    by = {p["pid"]: p for p in procs_all}
    ids = {i["pid"]: i for i in inst}
    for i in inst:
        ids.update({c: i for c in i.get("children", [])})
    cur, seen = pid, set()
    if pid not in by and ppid:  # the watch itself is not listed (no "pipeline_guardian" in its command line): start at its parent
        cur = ppid
    while cur and cur not in seen:
        if cur in ids:
            return ids[cur]
        seen.add(cur)
        cur = (by.get(cur) or {}).get("ppid")
    return None


def kill_cmd(pid):
    """One process only, never the tree (/T): a guardian's child may be an integrate run in the middle of a git merge."""
    return ["taskkill", "/PID", str(pid), "/F"]


def kill(pid):
    try:
        if os.name == "nt":
            return subprocess.run(kill_cmd(pid), capture_output=True, text=True, timeout=30).returncode == 0
        os.kill(pid, 15)
        return True
    except Exception:
        return False


def run(lab, apply=False, procs=None, pid=None, killer=kill, now=None, ppid=None):
    now = now or time.time()
    procs = list_processes() if procs is None else procs
    pid = pid or os.getpid()
    inst = instances(procs, lab)
    me = my_instance(inst, procs, pid, os.getppid() if ppid is None else ppid)
    row = {"time": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)), "ts": int(now), "mine": me["pid"] if me else None,
           "instances": [{"pid": i["pid"], "children": i.get("children", []), "age_min": int((now - (i.get("created") or now)) / 60),
                          "cmd": " ".join(str(i.get("cmd") or "").split())[:110]} for i in inst], "action": "ok", "killed": []}
    if len(inst) > 1:
        if me is None:
            row["action"] = "report-only (not running under a guardian)"
        else:
            old = [i for i in inst if (i.get("created") or 0) < (me.get("created") or 0) and i["pid"] != me["pid"]]
            if not old:
                row["action"] = "multiple, this one is the oldest: the newer guardian cleans up"
            elif not apply:
                row["action"] = "would-kill"
                row["killed"] = [i["pid"] for i in old]
            else:
                row["action"] = "killed-old"
                row["killed"] = [i["pid"] for i in old if killer(i["pid"])]
                for i in old:  # its own launcher child, one by one; anything the guardian started (integrate, tests) keeps running
                    for c in i.get("children", []):
                        killer(c)
    row["count"] = len(inst)
    return row


def append_capped(path, row):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(path, "rb") as f:
        lines = [x for x in f.read().split(b"\n") if x.strip()]
    if len(lines) > CAP:
        with open(path, "wb") as f:
            f.write(b"\n".join(lines[-CAP:]) + b"\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="guardian_watch.py", description=__doc__.split("\n")[0])
    ap.add_argument("--lab", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    row = run(os.path.abspath(args.lab), args.apply)
    try:
        if row["count"] > 1 or row["action"] != "ok":
            append_capped(os.path.join(args.lab, "logs", "guardian-watch.jsonl"), row)
        else:  # one guardian: a quiet heartbeat row every 12th minute-slot would be noise, keep only the latest state
            with open(os.path.join(args.lab, "logs", "guardian-watch.last.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(row, f)
    except OSError:
        pass
    print(json.dumps(row) if args.json else "guardians: %d | %s%s" % (row["count"], row["action"], (" " + str(row["killed"])) if row["killed"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
