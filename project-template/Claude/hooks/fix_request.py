#!/usr/bin/env python3
"""Console button "Fix these tasks": turns a list of ROADMAP task ids into ONE relay command for Claude Code.
Only validated ids go in: each must be T-<3 or more digits>, exist in Claude/docs/ROADMAP.md and still be open. The command text is a fixed
template; no task text, path or free text from the page is ever copied into it.
Usage: python fix_request.py <project dir> [--dry] T-002 T-003      (prints one JSON line {"ok", "id", "file", "ids", "prompt"} or {"ok": false, "error"})"""
import contextlib, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relay_lease as rl  # noqa: E402
import bug_link  # noqa: E402
OPEN = re.compile(r"^(to do|todo|planned|in progress|blocked|da fare|in corso|bloccat\w*|wip)\b", re.I)
OWNER_WAIT = re.compile(r"owner|\byou\b|your|manual|by hand|tuo|a mano", re.I)   # same words the console uses for "waiting for you"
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
  TASK STATUS (mandatory): before you touch a task run python Claude/hooks/task_status.py T-NNN "In progress" "<note>" --pct N, and keep it current until it is Done or Blocked.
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
        elif head and re.match(r"^\|\s*T-\d{3,}\s*\|", line):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]   # "\|" is text, not a new column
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
            m = re.match(r"^(\d{3,})-fix-tasks\.md$", f)
            if not m:
                continue
            try:
                head = open(os.path.join(d, f), encoding="utf-8", errors="replace").read(600)
            except OSError:
                continue
            t = re.search(r"^title:.*?:\s*((?:T-\d{3,}(?:,\s*)?)+)", head, re.M)
            item = {"id": m.group(1), "state": state, "ids": re.findall(r"T-\d{3,}", t.group(1)) if t else []}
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


def state(project):
    """What the console asks every few seconds: status() plus the task of each bug. A bug whose tasks are all Done is closed here too (T-883)."""
    if os.path.isdir(os.path.join(project, "Claude", "docs")):
        try:
            with _roadmap_lock(project, tries=3):
                bug_link.sweep(project)
        except OSError:
            pass   # someone else is writing: the next poll does it
    return dict(status(project), bugs=bug_link.links(project), loose=[b["bug"] for b in bug_link.without_task(project)])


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
            m = re.match(r"^\d+-t-(\d{3,})-", f, re.I)
            t = re.search(r"^title:(.*)$", head, re.M)
            ids = ["T-" + m.group(1)] if m else sorted(set(re.findall(r"\bT-\d{3,}\b", t.group(1)))) if t else []
            out.append({"sub": sub, "file": f, "ids": ids, "made": bool(re.search("^" + MARK + r"\s*$", head, re.M))})
    return out


def switch_state(project):
    """{task id: {"running": bool, "locked": why the switch cannot be turned off, or "", "label": what the console writes}} for every task
    that is in the pipeline (queued or claimed). "running" only while a worker with a live lease really works on that task."""
    out = {}
    tasks = _tasks(project)
    lab = os.path.join(project, "Claude")
    now = time.time()
    for p in _packages(project):
        if p["sub"] == "later":
            continue
        live = p["sub"] == "running" and rl.is_alive(rl.read_lease(lab, p["file"]), now)
        for i in p["ids"]:
            s = out.setdefault(i, {"running": False, "locked": "", "label": "in pipeline"})
            status_text = tasks.get(i, {}).get("status", "").strip().lower()
            blocked = status_text.startswith(("blocked", "bloccat"))
            # one package with several tasks works on one of them at a time: only the row In progress is running
            if live and not blocked and (len(p["ids"]) == 1 or status_text.startswith(("in progress", "in corso"))):
                s.update(running=True, locked="Claude Code is working on it", label="running")
                continue
            if s["running"]:
                continue
            if p["sub"] == "running":
                s["locked"] = "Its command is claimed by a worker" if live else "Claimed, but no worker is active on it now"
                if not live:
                    s["label"] = "no worker"
            elif len(p["ids"]) > 1:
                s["locked"] = s["locked"] or "Queued in one command with " + ", ".join(x for x in p["ids"] if x != i)
                s["label"] = "shared command"
            if blocked:
                s["label"] = "blocked"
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
    if not isinstance(tid, str) or not re.fullmatch(r"T-\d{3,}", tid):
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


def active_release(tasks):
    """Same rule as the orchestrator: the lowest numbered release with a task In progress, else one still to do. "Later" is not a release."""
    def key(name):
        m = re.search(r"R(\d+)", name)
        return (int(m.group(1)) if m else 10 ** 6, name)
    for words in (("in progress",), ("planned", "to do")):
        rels = [t.get("release", "") for t in tasks.values()
                if t.get("status", "").split(" - ")[0].strip().lower() in words and t.get("release", "").lower() not in ("", "later", "backlog")]
        if rels:
            return min(rels, key=key)
    return ""


@contextlib.contextmanager
def _roadmap_lock(project, tries=100):
    """The same lock task_status.py takes."""
    lock = os.path.join(project, "Claude", "docs", "ROADMAP.md.lock")
    for _ in range(tries):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            rl.retire_dead_lock(lock)   # T-848: its owner may be gone
            time.sleep(0.1)
    else:
        raise OSError("ROADMAP.md is being written by someone else: try again")
    try:
        yield
    finally:
        os.remove(lock)


def set_release(project, ids, release):
    """Rewrite only the Release cell of these ROADMAP rows. The file as it was is copied to Claude/backup first; line ends stay as they are."""
    path = os.path.join(project, "Claude", "docs", "ROADMAP.md")
    with _roadmap_lock(project):
        with open(path, "rb") as fh:
            raw = fh.read()
        lines = raw.decode("utf-8").split("\n")
        from_end = None
        for n, line in enumerate(lines):
            cells = [c.strip().lower() for c in line.split("|")]
            if from_end is None:
                if re.match(r"^\|\s*ID\s*\|", line, re.I) and "feature" in cells and "release" in cells:
                    from_end = len(cells) - cells.index("release")   # counted from the end: a "|" inside the task text does not shift it
                continue
            m = re.match(r"^\|\s*(T-\d{3,})\s*\|", line)
            if m and m.group(1) in ids:
                parts = line.split("|")
                parts[-from_end] = " %s " % release
                lines[n] = "|".join(parts)
        keep = os.path.join(project, "Claude", "backup")
        os.makedirs(keep, exist_ok=True)
        with open(os.path.join(keep, "ROADMAP-before-fix-all-%s-%d.md" % (time.strftime("%Y%m%d-%H%M%S"), os.getpid())), "wb") as fh:
            fh.write(raw)
        with open(path + ".tmp", "wb") as fh:
            fh.write("\n".join(lines).encode("utf-8"))
        os.replace(path + ".tmp", path)


def bulk(project, ids, on, move=False, dry=False, bugs=False):
    """A whole release or section: the per task switch, once for each id, so one package per task and nothing twice.
    move=True ("Fix all"): the tasks that are (or go) in the pipeline also get the active release. Every task left out is listed with the reason.
    bugs=True ("Fix all" on bugs): each open bug with no task first gets one, linked both ways, and goes in the pipeline with the others."""
    loose = bug_link.without_task(project) if bugs and on and os.path.isdir(os.path.join(project, "Claude", "relay", "inbox")) else []
    if not isinstance(ids, (list, tuple)) or not (ids or loose):
        return {"ok": False, "error": "no task ids given"}
    if any(not isinstance(i, str) or not re.fullmatch(r"T-\d{3,}", i) for i in ids):
        return {"ok": False, "error": "only task ids like T-012 are accepted"}
    tasks = _tasks(project)
    release = active_release(tasks) if move else ""
    done, skipped, moved, created = [], [], [], []
    if loose:
        if dry:
            created = [{"bug": b["bug"], "id": i, "title": b["title"]} for b, i in zip(loose, bug_link.next_ids(project, len(loose)))]
        else:
            try:
                with _roadmap_lock(project):
                    created = bug_link.create_tasks(project, bug_link.without_task(project), release)
            except OSError as e:
                return {"ok": False, "error": "no task was created: %s" % e}
            tasks = _tasks(project)
            ids = list(ids) + [c["id"] for c in created]
    for tid in sorted(set(ids)):
        task = tasks.get(tid)
        status_text = (task or {}).get("status", "")
        state = switch_state(project).get(tid)
        why, live = "", False   # live: in the pipeline, now or after this
        if task is None:
            why = "not in ROADMAP.md"
        elif not OPEN.match(status_text):
            why = "done or closed"
        elif on and state:
            why, live = "already in the pipeline", True
        elif on and re.match(r"(blocked|bloccat)", status_text, re.I) and OWNER_WAIT.search(status_text):
            why = "blocked, waits for you"
        elif on and any(_owner_package(project, p) for p in _packages(project) if p["sub"] == "later" and p["ids"] == [tid]):
            why = "its package waits for your approval"
        elif not on and not state:
            why = "not in the pipeline"
        else:
            r = switch(project, tid, on, dry=dry)
            if r["ok"]:
                done.append(tid)
                live = on
            else:
                why = r["error"]
        if why:
            skipped.append({"id": tid, "why": why})
        if live and release and task.get("release", "") != release:
            moved.append({"id": tid, "from": task.get("release", "")})
    if moved and not dry:
        try:
            set_release(project, [m["id"] for m in moved], release)
        except (OSError, UnicodeDecodeError) as e:
            return {"ok": False, "error": "%d task(s) queued, but the release was not changed: %s" % (len(done), e)}
    titles = {i: tasks[i].get("feature", "")[:110] for i in ids if i in tasks}   # for the confirmation list
    return {"ok": True, "on": bool(on), "release": release, "done": done, "moved": moved, "skipped": skipped, "titles": titles, "created": created}


def _owner_package(project, pkg):
    """True when the header says needs_owner: yes and the owner has not written approved: yes."""
    try:
        with open(os.path.join(project, "Claude", "relay", pkg["sub"], pkg["file"]), encoding="utf-8", errors="replace") as fh:
            head = fh.read(800)
    except OSError:
        return False
    return bool(re.search(r"^needs_owner:\s*yes", head, re.M | re.I)) and not re.search(r"^approved:\s*yes", head, re.M | re.I)


def enqueue(project, ids, dry=False, mark=""):
    if not isinstance(ids, (list, tuple)) or not ids:
        return {"ok": False, "error": "no task ids given"}
    if any(not isinstance(i, str) or not re.fullmatch(r"T-\d{3,}", i) for i in ids):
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
        print(json.dumps(state(a[0])))
    else:
        print(json.dumps(enqueue(a[0], a[1:], dry=dry) if a else {"ok": False, "error": "usage"}))
