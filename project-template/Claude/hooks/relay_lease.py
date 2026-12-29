#!/usr/bin/env python3
"""relay_lease.py - one queue keeper for the relay mailbox (pkg-300 / T-234). Stdlib only, never needs the network.

Three things, all driven by files in the lab (LAB = the project's Claude/ folder):
  1. A lab-wide lock for the WHOLE guardian cycle (orchestrate + watchdog + integrate): LAB/logs/lab-cycle.lock {pid, ts}.
     A dead pid is reclaimed; children started by the holder pass (env UEFN_CYCLE_LOCK_PID = the holder), so two guardians cannot race.
  2. Lease files LAB/relay/lease/NNN.json {worker, pid, session, token, claimed_at, lease_until, attempt, cursor, state}.
     cursor = {calls, commit, moved_at}. A lease is alive only if the cursor moved in the last 10 min (Cod) / 20 min (OpenCode):
     a refreshed timestamp with a frozen cursor proves liveness, not work. The Cod hook (cod_activity.py) calls renew_running().
  3. Expiry: a package in running/ whose lease is dead (and that has no result file) goes back to inbox with attempt+1; after
     3 attempts it goes to relay/abandoned/ with the last tool errors and ONE line for the owner in plan/PROBLEMS-FROM-COD.md.
     A package in running/ with no lease at all has no owner: it is requeued after the same limit (requeue_orphans).
Only this module moves a package out of running/ because of silence; the orchestrator and the planner only ask (they never move it).
"""
import argparse
import json
import os
import re
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relay_after import parse_after_ids, unmet_after_ids  # T-311: one shared `after:` parser

LIMITS_MIN = {"cod": 10, "opencode": 20}
MAX_ATTEMPTS = 3
LOCK_STALE_S = 7200
OC_FROZEN_MIN = 20


def limit_min(worker):
    return LIMITS_MIN.get(str(worker or "cod").lower(), 10)


def pkg_key(name):
    base = os.path.splitext(os.path.basename(str(name)))[0]
    m = re.match(r"\d+", base)
    return m.group(0) if m else base


def pid_alive(pid):
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        if os.name == "nt":
            import ctypes
            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return False
            code = ctypes.c_ulong(0)
            got = ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
            ctypes.windll.kernel32.CloseHandle(handle)
            return bool(got) and code.value == 259
        os.kill(pid, 0)
        return True
    except Exception:
        return False

_SHELLS = ("cmd", "powershell", "pwsh", "bash", "sh", "zsh", "dash", "fish", "conhost", "python", "python3", "pythonw", "py", "env", "timeout", "sudo")


def _parent_table():
    """{pid: (parent pid, lower-case image name without .exe)} for the running processes; {} when it cannot be read."""
    table = {}
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class PE(ctypes.Structure):
                _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                            ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                            ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                            ("szExeFile", ctypes.c_wchar * 260)]
            k = ctypes.windll.kernel32
            k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
            snap = k.CreateToolhelp32Snapshot(2, 0)
            e = PE()
            e.dwSize = ctypes.sizeof(PE)
            ok = k.Process32FirstW(snap, ctypes.byref(e))
            while ok:
                table[int(e.th32ProcessID)] = (int(e.th32ParentProcessID), e.szExeFile.lower().rsplit(".", 1)[0])
                ok = k.Process32NextW(snap, ctypes.byref(e))
            k.CloseHandle(snap)
        else:
            for d in os.listdir("/proc"):
                if d.isdigit():
                    try:
                        raw = open("/proc/%s/stat" % d).read()
                        name = raw[raw.index("(") + 1:raw.rindex(")")].lower()
                        table[int(d)] = (int(raw[raw.rindex(")") + 2:].split()[1]), name)
                    except (OSError, ValueError):
                        pass
    except Exception:
        return {}
    return table


def session_pid(start=None, table=None):
    """The long-lived process that owns this work: the first ancestor that is not a shell or python helper.
    relay_claim.py exits a second after it claims, so its own pid must never be the lease owner (the pipeline would think the
    session died and start another worker on the same job). 0 = unknown: the lease then relies on the cursor grace, not on a pid."""
    env = os.environ.get("UEFN_OWNER_PID", "")
    if env.isdigit() and int(env) > 0:
        return int(env)
    table = _parent_table() if table is None else table
    pid = os.getppid() if start is None else start
    for _ in range(12):
        row = table.get(pid)
        if not row:
            return 0
        if row[1] not in _SHELLS:
            return pid
        pid = row[0]
    return 0


# ---------------------------------------------------------------- 1. cycle lock
def cycle_lock_path(lab):
    return os.path.join(lab, "logs", "lab-cycle.lock")


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def acquire_cycle_lock(lab, pid=None, alive=None, now=None):
    """True when this process may run a guardian cycle step. A holder that is alive and is not us (or our parent) refuses."""
    pid = os.getpid() if pid is None else pid
    alive = alive or pid_alive
    now = time.time() if now is None else now
    path = cycle_lock_path(lab)
    cur = _read_json(path)
    holder = cur.get("pid")
    if holder is not None:
        if holder == pid:
            return True
        parent = os.environ.get("UEFN_CYCLE_LOCK_PID", "")
        if parent.isdigit() and int(parent) == holder and alive(holder):
            return True
        if alive(holder) and now - float(cur.get("ts", now) or now) < LOCK_STALE_S:
            return False
    try:
        _write_json(path, {"pid": pid, "ts": now})
    except OSError:
        return True   # an unwritable lock must never stop the queue
    return True


def release_cycle_lock(lab, pid=None):
    pid = os.getpid() if pid is None else pid
    try:
        if _read_json(cycle_lock_path(lab)).get("pid") in (None, pid):
            os.remove(cycle_lock_path(lab))
    except OSError:
        pass


# ---------------------------------------------------------------- 1b. locks left behind (T-848)
LOCK_DEAD_S = 30   # a lock with no pid is held for a moment only: older than this, its owner is gone


def retire_dead_lock(path, now=None, alive=None, move_to=None, max_age=LOCK_DEAD_S):
    """Remove (or move to `move_to`) a lock whose owner is gone: its pid is dead, or it names no pid and is older than
    max_age. A manual lock is never touched. True when the lock was retired."""
    try:
        with open(path, "rb") as f:
            raw = f.read(4096)
        mtime = os.path.getmtime(path)
    except OSError:
        return False
    if b"manual" in raw.lower():
        return False
    try:
        data = json.loads(raw.decode("utf-8", "replace") or "null")
    except ValueError:
        data = None
    pid = data.get("pid") if isinstance(data, dict) else data
    if isinstance(pid, int) and not isinstance(pid, bool) and pid > 0:
        if (alive or pid_alive)(pid):
            return False
    elif (time.time() if now is None else now) - mtime <= max_age:
        return False
    try:
        if move_to:
            os.makedirs(os.path.dirname(move_to), exist_ok=True)
            os.replace(path, move_to)
        else:
            os.remove(path)
    except OSError:
        return False
    return True


# ---------------------------------------------------------------- 2. leases
def lease_path(lab, name):
    return os.path.join(lab, "relay", "lease", pkg_key(name) + ".json")


def read_lease(lab, name):
    return _read_json(lease_path(lab, name))


def claim(lab, name, worker="cod", pid=None, session="", now=None, token=None):
    """Write the lease at claim time. The attempt number continues from a previous (requeued) lease of the same package."""
    now = time.time() if now is None else now
    prev = read_lease(lab, name)
    attempt = int(prev.get("attempt", 0) or 0) + (1 if prev.get("state") == "requeued" else 0)
    attempt = max(attempt, 1)
    lease = {"worker": worker, "pid": os.getpid() if pid is None else pid, "session": session or os.environ.get("CLAUDE_SESSION_ID", ""),
             "token": token or uuid.uuid4().hex, "claimed_at": now, "lease_until": now + limit_min(worker) * 60, "attempt": attempt,
             "cursor": {"calls": 0, "commit": "", "moved_at": now}, "state": "claimed", "pkg": os.path.splitext(os.path.basename(name))[0]}
    held = prev.get("rows") if prev.get("state") in ("claimed", "running") else None
    rows = dict(mark_running(lab, os.path.basename(name), worker), **(held or {}))   # an older cell wins over one read again
    if rows:
        lease["rows"] = rows
    _write_json(lease_path(lab, name), lease)
    return lease


def renew(lab, name, worker="cod", commit=None, now=None, moved=True, token=None, session=None):
    """Called by the hook. moved=True: one more tool call (the cursor moves, the lease is extended). A new commit moves it too.
    With token/session only the lease that carries them is renewed; without them the legacy adoption path is kept."""
    now = time.time() if now is None else now
    lease = read_lease(lab, name)
    if not lease or lease.get("state") not in ("claimed", "running"):
        lease = claim(lab, name, worker, session=session or "", token=token, now=now)
    elif token is not None and lease.get("token") != token:
        return lease
    elif session and lease.get("session") != session:
        return lease
    cur = lease.setdefault("cursor", {"calls": 0, "commit": "", "moved_at": now})
    changed = False
    if commit and commit != cur.get("commit"):
        cur["commit"] = commit
        changed = True
    if moved:
        cur["calls"] = int(cur.get("calls", 0) or 0) + 1
        changed = True
    if changed:
        cur["moved_at"] = now
        lease["lease_until"] = now + limit_min(lease.get("worker", worker)) * 60
        lease["state"] = "running"
        _write_json(lease_path(lab, name), lease)
    return lease


def is_alive(lease, now):
    """Single source of truth for lease liveness. Works for BOTH Cod and OpenCode.
    A lease is alive iff the cursor moved within the worker's TTL (10 min Cod / 20 min OpenCode).
    """
    if not lease or lease.get("state") not in ("claimed", "running"):
        return False
    moved = float((lease.get("cursor") or {}).get("moved_at", lease.get("claimed_at", 0)) or 0)
    return now - moved <= limit_min(lease.get("worker")) * 60


def _header_worker(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for _ in range(14):
                ln = f.readline()
                if ln.lower().startswith("worker:"):
                    return ln.split(":", 1)[1].strip().lower() or "cod"
    except OSError:
        pass
    return "cod"


def renew_running(lab, worker="cod", now=None, commit=None, cursor_moved=False, token=None, session=None, pkg=None):
    """One live session proves all its packages: renew every package of this worker in running/ (adopt the ones without a lease).

    cursor_moved=True (pkg-505): the caller saw a tool call, so the cursor moves even without a new commit. Without it the
    cursor only moves on a new commit, and a worker that is busy but has not committed yet looks frozen to the queue keeper.

    With token/session (T-234/B-007), renew only the named package that carries them (no newest-file fallback). Without them, keep the
    legacy worker-wide renewal used by older callers."""
    now = time.time() if now is None else now
    run = os.path.join(lab, "relay", "running")
    if token is not None or session is not None:
        name = os.path.basename(str(pkg or ""))
        if name and not name.endswith(".md"):
            try:
                matches = [n for n in os.listdir(run) if n.endswith(".md") and pkg_key(n) == pkg_key(name)]
                name = matches[0] if matches else ""
            except OSError:
                name = ""
        if not name or not os.path.isfile(os.path.join(run, name)):
            return []
        if worker and _header_worker(os.path.join(run, name)) != worker:
            return []
        lease = renew(lab, name, worker, commit=commit, now=now, moved=cursor_moved, token=token, session=session)
        return [name] if token is None or lease.get("token") == token else []
    try:
        names = [n for n in os.listdir(run) if n.endswith(".md") and n != "README.md"]
    except OSError:
        return []
    out = []
    for n in names:
        if _header_worker(os.path.join(run, n)) == worker:
            renew(lab, n, worker, commit=commit, now=now, moved=cursor_moved)
            out.append(n)
    return out


def oc_wake_fresh(lab, now, st=None, hb_path=None):
    """C2: only the oc-wake lease cursor decides if an OpenCode wake is still alive (T-287); the heartbeat file is console-only.
    Fresh = the cursor moved within OC_FROZEN_MIN minutes. st is optional (pkg-518 / T-318): with no st and no oc-wake lease
    there is nothing to judge, so it answers (True, "no st provided"); a lease on disk is always judged, st or not.
    (Two defs of this name lived here after the pkg-486 merge; the later one shadowed the real check. One def now.)
    Returns (bool_fresh, str_reason)."""
    lease = read_lease(lab, "oc-wake")
    if not lease:
        return (True, "no st provided") if st is None else (False, "no oc-wake lease")
    moved = float((lease.get("cursor") or {}).get("moved_at", lease.get("claimed_at", lease.get("started_at", now))) or now)
    age_min = max(0.0, (now - moved) / 60.0)
    return age_min <= OC_FROZEN_MIN, "oc-wake cursor %.1f min old" % age_min


# ---------------------------------------------------------------- 2b. the roadmap follows the claim (T-851)
ROW_RE = re.compile(r"^\|\s*(T-\d+)\s*\|")
CELL_SPLIT = re.compile(r"(?<!\\)\|")   # "\|" is text, not a new column


def tasks_in(path, name):
    """The tasks of one package file: the T-id of its name, those of its title, those its do text names as covered."""
    ids = [task_id(name)] if task_id(name) else []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return sorted(set(ids))
    title = re.search(r"(?m)^title:(.*)$", text)
    ids += re.findall(r"\bT-\d+\b", title.group(1)) if title else []
    ids += re.findall(r"task_status\.py\s+(T-\d+)", text)
    for m in re.finditer(r"(?i)\bcovers?:?\s+((?:T-\d+(?:\s*(?:,|and)\s*)?)+)", text):
        ids += re.findall(r"T-\d+", m.group(1))
    return sorted(set(ids))


def covered_tasks(lab, name):
    """Every task a package covers: the T-id of the file name, those of its title, and those the do text names as covered
    ("covers: T-1, T-2" or "task_status.py T-1")."""
    for d in ("running", "inbox", "later"):
        path = os.path.join(lab, "relay", d, name)
        if os.path.isfile(path):
            return tasks_in(path, name)
    return [task_id(name)] if task_id(name) else []


def _edit_rows(lab, change):
    """change(tid, status cell) -> new cell or None, for every task row of docs/ROADMAP.md, under task_status.py's lock.
    The claim must never fail because of the roadmap: any problem leaves the file as it is."""
    road = os.path.join(lab, "docs", "ROADMAP.md")
    if not os.path.isfile(road):
        return
    lock, held = road + ".lock", False
    try:
        for _ in range(50):
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                held = True
                break
            except FileExistsError:
                if time.time() - os.path.getmtime(lock) > 30:
                    os.remove(lock)   # stale
                time.sleep(0.1)
        if not held:
            return
        with open(road, "rb") as f:
            lines = f.read().decode("utf-8").split("\n")
        changed = False
        for i, line in enumerate(lines):
            m = ROW_RE.match(line)
            if not m:
                continue
            cells = CELL_SPLIT.split(line)
            if len(cells) < 5:
                continue
            new = change(m.group(1), cells[3].strip())
            if new is not None:
                cells[3] = " %s " % new
                lines[i] = "|".join(cells)
                changed = True
        if changed:
            try:
                import task_status
                task_status._reorder_rows(lines)   # the file keeps the owner's order: In progress first
            except (ImportError, IndexError, ValueError, KeyError):
                pass
            tmp ="%s.%d.tmp" % (road, os.getpid())
            with open(tmp, "wb") as f:
                f.write("\n".join(lines).encode("utf-8"))
            os.replace(tmp, road)
    except (OSError, UnicodeDecodeError):
        pass
    finally:
        if held:
            try:
                os.remove(lock)
            except OSError:
                pass


def mark_running(lab, name, worker="cod"):
    """Claim: every open task of the package shows In progress. Returns {tid: the cell it had} to put back on release.
    Done, Out of scope and rows already In progress are left alone."""
    ids, before = set(covered_tasks(lab, name)), {}

    def change(tid, cell):
        if tid not in ids or not re.match(r"(?i)(to do|todo|planned|blocked)\b", cell):
            return None
        before[tid] = cell
        return "In progress - 10%% - claimed by %s (pkg-%s)" % (worker, pkg_key(name))
    if ids:
        _edit_rows(lab, change)
    return before


def restore_rows(lab, name, lease):
    """Release or abandon: put back the cells the claim changed, unless a worker already wrote Blocked or Done, or another
    running package covers the task."""
    before = dict((lease or {}).pop("rows", None) or {})
    if not before:
        return
    try:
        others = [n for n in os.listdir(os.path.join(lab, "relay", "running")) if n.endswith(".md") and n != name]
    except OSError:
        others = []
    for n in others:
        for tid in covered_tasks(lab, n):
            before.pop(tid, None)

    def change(tid, cell):
        return before.get(tid) if cell.lower().startswith("in progress") else None
    if before:
        _edit_rows(lab, change)


# ---------------------------------------------------------------- 2c. closed tasks (T-848)
CLOSED_RE = re.compile(r"(?i)^(done|out of scope)\b")


def task_cells(lab):
    """{T-id: status cell} of docs/ROADMAP.md; {} when it cannot be read."""
    cells = {}
    try:
        with open(os.path.join(lab, "docs", "ROADMAP.md"), encoding="utf-8", errors="replace") as f:
            for line in f.read().split("\n"):
                m = ROW_RE.match(line)
                parts = CELL_SPLIT.split(line) if m else []
                if len(parts) >= 5:
                    cells[m.group(1)] = parts[3].strip()
    except OSError:
        pass
    return cells


def task_closed(cells, tids):
    """True when the list is not empty and every task in it is Done or Out of scope."""
    return bool(tids) and all(CLOSED_RE.match(cells.get(t, "")) for t in tids)


def satisfied_after(lab, filed=True):
    """Package numbers an `after:` may count as met: filed in relay/done, or every task of the package is Done or Out of
    scope, wherever its file is now. filed=False: only the closed-task rule (the orchestrator has its own for done/)."""
    relay = os.path.join(lab, "relay")
    cells = task_cells(lab)
    met, files = set(), {}
    folders = [os.path.join(relay, d) for d in ("done", "inbox", "later", "running", "abandoned", "withdrawn", "outbox")]
    archive = os.path.join(relay, "archive")
    for base, _dirs, _names in os.walk(archive):
        folders.append(base)
    for folder in folders:
        try:
            names = os.listdir(folder)
        except OSError:
            continue
        for n in names:
            if not (n.endswith(".md") and n[:1].isdigit()):
                continue
            if folder == folders[0]:
                if filed:
                    met.add(pkg_key(n))
                elif task_id(n):
                    files.setdefault(pkg_key(n), []).extend(tasks_in(os.path.join(folder, n), n))
            elif folder.endswith("outbox"):   # a result's text may quote other tasks: only its name counts
                files.setdefault(pkg_key(n), []).extend([task_id(n)] if task_id(n) else [])
            elif task_id(n):
                files.setdefault(pkg_key(n), []).extend(tasks_in(os.path.join(folder, n), n.replace(".result.md", ".md")))
    return met | {k for k, tids in files.items() if task_closed(cells, tids)}


# ---------------------------------------------------------------- 3. expiry, abandoned, alert
def _has_result(lab, name):
    return bool(result_file(lab, name))


def result_file(lab, name):
    """T-808: the result of a package: outbox/NNN-*.result.md or outbox/NNN-results.md, not empty. '' when there is none."""
    outbox = os.path.join(lab, "relay", "outbox")
    key = pkg_key(name)
    try:
        for n in sorted(os.listdir(outbox)):
            if n.startswith(key) and n[len(key):len(key) + 1] in ("-", ".") and (n.endswith(".result.md") or n == key + "-results.md"):
                with open(os.path.join(outbox, n), encoding="utf-8", errors="replace") as f:
                    if f.read().strip():
                        return os.path.join(outbox, n)
    except OSError:
        pass
    return ""


CHECK_RE = re.compile(r"^\s*(?:[-*]\s*)?(?:Check|Command):\s*`?(?:(?:python3?|py|git|pwsh|powershell|node|npm|pytest|bash|sh|cmd)\s+\S"
                      r"|\S+\.(?:py|ps1|cmd|exe|sh)\b)", re.I)
CHECK_OUTPUT_RE = re.compile(r"\d|\b(?:ok|pass|passed|fail|failed|clean|error|done)\b", re.I)
FIELD_RE = re.compile(r"^\s*(?:SUBAGENTS|DECISION|Check|Command|Files|Report):", re.I)


def has_check_block(path):
    """T-818: a result shows its check: a 'Check: <command>' line, then within 10 lines a line that looks like output
    (a digit, or a word such as ok, pass, fail, error). A heuristic: it cannot prove the command was really run."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return False
    for i, line in enumerate(lines):
        if not CHECK_RE.match(line):
            continue
        for after in lines[i + 1:i + 11]:
            if FIELD_RE.match(after):
                break
            if not after.strip().startswith("```") and CHECK_OUTPUT_RE.search(after):
                return True
    return False


def _repos(lab):
    """Git folders that may hold the commit of a package: UEFN_KIT_REPO, the kit this file sits in, the lab and its parent."""
    out = []
    here = os.path.dirname(os.path.abspath(__file__))
    for base in (os.environ.get("UEFN_KIT_REPO", ""), here, lab, os.path.dirname(os.path.abspath(lab))):
        d = os.path.abspath(base) if base else ""
        for _ in range(5 if d == here else 1):
            if d and os.path.isdir(os.path.join(d, ".git")) and d not in out:
                out.append(d)
                break
            d = os.path.dirname(d)
    return out


PART_RE = re.compile(r"\(part\)|\bwip\b", re.I)   # T-839: a commit that does not finish the package is no evidence


def _id_rx(name):
    """The ids that name a package in a commit: pkg-NNN plus its own T-id; only a file name without a T-id falls back to T-NNN."""
    key, tid = pkg_key(name), task_id(name)
    return r"(pkg-%s|%s)([^0-9]|$)" % (key, tid or ("T-%s" % key))


def has_commit(lab, name):
    """T-808: is there a git commit whose message names the package (T-NNN or pkg-NNN)? Any git failure counts as no."""
    import subprocess
    key = pkg_key(name)
    if not key.isdigit():
        return False
    for repo in _repos(lab):
        try:
            r = subprocess.run(["git", "-C", repo, "log", "--all", "-i", "-E", "--format=%s", "--grep", _id_rx(name)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
            if r.returncode == 0 and any(not PART_RE.search(s) for s in r.stdout.splitlines()):
                return True
        except (OSError, subprocess.SubprocessError):
            continue
    return False


PATH_RE = r"[A-Za-z0-9_][A-Za-z0-9_./\\-]*\.(?:py|ps1|cmd|md|json|html|js|yml|yaml|txt)"


def _named_paths(lab, name):
    """Paths named in the package file (running/ first), forward slashes, no duplicates."""
    import re
    for d in ("running", "inbox", "later", "done", "abandoned"):
        p = os.path.join(lab, "relay", d, name)
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                return []
            seen, out = set(), []
            for m in re.findall(PATH_RE, text):
                m = m.replace("\\", "/").lstrip("./")
                if m not in seen:
                    seen.add(m)
                    out.append(m)
            return out
    return []


def commit_evidence(lab, name, since=None):
    """A commit made after the package was claimed that touches the files the package names, even when its subject has no
    T-NNN or pkg-NNN (the 833 case: the work was committed, the package was restarted 3 times and abandoned anyway).
    Only paths that exist in the repo count (a Lab path such as plan/ANSWERS.md does not). Returns 'closed' when every such
    path is in the commit(s), 'held' when at least half are, '' otherwise. Any git failure counts as ''."""
    import subprocess
    if since is None:
        lease = read_lease(lab, name) or {}
        try:
            since = float(lease.get("claimed_at"))
        except (TypeError, ValueError):
            return ""
    named = _named_paths(lab, name)
    if not named:
        return ""
    for repo in _repos(lab):
        try:
            tracked = subprocess.run(["git", "-C", repo, "ls-files", "--"] + named, capture_output=True, text=True, timeout=30)
            if tracked.returncode != 0:
                continue
            mine = {x.strip() for x in tracked.stdout.splitlines() if x.strip()}
            if not mine:
                continue
            log = subprocess.run(["git", "-C", repo, "log", "--all", "-n", "60", "--name-only", "--format=%x01%h %ct %s"],
                                 capture_output=True, text=True, timeout=30)
            if log.returncode != 0:
                continue
        except (OSError, subprocess.SubprocessError):
            continue
        touched = set()
        for block in log.stdout.split("\x01")[1:]:
            lines = block.splitlines()
            try:
                ts = float(lines[0].split()[1])
            except (IndexError, ValueError):
                continue
            if ts >= float(since) - 5 and not PART_RE.search(lines[0]):
                touched.update(x.strip() for x in lines[1:] if x.strip())
        hit = len(mine & touched)
        if hit == len(mine):
            return "closed"
        if hit * 2 >= len(mine):
            return "held"
    return ""


NOT_DONE_RE = re.compile(r"(?m)^\W*(?i:blocked|fail|failed|stopped at)\b|\bBLOCKED\b|STOPPED AT|(?i:waiting for the owner)")


def task_id(name):
    """'T-839' from '798-t-839-x.md'; '' when the file name carries no task id."""
    m = re.match(r"\d+-t-(\d+)", os.path.basename(str(name)), re.I)
    return "T-%s" % m.group(1) if m else ""


def _claimed_at(lab, name):
    try:
        return float((read_lease(lab, name) or {}).get("claimed_at"))
    except (TypeError, ValueError):
        return 0.0


def result_not_done(lab, name):
    """T-839: the result itself says the package is blocked, failed or stopped."""
    try:
        with open(result_file(lab, name), encoding="utf-8", errors="replace") as f:
            return bool(NOT_DONE_RE.search(f.read(400)))
    except OSError:
        return False


def fresh_result(lab, name):
    """T-839: a result written after the claim that does not report a block or a failure."""
    path, since = result_file(lab, name), _claimed_at(lab, name)
    if not path or not since:
        return False
    try:
        return os.path.getmtime(path) >= since - 5 and not result_not_done(lab, name)
    except OSError:
        return False


def has_task_commit(lab, name):
    """T-839: a commit made after the claim that names pkg-NNN or the T-id of the package. A '(part)' or 'wip' commit does not count."""
    import subprocess
    since, key = _claimed_at(lab, name), pkg_key(name)
    if not since or not key.isdigit():
        return False
    for repo in _repos(lab):
        try:
            r = subprocess.run(["git", "-C", repo, "log", "--all", "-i", "-E", "--since=@%d" % int(since - 5), "--format=%s",
                                "--grep", _id_rx(name)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        except (OSError, subprocess.SubprocessError):
            continue
        if r.returncode == 0 and any(not PART_RE.search(s) for s in r.stdout.splitlines()):
            return True
    return False


def finish_state(lab, name):
    """T-808: 'closed' = result and commit both exist (close it, never restart it); 'held' = result only (no worker is started
    for it until a human or Cod interactive looks); '' = no result (restart as before).
    Evidence without a result file or without an id in the commit text (see commit_evidence) closes or holds it too.
    T-839: a fresh result, or a commit after the claim that names the package or its task, is enough to close."""
    if not result_file(lab, name):
        state = commit_evidence(lab, name)
        return "closed" if (state == "closed" or has_task_commit(lab, name)) else state
    if result_not_done(lab, name) or not has_check_block(result_file(lab, name)):   # T-818: no check output, no close
        return "held"
    done = has_commit(lab, name) or commit_evidence(lab, name) == "closed" or has_task_commit(lab, name) or fresh_result(lab, name)
    return "closed" if done else "held"


def _night_log(lab, name, step, note, now=None):
    now = time.time() if now is None else now
    try:
        d = os.path.join(lab, "plan")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "NIGHT-LOG-%s.md" % time.strftime("%Y-%m-%d", time.localtime(now))), "a", encoding="utf-8", newline="\n") as f:
            f.write("%s | pkg-%s | %s | ok | %s\n" % (time.strftime("%H:%M", time.localtime(now)), pkg_key(name), step, note))
    except OSError:
        pass


def close_package(lab, name, now=None, note="result and commit exist"):
    """T-808: running/ -> done/, lease removed, one night-log line. A package is finished only when its file is in relay/done."""
    relay = os.path.join(lab, "relay")
    os.makedirs(os.path.join(relay, "done"), exist_ok=True)
    os.replace(os.path.join(relay, "running", name), os.path.join(relay, "done", name))
    for p in (lease_path(lab, name), os.path.join(relay, "lease", pkg_key(name) + ".held")):
        try:
            os.remove(p)
        except OSError:
            pass
    _night_log(lab, name, "close", note, now)
    return "closed %s (%s)" % (os.path.splitext(name)[0], note)


def close_if_done(lab, name, now=None):
    """T-839: a requeued package (inbox/ or later/) whose work is already done goes to done/ before anybody claims it again."""
    if (read_lease(lab, name) or {}).get("state") != "requeued" or finish_state(lab, name) != "closed":
        return ""
    relay = os.path.join(lab, "relay")
    for d in ("inbox", "later"):
        src = os.path.join(relay, d, name)
        if os.path.isfile(src):
            os.makedirs(os.path.join(relay, "done"), exist_ok=True)
            os.replace(src, os.path.join(relay, "done", name))
            try:
                os.remove(lease_path(lab, name))
            except OSError:
                pass
            _night_log(lab, name, "close", "work already done, not claimed again", now)
            return "closed %s (already done)" % os.path.splitext(name)[0]
    return ""


def hold_package(lab, name, now=None):
    """T-808: result exists but no commit: leave it in running/, start no worker, write the night-log line once."""
    marker = os.path.join(lab, "relay", "lease", pkg_key(name) + ".held")
    if not os.path.isfile(marker):
        why = "result exists, not closed"
        path = result_file(lab, name)
        if path and not has_check_block(path):
            why += ": no Check: block with the command and its output"
        _night_log(lab, name, "hold", why, now)
        try:
            os.makedirs(os.path.dirname(marker), exist_ok=True)
            with open(marker, "w", encoding="utf-8") as f:
                f.write("held\n")
        except OSError:
            pass
    return "held %s (result exists, not closed)" % os.path.splitext(name)[0]


def _last_errors(lab, name, n=5):
    key = pkg_key(name)
    rows = []
    try:
        with open(os.path.join(lab, "logs", "cod-activity.jsonl"), encoding="utf-8", errors="replace") as f:
            for ln in f.read().splitlines()[-2000:]:
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("ok") is False and str(r.get("pkg", "")).startswith(key):
                    rows.append("%s %s: %s" % (r.get("time", ""), r.get("tool", ""), str(r.get("reason", ""))[:200]))
    except OSError:
        pass
    return rows[-n:]


def _stamp(now):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(now))


def _abandon(lab, name, lease, now, why, count_attempt=False):
    """Writes the abandon reason file and one PROBLEMS-FROM-COD.md line. Caller already moved the file.
    count_attempt (HEAD): when True, also count the lease attempt in the reason header."""
    relay = os.path.join(lab, "relay")
    base = os.path.splitext(name)[0]
    errs = _last_errors(lab, name)
    os.makedirs(os.path.join(relay, "abandoned"), exist_ok=True)
    with open(os.path.join(relay, "abandoned", base + ".reason.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# %s abandoned %s\n\n%s\nAttempts: %d\n\nLast tool errors:\n%s\n" % (base, _stamp(now), why, MAX_ATTEMPTS,
                "\n".join("- " + e for e in errs) or "- none recorded"))
    prob = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
    os.makedirs(os.path.dirname(prob), exist_ok=True)
    with open(prob, "a", encoding="utf-8", newline="\n") as f:
        f.write("%s | relay-keeper | package %s was returned %d times with no progress and is parked in relay/abandoned/ | "
                "see relay/abandoned/%s.reason.md | owner: decide to split it, fix the blocker or drop it\n" % (_stamp(now), base, MAX_ATTEMPTS, base))
    outbox = os.path.join(relay, "outbox")
    os.makedirs(outbox, exist_ok=True)
    with open(os.path.join(outbox, base + ".needs-review.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# %s needs review %s\n\nThe worker made calls but left no evidence of finished work. %s\n"
                "Reason file: relay/abandoned/%s.reason.md\n" % (base, _stamp(now), why, base))
    lease = dict(lease or {})
    lease["state"] = "abandoned"
    lease["abandoned_at"] = now
    _write_json(lease_path(lab, name), lease)


def unmet_after(lab, name):
    """Package numbers named in the `after:` header of a running/inbox package that are not in relay/done yet."""
    path = None
    for d in ("running", "inbox", "later"):
        p = os.path.join(lab, "relay", d, name)
        if os.path.isfile(p):
            path = p
            break
    if not path:
        return []
    after = ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f.read().splitlines()[:20]:
                if ln.lower().startswith("after:"):
                    after = ln.split(":", 1)[1]
    except OSError:
        return []
    return unmet_after_ids(after, satisfied_after(lab))


BUSY_RX = re.compile(r"^API Error: 529 .*(All free providers failed or are paused|Every free model was busy)", re.M)
RUN_HEAD_RX = re.compile(r"^--- (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) (\S+) .*---\s*$", re.M)


def busy_runs(lab, base):
    """T-856: (how many of the package's latest runs in a row ended because no free model could answer, start of the last one).
    Read from logs/cod-run.log; a run that is still going, or that failed for any other reason, ends the count."""
    try:
        with open(os.path.join(lab, "logs", "cod-run.log"), "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 200000))
            text = f.read().decode("utf-8", "replace").replace("\r\n", "\n")
    except OSError:
        return 0, 0.0
    heads = list(RUN_HEAD_RX.finditer(text))
    count, last = 0, 0.0
    for i in range(len(heads) - 1, -1, -1):
        if heads[i].group(2) != base:
            continue
        if not BUSY_RX.search(text, heads[i].end(), heads[i + 1].start() if i + 1 < len(heads) else len(text)):
            break
        count += 1
        if not last:
            try:
                last = time.mktime(time.strptime(heads[i].group(1), "%Y-%m-%d %H:%M:%S"))
            except (ValueError, OverflowError):
                pass
    return count, last


def busy_wait_s(count):
    """Growing pause before the next try: 2, 4, 8 ... minutes, at most 30."""
    return min(120 * 2 ** min(max(count - 1, 0), 8), 1800) if count else 0


def _requeue(lab, name, lease, now, why, count_attempt=True):
    """Running -> inbox, or -> abandoned/ on the third attempt. Returns a log fragment.
    count_attempt=False: the owner died, the package did not fail: never abandoned, and the next claim keeps the same attempt number.
    C3 (pkg-494-c3): every move of a running/ package happens here, in _requeue()."""
    relay = os.path.join(lab, "relay")
    base = os.path.splitext(name)[0]
    fin = finish_state(lab, name) if os.path.isfile(os.path.join(relay, "running", name)) else ""   # T-808: never restart a finished package
    if fin == "closed":
        return close_package(lab, name, now)
    if fin == "held":
        return hold_package(lab, name, now)
    attempt = int((lease or {}).get("attempt", 1) or 1)
    if count_attempt and busy_runs(lab, base)[0]:   # T-856: busy free models are not the package's failure
        count_attempt = False
    restore_rows(lab, name, lease)   # T-851: nobody works on it any more
    if count_attempt and attempt >= MAX_ATTEMPTS:
        # C3: every move of a running/ package happens here, in _requeue().
        os.makedirs(os.path.join(relay, "abandoned"), exist_ok=True)
        os.replace(os.path.join(relay, "running", name), os.path.join(relay, "abandoned", name))
        _abandon(lab, name, lease, now, why)
        return "abandoned %s (%s, attempt %d)" % (base, why, attempt)
    dest = "later" if unmet_after(lab, name) else "inbox"   # T-238: a package whose `after:` is unmet goes back to later/, never to inbox/
    os.makedirs(os.path.join(relay, dest), exist_ok=True)
    os.replace(os.path.join(relay, "running", name), os.path.join(relay, dest, name))
    lease = dict(lease or {"worker": _header_worker(os.path.join(relay, dest, name)), "attempt": attempt})
    lease["state"] = "requeued"
    lease["requeued_at"] = now
    if not count_attempt:
        lease["attempt"] = max(attempt - 1, 1)   # claim() adds 1 back for a requeued lease
        _write_json(lease_path(lab, name), lease)
        return "requeued %s to %s (%s, attempt %d kept)" % (base, dest, why, attempt)
    lease["attempt"] = attempt
    _write_json(lease_path(lab, name), lease)
    return "requeued %s to %s (%s, attempt %d -> %d)" % (base, dest, why, attempt, attempt + 1)


def reclaim_orphans(lab, reason, count_attempt=False, now=None, alive=None):
    """Give back what a dead owner left behind. A live pid is never touched.
    - running/ file, no result in outbox, lease pid dead (or no pid and the cursor older than the worker's grace) -> _requeue,
      by default without counting the attempt.
    - claimed/running lease whose package file is not in running/ -> listed in plan/PROBLEMS-FROM-COD.md first, then deleted.
      A requeued/abandoned lease is kept (it carries the attempt count)."""
    now = time.time() if now is None else now
    alive = alive or pid_alive
    run = os.path.join(lab, "relay", "running")
    out = []
    try:
        names = sorted(n for n in os.listdir(run) if n.endswith(".md") and n != "README.md")
    except OSError:
        names = []
    present = {pkg_key(n) for n in names}
    for n in names:
        lease = read_lease(lab, n)
        if not lease or lease.get("state") not in ("claimed", "running"):
            continue   # no lease: requeue_orphans' job
        if _has_result(lab, n):
            out.append("skipped %s (result in outbox, %s)" % (n, reason))
            continue
        pid = lease.get("pid")
        if isinstance(pid, int) and pid > 0:
            if alive(pid):
                out.append("skipped %s (live pid %d, %s)" % (n, pid, reason))
                continue
            why = "%s: owner pid %d is dead" % (reason, pid)
        elif is_alive(lease, now):
            out.append("skipped %s (cursor within grace, %s)" % (n, reason))
            continue
        else:
            why = "%s: no owner pid and cursor older than %d min" % (reason, limit_min(lease.get("worker")))
        out.append(_requeue(lab, n, lease, now, why, count_attempt=count_attempt))
    lease_dir = os.path.join(lab, "relay", "lease")
    try:
        files = sorted(f for f in os.listdir(lease_dir) if f.endswith(".json"))
    except OSError:
        files = []
    for f in files:
        key = os.path.splitext(f)[0]
        if key in present or key == "oc-wake":
            continue
        lease = _read_json(os.path.join(lease_dir, f))
        if lease.get("state") not in ("claimed", "running"):
            continue
        pid = lease.get("pid")
        if isinstance(pid, int) and pid > 0 and alive(pid):
            continue   # a live pid is never touched
        base = lease.get("pkg") or key
        prob = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
        os.makedirs(os.path.dirname(prob), exist_ok=True)
        with open(prob, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("%s | relay-keeper | lease of package %s (pid %s) had no package file in running/ and was deleted (%s) | "
                     "relay/lease/%s | owner: none\n" % (_stamp(now), base, pid, reason, f))
        try:
            os.remove(os.path.join(lease_dir, f))
        except OSError:
            continue
        out.append("deleted lease %s (no package in running/, %s)" % (base, reason))
    return out


def expire_leases(lab, now=None, dry_run=False):
    """Every package in running/ with a dead lease and no result goes back to inbox (attempt+1) or to abandoned/. Exactly once.
    Uses is_alive() for BOTH Cod and OpenCode - heartbeat file no longer decides liveness (C2/T-287)."""
    now = time.time() if now is None else now
    run = os.path.join(lab, "relay", "running")
    out = []
    try:
        names = sorted(n for n in os.listdir(run) if n.endswith(".md"))
    except OSError:
        return out
    for n in names:
        lease = read_lease(lab, n)
        if not lease or lease.get("state") not in ("claimed", "running"):
            continue   # no lease: handled by requeue_orphans
        if is_alive(lease, now) or _has_result(lab, n):
            continue
        why = "lease frozen %d min" % int((now - float((lease.get("cursor") or {}).get("moved_at", now))) / 60)
        never_started = int((lease.get("cursor") or {}).get("calls", 1) or 0) == 0 and not (lease.get("cursor") or {}).get("commit") and not _last_errors(lab, n)
        free = never_started and int(lease.get("noop_requeues", 0) or 0) < 3   # a worker that made no call did not fail: no attempt counted, at most 3 times
        if dry_run:
            out.append("would requeue %s (%s%s)" % (os.path.splitext(n)[0], why, ", never started" if free else ""))
        elif free:
            lease["noop_requeues"] = int(lease.get("noop_requeues", 0) or 0) + 1
            out.append(_requeue(lab, n, lease, now, why + ", worker never started", count_attempt=False))
        else:
            out.append(_requeue(lab, n, lease, now, why))
    return out


def requeue_orphans(lab, now, seen, dry_run=False):
    """A package in running/ with no lease file has no owner. It is remembered the first time it is seen (seen = dict kept by the
    caller) and requeued once it has been ownerless longer than the worker's limit.
    NOW treats Cod AND OpenCode the same: cursor/lease is the only liveness signal (C2/T-287)."""
    run = os.path.join(lab, "relay", "running")
    out = []
    try:
        names = sorted(n for n in os.listdir(run) if n.endswith(".md"))
    except OSError:
        return out
    for n in names:
        lease = read_lease(lab, n)
        if lease and lease.get("state") in ("claimed", "running"):
            seen.pop(n, None)
            continue
        if _has_result(lab, n):
            continue
        worker = _header_worker(os.path.join(run, n))
        first = seen.setdefault(n, now)
        limit = limit_min(worker) * 60
        if now - first >= limit:
            if dry_run:
                out.append("would requeue %s (no lease, %s)" % (os.path.splitext(n)[0], worker))
            else:
                out.append(_requeue(lab, n, lease, now, "no lease, no owner (%s)" % worker))
                seen.pop(n, None)
    return out


def requeue_oc_running(lab, now, reason):
    """Requeue OpenCode packages from running/ when wake is frozen.
    This is called by watchdog when oc-wake heartbeat is stale.
    Returns list of requeue messages."""
    run = os.path.join(lab, "relay", "running")
    out = []
    try:
        names = sorted(n for n in os.listdir(run) if n.endswith(".md"))
    except OSError:
        return out
    for n in names:
        lease = read_lease(lab, n)
        if not lease or lease.get("worker") != "opencode":
            continue
        if _has_result(lab, n):
            continue
        out.append(_requeue(lab, n, lease, now, "OpenCode wake frozen: %s" % reason))
    return out


def enter_cycle(lab):
    """acquire_cycle_lock + export the holder pid so every child process (integrate, tests) passes the same lock."""
    if not acquire_cycle_lock(lab):
        return False
    if _read_json(cycle_lock_path(lab)).get("pid") == os.getpid():
        os.environ["UEFN_CYCLE_LOCK_PID"] = str(os.getpid())
    return True


def main(argv=None):
    """`relay_lease.py beat --lab DIR --pkg NNN --worker opencode [--commit SHA]` moves the worker's own cursor."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] != "beat":
        print("usage: relay_lease.py beat --lab DIR --pkg NNN --worker opencode [--commit SHA]")
        return 2
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True)
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--worker", default="opencode")
    ap.add_argument("--commit", default="")
    a = ap.parse_args(argv[1:])
    import tidy_writes   # T-1052: a --lab given as the project folder means its Claude/ folder
    a.lab = tidy_writes.claude_lab(a.lab)
    lease = renew(a.lab, a.pkg, a.worker, commit=a.commit or None)
    print(json.dumps({"pkg": os.path.splitext(os.path.basename(a.pkg))[0], "cursor": lease.get("cursor", {})}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())