#!/usr/bin/env python3
"""Console button "Fix these tasks": turns a list of ROADMAP task ids into ONE relay command for Claude Code.
Only validated ids go in: each must be T-<3 digits>, exist in Claude/docs/ROADMAP.md and still be open. The command text is a fixed
template; no task text, path or free text from the page is ever copied into it.
Usage: python fix_request.py <project dir> [--dry] T-002 T-003      (prints one JSON line {"ok", "id", "file", "ids", "prompt"} or {"ok": false, "error"})"""
import json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OPEN = re.compile(r"^(to do|todo|in progress|blocked|da fare|in corso|bloccat\w*|wip)\b", re.I)
TEMPLATE = """id: {id}
title: Fix {n} roadmap task(s): {ids}
risk: medium
needs_owner: no
needs_mcp: no
parallel: no
do: |
  The owner pressed "Fix" on the console for these ROADMAP tasks: {ids}.
  Read each task in Claude/docs/ROADMAP.md (and the BUGS.md / AUDIT.md / PERFORMANCE.md entry named in its Source). Work on them one at a time, most serious first (major, then medium, then the rest).
  For each: set it In progress, make the change its acceptance criteria describe, run the checks (/verse-check and the review gates of the kit), and have planner-docs mark it Done only after the reviewers pass.
  Stop at the first task that fails twice, say which one and why, and leave the rest To do. Do not start any task that is not in this list.
report: for each task id: done, failed (why) or not started; then one line on what to test in play.
"""


def _tasks(project):
    """Every task row of ROADMAP.md, also those after a blank line or a comment (real tables are often grouped by hand)."""
    p = os.path.join(project, "Claude", "docs", "ROADMAP.md")
    if not os.path.isfile(p):
        return {}
    head = None
    out = {}
    for line in open(p, encoding="utf-8", errors="replace").read().replace("\r\n", "\n").split("\n"):
        if head is None and re.match(r"^\|\s*ID\s*\|", line, re.I) and re.search(r"\|\s*Feature\s*\|", line, re.I):  # not the Phases table, which also starts with ID
            head = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        elif head and re.match(r"^\|\s*T-\d{3}\s*\|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            out[cells[0]] = dict(zip(head, cells))
    return out


def _next_id(rdir):
    n = 0
    for sub in ("inbox", "running", "done", "outbox", "_moved", "later", "withdrawn"):
        d = os.path.join(rdir, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                m = re.match(r"^\.?(\d{3,})", f)
                if m:
                    n = max(n, int(m.group(1)))
    return "%03d" % (n + 1)


def _fix_cmds(project):
    """The fix commands of this project, by place: inbox = scheduled (waiting), running = in progress, done = finished. Newest first."""
    out = []
    for sub, state in (("inbox", "scheduled"), ("running", "running"), ("done", "done")):
        d = os.path.join(project, "Claude", "relay", sub)
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            m = re.match(r"^(\d{3})-fix-tasks\.md$", f)
            if not m:
                continue
            try:
                head = open(os.path.join(d, f), encoding="utf-8", errors="replace").read(600)
            except OSError:
                continue
            t = re.search(r"^title:.*?:\s*((?:T-\d{3}(?:,\s*)?)+)", head, re.M)
            item = {"id": m.group(1), "state": state, "ids": re.findall(r"T-\d{3}", t.group(1)) if t else []}
            if state == "done":   # the outcome Claude Code wrote: finished does not mean every task was fixed
                try:
                    rt = open(os.path.join(project, "Claude", "relay", "outbox", f.replace(".md", ".result.md")), encoding="utf-8", errors="replace").read(2000)
                    sm = re.search(r"^Status:\s*(.+)$", rt, re.M)
                    if sm:
                        item["result"] = sm.group(1).strip()[:200]
                except OSError:
                    pass
            out.append(item)
    return sorted(out, key=lambda x: x["id"], reverse=True)


def relay_state(project):
    """Is a session polling the mailbox? The worker rewrites outbox/HEARTBEAT.md at every poll (every 120 s idle, 300 s when blocked), so a file older than 6 minutes means nobody is listening."""
    rl = os.path.join(project, "Claude", "relay")
    if os.path.exists(os.path.join(rl, "STOP")):
        return {"alive": False, "age": None, "why": "stopped"}
    hb = os.path.join(rl, "outbox", "HEARTBEAT.md")
    try:
        age = int(time.time() - os.path.getmtime(hb))
    except OSError:
        return {"alive": False, "age": None, "why": "never started"}
    return {"alive": age <= 360, "age": age, "why": "" if age <= 360 else "no poll for %d min" % (age // 60)}


def status(project):
    """{"active": the fix running, else the oldest waiting (or None), "queue": every fix waiting or running, oldest first, "busy": {task id: "scheduled"|"running"}, "last": the newest finished one (or None)}.
    The console shows Scheduled / In progress / Done from this; a task already in a waiting or running fix cannot be queued twice, any other task can."""
    cmds = _fix_cmds(project)
    queue = sorted([c for c in cmds if c["state"] in ("scheduled", "running")], key=lambda x: x["id"])
    act = next((c for c in queue if c["state"] == "running"), queue[0] if queue else None)
    busy = {}
    for c in queue:
        for i in c["ids"]:
            if busy.get(i) != "running":
                busy[i] = c["state"]
    last = next((c for c in cmds if c["state"] == "done"), None)
    return {"active": act, "queue": queue, "busy": busy, "last": last, "relay": relay_state(project), "switch": switch_state(project)}


MARK = "source: console-switch"   # header line of a command the switch created: turning it off parks it in relay/withdrawn


def _packages(project):
    """Packages waiting in later, queued in inbox or running: [{"sub", "file", "ids", "made"}]. The T-id in the file name wins over the ids in the title."""
    out = []
    for sub in ("running", "inbox", "later"):
        d = os.path.join(project, "Claude", "relay", sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not re.match(r"^\d{3,}-.*\.md$", f) or f.endswith(".result.md"):
                continue
            try:
                head = open(os.path.join(d, f), encoding="utf-8", errors="replace").read(800)
            except OSError:
                continue
            m = re.match(r"^\d+-t-(\d{3})-", f, re.I)
            t = re.search(r"^title:(.*)$", head, re.M)
            ids = ["T-" + m.group(1)] if m else sorted(set(re.findall(r"\bT-\d{3}\b", t.group(1)))) if t else []
            out.append({"sub": sub, "file": f, "ids": ids, "made": bool(re.search("^" + MARK + r"\s*$", head, re.M))})
    return out


def switch_state(project):
    """{task id: {"running": bool, "locked": why the switch cannot be turned off, or ""}} for every task that is in the pipeline (queued or running)."""
    out = {}
    for p in _packages(project):
        if p["sub"] == "later":
            continue
        for i in p["ids"]:
            s = out.setdefault(i, {"running": False, "locked": ""})
            if p["sub"] == "running":
                s.update(running=True, locked="Claude Code is working on it")
            elif len(p["ids"]) > 1 and not s["running"]:
                s["locked"] = "Queued in one command with " + ", ".join(x for x in p["ids"] if x != i)
    return out


OFF = b"switch: off"   # header of a waiting package the owner switched off: orchestrate.py and pm_routine.py do not promote it


def _tag(path, off):
    with open(path, "rb") as fh:
        lines = [x for x in fh.read().split(b"\n") if x.strip() != OFF]
    if off:
        lines.insert(1, OFF + (b"\r" if lines[0].endswith(b"\r") else b""))
    with open(path, "wb") as fh:
        fh.write(b"\n".join(lines))


def _move(project, pkg, dest):
    """Move one package between relay folders, never over an existing file."""
    rdir = os.path.join(project, "Claude", "relay")
    os.makedirs(os.path.join(rdir, dest), exist_ok=True)
    to = os.path.join(rdir, dest, pkg["file"])
    if os.path.exists(to):
        raise OSError("%s is already in relay/%s" % (pkg["file"], dest))
    os.rename(os.path.join(rdir, pkg["sub"], pkg["file"]), to)


def switch(project, tid, on, dry=False):
    """The per task switch. ON: queue this one task, reusing its waiting package. OFF: take it out again, only if not started. Nothing is deleted."""
    if not isinstance(tid, str) or not re.fullmatch(r"T-\d{3}", tid):
        return {"ok": False, "error": "only task ids like T-012 are accepted"}
    task = _tasks(project).get(tid)
    if task is None:
        return {"ok": False, "error": "%s is not in ROADMAP.md" % tid}
    mine = [p for p in _packages(project) if tid in p["ids"]]
    state = switch_state(project).get(tid)

    def done(action, text):
        return {"ok": True, "id": tid, "action": action, "text": text}

    try:
        if on:
            if not OPEN.match(task.get("status", "")):
                return {"ok": False, "error": "%s is not open (status: %s)" % (tid, task.get("status", ""))}
            if state:
                return done("none", "%s is already in the pipeline." % tid)
            wait = [p for p in mine if p["sub"] == "later" and p["ids"] == [tid]]
            if wait:
                if not dry:
                    for p in wait:
                        _move(project, p, "inbox")
                        _tag(os.path.join(project, "Claude", "relay", "inbox", p["file"]), False)
                return done("move", "Put %s in the pipeline? Its waiting package goes back into the queue: %s" % (tid, ", ".join(p["file"] for p in wait)))
            r = enqueue(project, [tid], dry=dry, mark=MARK)
            if not r["ok"]:
                return r
            return done("create", "Put %s in the pipeline? One new command (%s) is queued for Claude Code, made from the fixed template." % (tid, r["id"]))
        if not state:
            return done("none", "%s is not in the pipeline." % tid)
        if state["locked"]:
            return {"ok": False, "error": "%s cannot be taken out: %s" % (tid, state["locked"])}
        if not dry:
            for p in [p for p in mine if p["sub"] == "inbox"]:
                _move(project, p, "withdrawn" if p["made"] else "later")
                if not p["made"]:
                    _tag(os.path.join(project, "Claude", "relay", "later", p["file"]), True)
        return done("off", "%s taken out of the pipeline." % tid)
    except FileNotFoundError:
        return {"ok": False, "error": "%s was just started or moved: reload the page" % tid}
    except OSError as e:
        return {"ok": False, "error": str(e)}


def enqueue(project, ids, dry=False, mark=""):
    if not isinstance(ids, (list, tuple)) or not ids:
        return {"ok": False, "error": "no task ids given"}
    if any(not isinstance(i, str) or not re.fullmatch(r"T-\d{3}", i) for i in ids):
        return {"ok": False, "error": "only task ids like T-012 are accepted"}
    ids = sorted(set(ids))
    tasks = _tasks(project)
    for i in ids:
        if i not in tasks:
            return {"ok": False, "error": "%s is not in ROADMAP.md" % i}
        if not OPEN.match(tasks[i].get("status", "")):
            return {"ok": False, "error": "%s is not open (status: %s)" % (i, tasks[i].get("status", ""))}
    busy = status(project)["busy"]
    dup = [i for i in ids if i in busy]
    if dup:   # the same task twice would give two commands editing the same work; other tasks may queue behind (Claude Code takes the inbox in order)
        return {"ok": False, "error": "%s already in a fix that is %s: pick other tasks" % (", ".join(dup), "in progress" if any(busy[i] == "running" for i in dup) else "scheduled")}
    rdir = os.path.join(project, "Claude", "relay")
    if not os.path.isdir(os.path.join(rdir, "inbox")):
        return {"ok": False, "error": "no relay folder in this project (Claude/relay/inbox): copy the text instead"}
    cid = _next_id(rdir)
    text = TEMPLATE.format(id=cid, n=len(ids), ids=", ".join(ids))
    if mark:
        text = text.replace("\nrisk:", "\n%s\nrisk:" % mark, 1)
    res = {"ok": True, "id": cid, "ids": ids, "prompt": text}
    if dry:
        return res
    name = "%s-fix-tasks.md" % cid
    inbox = os.path.join(rdir, "inbox")
    tmp = os.path.join(inbox, "." + cid + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, os.path.join(inbox, name))
    res["file"] = name
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    dry = "--dry" in a
    a = [x for x in a if x != "--dry"]
    if len(a) == 2 and a[1] == "--status":
        print(json.dumps(status(a[0])))
    else:
        print(json.dumps(enqueue(a[0], a[1:], dry=dry) if a else {"ok": False, "error": "usage"}))
