#!/usr/bin/env python3
"""pipeline_guardian.py - keeps the relay pipeline alive without a Windows scheduler.

Usage: python tools/pipeline_guardian.py supervise [--lab DIR] [--interval-min N]
       python tools/pipeline_guardian.py once [--lab DIR]
       python tools/pipeline_guardian.py status [--lab DIR]
       python tools/pipeline_guardian.py stop [--lab DIR]

supervise runs one cycle every pipeline.interval_min minutes (default 5, 1-60). A cycle runs the
components of pipeline.components in order: orchestrate (--lab LAB --integrate-cmd ""), watchdog,
pm_routine (LAB --apply), the optional dc_auto and the optional second-brain hot update. A step that
raises or exits non-zero is logged and skipped; the loop does not die. STOP in the lab stops the
guardian at the next cycle; pipeline.enabled false turns the pipeline off. A newer VERSION in the
file on disk makes the guardian exit after the current cycle so ensure-pipeline.ps1 starts the new
one. Only one guardian per lab can supervise: a lock file with the pid is created at LAB/logs/pipeline-guardian.lock
and a second supervisor exits at once; a stale lock is never reclaimed. Built-in component commands that point
at an absolute .py outside the project or the kit are ignored in favour of the kit tool, and a missing script is
reported as one clear skipped line instead of a failing rc=2 cycle.
A stalled package (in running for more than 60 minutes, the same failure twice with nothing changed, or a flat
progress metric for three cycles) is moved back to inbox with a stall_note line; the heartbeat says "stalled" with
the reason and the guardian keeps cycling, waiting longer after each stall with no progress (at most 20 minutes).
It never exits because of a stall or an error in a cycle: only STOP or pipeline.enabled false end it. After a newer
file it relaunches itself. Every cycle it retires roadmap locks whose owner is gone; at start and once a day it runs
the kit self-clean (tools/cleanup.py, T-848).
Logs: LAB/logs/pipeline-guardian.log and LAB/logs/pipeline-guardian.json (heartbeat).
Stdlib only. No live LLM, no MCP, no pushes.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

VERSION = "1.3.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(ROOT, "tools")
HOOKS_DIR = os.path.join(ROOT, "project-template", "Claude", "hooks")
DEFAULT_COMPONENTS = ["orchestrate", "watchdog", "pm_routine", "dc_auto", "brain_hot_update", "log_rotate"]
OPTIONAL = ("dc_auto", "brain_hot_update", "log_rotate")
STEP_TIMEOUT = 900
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import relay_lease
except ImportError:
    relay_lease = None

LOCK_FILE = "pipeline-guardian.lock"
STALL_MIN = 60
REPEAT_CYCLES = 2
FLAT_CYCLES = 3
STALL_STATE_FILE = "pipeline-guardian-stalls.json"
STALL_NOTE = "stall_note"
STALL_PAUSE_MAX_S = 1200   # below HUNG_WARN_S: a waiting guardian must not look hung


def lab_dir(lab=None):
    env_lab = os.environ.get("UEFN_LAB")
    project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    return os.path.abspath(lab or env_lab or os.path.join(project, "Claude"))


def project_dir(lab):
    """Project root for a lab path (<project>/Claude -> <project>), for kit_config calls."""
    normalized = os.path.normpath(lab)
    if os.path.basename(normalized).lower() == "claude":
        return os.path.dirname(normalized)
    return lab


def log_path(lab):
    return os.path.join(lab, "logs", "pipeline-guardian.log")


def heartbeat_path(lab):
    return os.path.join(lab, "logs", "pipeline-guardian.json")


def lock_path(lab):
    return os.path.join(lab, "logs", LOCK_FILE)


def stop_path(lab):
    return os.path.join(lab, "STOP")


LOG_MAX_BYTES = 1024 * 1024


def trim_log(p, cap=LOG_MAX_BYTES):
    """T-1047: a log over the cap keeps its newest half (whole lines)."""
    try:
        if os.path.getsize(p) <= cap:
            return
        with open(p, "rb") as f:
            f.seek(-(cap // 2), os.SEEK_END)
            tail = f.read()
        with open(p, "wb") as f:
            f.write(tail[tail.find(b"\n") + 1:])
    except OSError:
        pass


def append_log(lab, message):
    try:
        p = log_path(lab)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        trim_log(p)
        with open(p, "a", encoding="utf-8", newline="\n") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), message))
    except OSError:
        pass


def reclaim_log_path(lab):
    return os.path.join(lab, "logs", "relay-reclaim.log")


def append_reclaim_log(lab, message):
    """One line per reclaim, in LAB/logs/relay-reclaim.log (never in the guardian log)."""
    try:
        p = reclaim_log_path(lab)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        trim_log(p)
        with open(p, "a", encoding="utf-8", newline="\n") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), message))
    except OSError:
        pass


def reclaim_orphans_now(lab, reason):
    """Reclaim dead/expired lease orphans once, before the first guardian cycle.
    A live pid is never touched. Returns the list of reclaimed messages."""
    if not relay_lease:
        return []
    try:
        msgs = relay_lease.reclaim_orphans(lab, reason) or []
    except Exception as e:
        append_log(lab, "reclaim_orphans error: %s" % type(e).__name__)
        return []
    for m in msgs:
        if str(m).startswith("skipped"):   # a live pid / fresh cursor / finished package is not a reclaim: no log line
            continue
        append_reclaim_log(lab, "reclaim_orphans: %s" % m)
    return msgs


def write_heartbeat(lab, state):
    data = dict(state)
    data["ts"] = time.time()
    data["time"] = datetime.datetime.now().isoformat(timespec="seconds")
    data["version"] = VERSION
    try:
        p = heartbeat_path(lab)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, p)
    except OSError:
        pass
    return data


def read_heartbeat(lab):
    try:
        with open(heartbeat_path(lab), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def read_lock(lab):
    try:
        with open(lock_path(lab), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


STALE_LOCK_MIN_S = 300          # never reclaim a lock younger than 5 min
HUNG_WARN_S = 1800              # live pid, no cycle for 30 min -> warn only


def lock_state(lab, interval_min, now=None):
    """Return ('manual'|'live'|'stale'|'hung', pid, idle_seconds) for an existing lock file."""
    now = time.time() if now is None else now
    lock = read_lock(lab)
    if lock.get("manual"):   # T-842: set on purpose from the console: never stale, never reclaimed
        return "manual", None, 0.0
    pid = lock.get("pid")
    stamps = []
    try:
        stamps.append(os.path.getmtime(lock_path(lab)))
    except OSError:
        pass
    hb = read_heartbeat(lab)
    if hb.get("pid") == pid and isinstance(hb.get("ts"), (int, float)):
        stamps.append(float(hb["ts"]))          # only the heartbeat of the lock owner counts
    idle = max(0.0, now - max(stamps)) if stamps else 0.0
    if pid_alive(pid):
        return ("hung" if idle > HUNG_WARN_S else "live"), pid, idle
    if idle > max(interval_min * 120, STALE_LOCK_MIN_S):
        return "stale", pid, idle
    return "live", pid, idle


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def digest(text):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:12]


def stall_state_path(lab):
    return os.path.join(lab, "logs", STALL_STATE_FILE)


def read_stall_state(lab):
    try:
        with open(stall_state_path(lab), encoding="utf-8") as f:
            state = json.load(f)
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def write_stall_state(lab, state):
    try:
        path = stall_state_path(lab)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except OSError:
        pass


def file_fingerprint(path):
    try:
        st = os.stat(path)
        with open(path, "rb") as f:
            content = hashlib.sha256(f.read()).hexdigest()[:12]
        return "%d-%d-%s" % (st.st_size, int(st.st_mtime), content)
    except OSError:
        return ""


def relay_files(lab, folder, suffix=".md"):
    d = os.path.join(lab, "relay", folder)
    try:
        return sorted(n for n in os.listdir(d) if n.endswith(suffix) and os.path.isfile(os.path.join(d, n)))
    except OSError:
        return []


def last_committed_line(lab):
    for line in reversed(read_text(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")).splitlines()):
        if "COMMITTED" in line:
            return " ".join(line.split())[:200]
    return ""


def relay_fingerprint(lab):
    parts = []
    for folder, suffix in (("inbox", ".md"), ("running", ".md"), ("done", ".md"), ("outbox", ".result.md")):
        for name in relay_files(lab, folder, suffix):
            parts.append("%s/%s=%s" % (folder, name, file_fingerprint(os.path.join(lab, "relay", folder, name))))
    parts.append("feedback=" + last_committed_line(lab))
    return digest("|".join(parts))


def progress_fingerprint(lab):
    return digest("%d done|%d results|%s" % (len(relay_files(lab, "done")),
                                             len(relay_files(lab, "outbox", ".result.md")),
                                             last_committed_line(lab)))


def failed_results(results):
    """Failed steps that can stall the queue. An optional step (dc_auto, brain_hot_update) failing never does."""
    return [r for r in results if r.get("result") != "ok" and r.get("name") not in OPTIONAL]


def failure_fingerprint(results):
    failed = failed_results(results)
    if not failed:
        return ""
    return digest("|".join("%s=%s" % (r.get("name", ""), r.get("result", "")) for r in failed))


def failure_summary(results):
    return ", ".join("%s %s" % (r.get("name", ""), r.get("result", "")) for r in failed_results(results))[:200]


def append_stall_note(path, message):
    line = "%s: %s" % (STALL_NOTE, " ".join(str(message).split())[:240])
    lines = read_text(path).splitlines()
    if any(ln.strip() == line for ln in lines):
        return False
    while lines and not lines[-1].strip():
        lines.pop()
    lines.append(line)
    write_text(path, "\n".join(lines) + "\n")
    return True


def requeue_stalled(lab, names, reason, cycle, log):
    """Move stalled packages from running back to inbox; note packages already in inbox in place."""
    running, inbox = os.path.join(lab, "relay", "running"), os.path.join(lab, "relay", "inbox")
    message = "stall exit: %s; requeued to inbox by the pipeline guardian (cycle %d)" % (reason, cycle)
    moved, noted = [], []
    for name in names:
        src, dst = os.path.join(running, name), os.path.join(inbox, name)
        if os.path.isfile(src):
            append_stall_note(src, message)
            if os.path.exists(dst):
                log("cycle %d | STALL | %s already in inbox, left both files" % (cycle, name))
                continue
            os.makedirs(inbox, exist_ok=True)
            os.replace(src, dst)
            moved.append(name)
        elif os.path.isfile(dst):
            append_stall_note(dst, message)
            noted.append(name)
    return moved, noted


def _lease_cursor_fresh(lab, name, now):
    """Return True if the package's lease cursor was moved within STALL_MIN minutes.

    A fresh lease means another actor is still actively working on this package, so
    check_stall must not requeue it even if the file mtime in running/ is old.
    """
    try:
        lease = relay_lease.read_lease(lab, name)
    except Exception:
        return False
    if lease is None:
        return False
    cursor = lease.get("cursor") or {}
    moved_at = cursor.get("moved_at")
    if not moved_at:
        return False
    try:
        age_min = (now - float(moved_at)) / 60.0
    except (TypeError, ValueError):
        return False
    return age_min <= STALL_MIN


def _pkg_id_from_name(name):
    """Extract the numeric package ID from a package name like '559-t-616.md'."""
    m = re.match(r"(\d+)", name)
    return m.group(1) if m else None


def _cod_activity_fresh(lab, pkg_id, now):
    """Return True if there's a cod-activity.jsonl row for pkg_id within STALL_MIN minutes."""
    if not pkg_id:
        return False
    act_path = os.path.join(lab, "logs", "cod-activity.jsonl")
    try:
        with open(act_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    row_pkg = str(row.get("pkg") or "").strip()
                    if row_pkg == pkg_id or row_pkg.endswith("-t-" + pkg_id) or row_pkg.startswith(pkg_id + "-"):
                        ts = row.get("ts")
                        if ts:
                            age_min = (now - float(ts)) / 60.0
                            if age_min <= STALL_MIN:
                                return True
                except (json.JSONDecodeError, TypeError):
                    continue
    except OSError:
        pass
    return False


def self_clean_step(lab, force=False):
    """T-848: dead roadmap locks every cycle; the full self-clean at start and once a day. Never stops the guardian."""
    try:
        if relay_lease:
            for name in ("ROADMAP.md.lock", "ROADMAP.lock", ".ROADMAP.md.lock", ".ROADMAP.lock"):
                if relay_lease.retire_dead_lock(os.path.join(lab, "docs", name)):
                    append_log(lab, "dead lock retired: docs/%s" % name)
        if TOOLS_DIR not in sys.path:
            sys.path.insert(0, TOOLS_DIR)
        import cleanup
        if not (force or cleanup.self_clean_due(lab)):
            return None
        # a lab in the temp folder is a test lab: the kit repo (worktrees, tags) is none of its business
        temp = path_inside(lab, (tempfile.gettempdir(), os.path.realpath(tempfile.gettempdir())))
        res = cleanup.self_clean(lab, None if temp else ROOT, apply=True)
        append_log(lab, cleanup.self_clean_summary(res))
        return res
    except Exception as e:
        append_log(lab, "self-clean error: %s" % type(e).__name__)
        return None


def check_stall(lab, cycle, results, now=None, logger=None):
    """Stop the guardian when the queue is stuck; return the report or None when all is well."""
    now = time.time() if now is None else now
    log = logger or (lambda message: append_log(lab, message))
    state = read_stall_state(lab)
    signature = relay_fingerprint(lab)
    progress = progress_fingerprint(lab)
    failure = failure_fingerprint(results)
    inbox, running = relay_files(lab, "inbox"), relay_files(lab, "running")
    active = bool(inbox or running)
    reasons, stale = [], []
    live = []  # running packages still being worked on (fresh lease or fresh cod activity)
    for name in running:
        try:
            age = (now - os.path.getmtime(os.path.join(lab, "relay", "running", name))) / 60.0
        except OSError:
            continue
        if age > STALL_MIN:
            if _lease_cursor_fresh(lab, name, now):
                live.append(name)
            elif _cod_activity_fresh(lab, _pkg_id_from_name(name), now):
                live.append(name)
            else:
                stale.append(name)
                reasons.append("package %s in running %d min (limit %d)" % (name, int(age), STALL_MIN))
    repeat = 1 if failure else 0
    if active and failure and failure == state.get("failure") and signature == state.get("signature"):
        repeat = int(state.get("repeat", 0) or 0) + 1
    if active and repeat >= REPEAT_CYCLES:
        reasons.append("same failure in %d cycles with nothing changed (%s)" % (repeat, failure_summary(results)))
    flat = 1
    if active and progress == state.get("progress") and signature == state.get("signature"):
        flat = int(state.get("flat", 0) or 0) + 1
    # T-617 (pkg-559): a package that is still being worked on (fresh lease cursor or fresh
    # cod-activity rows) makes the flat progress metric meaningless, so the flat counter is
    # reset while such a package exists and the flat rule does not fire.
    if live:
        flat = 0
    if active and flat >= FLAT_CYCLES:
        reasons.append("progress metric flat for %d cycles" % flat)
    new_state = {"cycle": cycle, "signature": signature, "progress": progress, "failure": failure,
                 "repeat": repeat, "flat": flat, "last_check": now, "active": active}
    if not reasons:
        new_state.update({"stalled": False, "reason": "", "requeued": [], "noted": []})
        write_stall_state(lab, new_state)
        return None
    reason = "; ".join(reasons)
    # T-617 (pkg-559): when the flat-metric rule fires, targets must be only stale packages.
    # A running package with a fresh lease cursor (actively worked on) is never a target;
    # neither is one with fresh cod-activity rows. While such a package exists the flat
    # counter is reset, so the flat-metric rule does not fire at all.
    targets = stale or []
    if not targets and not running:
        targets = inbox[:1]
    elif not targets and running and not live:
        targets = running[:1]
    moved, noted = requeue_stalled(lab, targets, reason, cycle, log)
    log("cycle %d | STALL | %s | requeued %s%s" % (cycle, reason, ",".join(moved) or "none",
                                                  (" noted " + ",".join(noted)) if noted else ""))
    new_state.update({"stalled": True, "reason": reason, "last_stall": now, "repeat": 0, "flat": 0,
                      "requeued": moved, "noted": noted})
    write_stall_state(lab, new_state)
    return {"reason": reason, "requeued": moved, "noted": noted, "targets": targets}


def acquire_lock(lab):
    """C4: exclusive fail-closed lock. Returns True only if we own the lock.
    If another instance holds it (regardless of whether its PID is alive), we exit immediately
    — no reclaiming stale locks, no 'newer cleans up older'.
    """
    path = lock_path(lab)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    except OSError:
        return False
    # C4: fail closed — if the lock already exists, we cannot own it; exit immediately.
    # The "newer cleans up older" pattern is removed; only one guardian per lab is valid.
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            interval = config(lab)[1]
        except Exception:
            interval = 5
        state, pid, idle = lock_state(lab, interval)
        if state == "stale":
            claim = path + ".reclaim"
            try:
                cfd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # only one reclaimer at a time
            except OSError:
                return False
            try:
                os.close(cfd)
                if lock_state(lab, interval)[1] != pid:      # lock changed while we waited: not ours to remove
                    return False
                append_log(lab, "stale lock removed (pid %s not alive, no cycle for %d min)" % (pid, idle // 60))
                os.remove(path)
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except OSError:
                return False
            finally:
                try:
                    os.remove(claim)
                except OSError:
                    pass
        else:
            if state == "hung":
                append_log(lab, "guardian pid %s looks hung: no cycle for %d min; kill it by hand" % (pid, idle // 60))
            return False
    except OSError:
        return False
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"pid": os.getpid(), "time": datetime.datetime.now().isoformat(timespec="seconds")}, f)
            f.write("\n")
    except OSError:
        try:
            os.remove(path)
        except OSError:
            pass
        return False
    return True


def _write_lock(lab, lock):
    path = lock_path(lab)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lock, f)
        f.write("\n")
    os.replace(tmp, path)


def set_manual_lock(lab, by="console"):
    """T-842: hold the lock on purpose, so no guardian starts. A guardian that is already running is not touched."""
    old = read_lock(lab)
    running = old.get("running") if old.get("manual") else old.get("pid")
    lock = {"manual": True, "by": by, "time": datetime.datetime.now().isoformat(timespec="seconds")}
    if pid_alive(running):
        lock["running"] = running   # not "pid": release_lock of that guardian must not remove the manual lock
    _write_lock(lab, lock)
    append_log(lab, "lock set by hand (by %s): no guardian will start until it is removed" % by)
    return {"ok": True, "message": "Lock set: no new pipeline will start. A running one keeps running."}


def remove_lock(lab, by="console", confirm=False, now=None):
    """T-842: remove the lock when it is manual, its process is gone, or (with confirm) the process has not finished a cycle for
    more than 30 minutes. The lock of a healthy running guardian is refused. No process is ever killed."""
    path = lock_path(lab)
    if not os.path.isfile(path):
        return {"ok": True, "message": "There is no lock."}
    lock = read_lock(lab)
    pid = lock.get("pid")
    if lock.get("manual"):
        why = "manual lock"
    elif not pid_alive(pid):
        why = "pid %s is not running" % pid
    else:
        idle = lock_state(lab, 5, now)[2]
        if idle <= HUNG_WARN_S:
            return {"ok": False, "error": "The pipeline (pid %s) is running and healthy: turn it off instead." % pid}
        if not confirm:
            return {"ok": False, "need_confirm": True,
                    "error": "Pid %s has not finished a cycle for %d min. Removing the lock does not stop that process." % (pid, idle // 60)}
        why = "pid %s hung, no cycle for %d min, process not killed" % (pid, idle // 60)
    running = lock.get("running") if lock.get("manual") else None
    try:
        if running and pid_alive(running):   # the guardian that was running under the manual lock gets its own lock back
            _write_lock(lab, {"pid": running, "time": datetime.datetime.now().isoformat(timespec="seconds")})
        else:
            os.remove(path)
    except OSError as e:
        return {"ok": False, "error": "could not remove the lock: %s" % type(e).__name__}
    append_log(lab, "lock removed by %s (%s)" % (by, why))
    return {"ok": True, "message": "Lock removed."}


def release_lock(lab):
    """C4: only release the lock if it's ours. Don't remove someone else's lock."""
    try:
        data = read_lock(lab)
        if data.get("pid") == os.getpid():
            os.remove(lock_path(lab))
    except OSError:
        pass


def config(lab):
    try:
        if TOOLS_DIR not in sys.path:
            sys.path.insert(0, TOOLS_DIR)
        import kit_config
        enabled = kit_config.get("pipeline.enabled", project_dir(lab), True)
        interval = kit_config.get("pipeline.interval_min", project_dir(lab), 5)
        components = kit_config.get("pipeline.components", project_dir(lab), DEFAULT_COMPONENTS)
    except Exception:
        enabled, interval, components = True, 5, DEFAULT_COMPONENTS
    if not isinstance(interval, int) or isinstance(interval, bool) or not 1 <= interval <= 60:
        interval = 5
    if not isinstance(components, list):
        components = list(DEFAULT_COMPONENTS)
    return enabled is not False, interval, components


def version_of(text):
    m = re.search(r'^VERSION\s*=\s*"([0-9][0-9.]*)"', text, re.M)
    return m.group(1) if m else ""


def disk_version():
    try:
        with open(os.path.abspath(globals().get("__file__", "")), encoding="utf-8") as f:
            return version_of(f.read()) or VERSION
    except OSError:
        return VERSION


def newer_version(found, running=VERSION):
    def parts(v):
        try:
            return tuple(int(x) for x in str(v).split("."))
        except ValueError:
            return (0,)
    return parts(found) > parts(running)


def brain_hot_script(lab):
    names = ("brain_hot_update.py", "brain_hot.py")
    dirs = (os.path.join(lab, "hooks"), HOOKS_DIR, os.path.join(ROOT, "hooks"), TOOLS_DIR)
    for d in dirs:
        for name in names:
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
    return None


def resolve_component(component, lab):
    if isinstance(component, str):
        name = component
        script = os.path.join(TOOLS_DIR, name + ".py")
        if name == "orchestrate":
            return name, [sys.executable, script, "--lab", lab, "--integrate-cmd", ""]
        if name == "watchdog":
            return name, [sys.executable, script, "--lab", lab]
        if name == "pm_routine":
            return name, [sys.executable, script, lab, "--apply"]
        if name == "dc_auto":
            # dc_auto needs the Director's Cut proposal; a normal project has none, so the step is not part of its cycle
            ready = os.path.isfile(script) and os.path.isfile(os.path.join(lab, "scratch", "T-028-proposal.md"))
            return name, [sys.executable, script, lab] if ready else None
        if name == "brain_hot_update":
            hot = brain_hot_script(lab)
            return name, [sys.executable, hot] if hot else None
        if name == "log_rotate":
            # T-844: once a day; --if-missed also retries the files that were locked
            return name, [sys.executable, os.path.join(TOOLS_DIR, "debug_log_rotate.py"), "--daily", "--lab", lab, "--if-missed"]
        if name == "model_keeper":
            script = os.path.join(TOOLS_DIR, "model_keeper.py")
            return name, [sys.executable, script, "once", "--lab", lab]
        return name, None
    if isinstance(component, dict):
        name = str(component.get("name") or "custom")
        raw = component.get("cmd")
        if isinstance(raw, str):
            cmd = shlex.split(raw)
        elif isinstance(raw, list):
            cmd = [str(x) for x in raw]
        else:
            cmd = []
        cmd = [x.replace("{lab}", lab) for x in cmd]
        return name, cmd or None
    return "unknown", None


def path_inside(path, roots):
    p = os.path.normcase(os.path.abspath(path))
    for root in roots:
        r = os.path.normcase(os.path.abspath(root))
        if p == r or p.startswith(r + os.sep):
            return True
    return False


def safe_component(component, lab):
    """Return (name, command, warning). Bad absolute or missing scripts never reach subprocess."""
    name, cmd = resolve_component(component, lab)
    if cmd is None:
        return name, None, None
    script = next((x for x in cmd if str(x).lower().endswith(".py")), "")
    if not script:
        return name, cmd, None
    if not os.path.isabs(script):
        script = os.path.join(project_dir(lab), script)
    if not os.path.isfile(script):
        return name, None, "missing script: %s" % script
    if os.path.isabs(script) and name in DEFAULT_COMPONENTS and not path_inside(script, (project_dir(lab), ROOT)):
        fallback = resolve_component(name, lab)[1]
        if fallback:
            return name, fallback, ("ignored absolute path outside project/kit (%s), using kit %s.py" % (script, name))
        return name, None, "absolute path outside project/kit: %s" % script
    return name, cmd, None


def component_interval(component, lab):
    """Minutes between runs for one component; 0 means every cycle. The keeper default lives in kit settings."""
    data = component if isinstance(component, dict) else {"name": component}
    raw = data.get("interval_min")
    if raw is None and str(data.get("name")) == "model_keeper":
        try:
            if TOOLS_DIR not in sys.path:
                sys.path.insert(0, TOOLS_DIR)
            import kit_config
            raw = kit_config.get("pipeline.component_examples.model_keeper.interval_min", project_dir(lab), None)
        except Exception:
            raw = None
    try:
        minutes = int(raw)
    except (TypeError, ValueError):
        return 0
    return minutes if 1 <= minutes <= 60 else 0


def run_cycle(lab, cycle, components, logger=None, now=None, last=None):
    log = logger or (lambda m: append_log(lab, m))
    now = time.time() if now is None else float(now)
    if last is None:
        last = read_heartbeat(lab).get("component_last") or {}
    results = []
    for component in components:
        name, cmd, warning = safe_component(component, lab)
        if cmd is None:
            if name not in OPTIONAL and name != "unknown" and name != "model_keeper":
                log("cycle %d | %s | skipped (%s)" % (cycle, name, warning or "not installed"))
            continue
        interval = component_interval(component, lab)
        if interval:
            try:
                previous = float(last.get(name))
            except (TypeError, ValueError):
                previous = None
            if previous is not None and now - previous < interval * 60:
                log("cycle %d | %s | waiting (runs every %d min)" % (cycle, name, interval))
                continue
            last[name] = now
        if warning:
            log("cycle %d | %s | %s" % (cycle, name, warning))
        start = time.time()
        elapsed = 0.0
        try:
            r = subprocess.run(cmd, cwd=lab, capture_output=True, text=True, timeout=STEP_TIMEOUT,
                               encoding="utf-8", errors="replace")
            elapsed = time.time() - start
            result = "ok" if r.returncode == 0 else "failed (rc=%d)" % r.returncode
            if r.returncode == 0 and "START FAILED" in ((r.stdout or "") + (r.stderr or "")):
                result = "WARN"   # T-245: exit 0 but the component says it could not start
        except Exception as e:
            elapsed = time.time() - start
            result = "failed (%s)" % type(e).__name__
        log("cycle %d | %s | %s" % (cycle, name, result))
        if elapsed > STEP_TIMEOUT:
            log("cycle %d | SLOW STEP | step %s took %d seconds (> %d min threshold)" % (
                cycle, name, int(elapsed), STEP_TIMEOUT // 60))
        results.append({"name": name, "result": result, "elapsed": round(elapsed, 2)})
    return results


def still_active(exit_code):
    """Windows: a process handle can be opened after the process ended; only exit code 259 means it still runs."""
    return exit_code == 259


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
            return bool(got) and still_active(code.value)
        os.kill(pid, 0)
        return True
    except Exception:
        return False


def status_text(lab):
    enabled, interval, _ = config(lab)
    lines = ["Pipeline is enabled." if enabled else "Pipeline is disabled (pipeline.enabled is false)."]
    if enabled:
        if os.path.isfile(stop_path(lab)):
            lines.append("STOP file is present: the guardian will stop at the next cycle.")
        hb = read_heartbeat(lab)
        age = time.time() - float(hb.get("ts", 0) or 0) if isinstance(hb.get("ts", 0), (int, float)) else 10 ** 9
        if pid_alive(hb.get("pid")) and age <= max(interval * 120, 120):
            lines.append("Pipeline guardian is running (pid %s, version %s, last cycle %s)." % (
                hb.get("pid"), hb.get("version", "?"), hb.get("time", "?")))
        else:
            lines.append("Pipeline guardian is not running (no fresh heartbeat).")
            lock = read_lock(lab)
            if pid_alive(lock.get("pid")):
                lines.append("A guardian holds the single-process lock (pid %s); this one will not start cycles." % lock["pid"])
        if hb.get("status") == "stalled":
            lines.append("Pipeline guardian saw a stall and keeps retrying: %s" % str(hb.get("stall") or hb.get("reason") or "see the log")[:200])
        lines.append("Interval: %d minute(s)." % interval)
        lines.append("Log: %s" % log_path(lab))
    return "\n".join(lines)


def stop(lab):
    try:
        with open(stop_path(lab), "w", encoding="utf-8", newline="\n") as f:
            f.write("")
    except OSError as e:
        append_log(lab, "stop failed: %s" % type(e).__name__)
        return 1
    append_log(lab, "stop requested (STOP file created)")
    print("Pipeline stop requested: the guardian stops at the next cycle.")
    return 0


def once(lab):
    # Call reclaim_orphans once at guardian start, before the first cycle.
    reclaim_orphans_now(lab, "guardian start")
    self_clean_step(lab)

    enabled, interval, components = config(lab)
    if os.path.isfile(stop_path(lab)):
        print("Pipeline is stopped (STOP file present).")
        return 0
    if not enabled:
        print("Pipeline is disabled (pipeline.enabled is false).")
        return 0
    last = read_heartbeat(lab).get("component_last") or {}
    results = run_cycle(lab, 1, components, last=last)
    stall = check_stall(lab, 1, results)
    heartbeat = {"pid": os.getpid(), "cycle": 1, "interval_min": interval,
                 "status": "idle", "steps": results, "component_last": last}
    if stall:
        heartbeat.update({"status": "stalled", "stall": stall["reason"], "requeued": stall["requeued"]})
    write_heartbeat(lab, heartbeat)
    failed = sum(1 for r in results if r["result"] != "ok")
    print("Pipeline cycle finished: %d step(s), %d failed.%s" % (
        len(results), failed, (" STALL: " + stall["reason"]) if stall else ""))
    return 0


def stall_pause(interval_min, stalls):
    """Seconds to wait after a cycle: the interval, doubled for each stall in a row without progress, capped."""
    base = interval_min * 60
    return max(base, min(base * 2 ** min(stalls, 8), STALL_PAUSE_MAX_S))


def supervise(lab=None, interval_min=None, sleep=time.sleep, max_cycles=None, clock=time.time):
    lab = lab_dir(lab)
    if not os.path.isdir(lab):   # T-795: never create a lab folder from a wrong path; say it on stderr and exit
        try:
            sys.stderr.write("guardian error: the lab folder does not exist: %s\n" % lab)
        except Exception:
            pass
        return "no-lab"
    if not acquire_lock(lab):
        append_log(lab, "guardian already running (lock pid %s), exiting" % read_lock(lab).get("pid"))
        return "locked"
    cycle = 0
    stalls, stalled_progress = 0, None
    try:
        append_log(lab, "guardian v%s on (pid %d, lab %s)" % (VERSION, os.getpid(), lab))
        reclaim_orphans_now(lab, "guardian start")   # also the SessionStart path: ensure-pipeline.ps1 starts this supervisor
        while max_cycles is None or cycle < max_cycles:
            if os.path.isfile(stop_path(lab)):
                try:
                    os.remove(stop_path(lab))
                except OSError:
                    pass
                append_log(lab, "guardian off: STOP file found")
                write_heartbeat(lab, {"pid": os.getpid(), "cycle": cycle, "status": "stopped", "steps": []})
                return "stopped"
            enabled, interval, components = config(lab)
            if interval_min is not None and isinstance(interval_min, int) and 1 <= interval_min <= 60:
                interval = interval_min
            if not enabled:
                append_log(lab, "guardian off: pipeline.enabled is false")
                write_heartbeat(lab, {"pid": os.getpid(), "cycle": cycle, "status": "disabled", "steps": []})
                return "disabled"
            cycle += 1
            last = read_heartbeat(lab).get("component_last") or {}
            try:
                if relay_lease and not relay_lease.enter_cycle(lab):
                    results = []
                    append_log(lab, "cycle %d | locked: another process holds the lab cycle lock, skipped" % cycle)
                else:
                    try:
                        self_clean_step(lab, force=cycle == 1)
                        results = run_cycle(lab, cycle, components, last=last)
                    finally:
                        if relay_lease:
                            relay_lease.release_cycle_lock(lab)
            except Exception as e:
                results = []
                append_log(lab, "cycle %d error: %s" % (cycle, type(e).__name__))
            try:
                stall = check_stall(lab, cycle, results, now=clock(), logger=lambda m: append_log(lab, m))
            except Exception as e:   # the guardian reports, it never stops by itself
                stall = None
                append_log(lab, "cycle %d stall check error: %s" % (cycle, type(e).__name__))
            # C4: one watchdog log line per cycle
            append_log(lab, "cycle %d | watchdog: guardian cycle ran %d step(s)" % (cycle, len(results)))
            heartbeat = {"pid": os.getpid(), "cycle": cycle, "interval_min": interval,
                         "status": "idle", "steps": results, "component_last": last}
            if stall:
                heartbeat.update({"status": "stalled", "stall": stall["reason"], "requeued": stall["requeued"]})
            progress = progress_fingerprint(lab)
            if stall:
                stalls = stalls + 1 if progress == stalled_progress else 1
                stalled_progress = progress
            elif progress != stalled_progress:
                stalls = 0
            write_heartbeat(lab, heartbeat)
            found = disk_version()
            if newer_version(found):
                append_log(lab, "hot update: file has %s, running %s: relaunching" % (found, VERSION))
                write_heartbeat(lab, {"pid": os.getpid(), "cycle": cycle, "status": "hot-update", "steps": results})
                return "hot-update"
            if max_cycles is None or cycle < max_cycles:
                pause = stall_pause(interval, stalls)
                if pause > interval * 60:
                    append_log(lab, "cycle %d | stalled: next try in %d s" % (cycle, pause))
                sleep(pause)
        return "rounds"
    finally:
        release_lock(lab)


def relaunch(lab, interval_min=None):
    """T-848: after a hot update start the new file, detached; the lock is already released."""
    cmd = [sys.executable, os.path.abspath(__file__), "supervise", "--lab", lab]
    if interval_min:
        cmd += ["--interval-min", str(interval_min)]
    flags = 0x08000000 | 0x00000200 if os.name == "nt" else 0   # no window, own process group
    try:
        subprocess.Popen(cmd, cwd=lab, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, creationflags=flags, start_new_session=os.name != "nt")
    except OSError as e:
        append_log(lab, "relaunch failed: %s" % type(e).__name__)
        return False
    append_log(lab, "relaunched after the hot update")
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pipeline guardian (supervise / once / status / stop)")
    sub = ap.add_subparsers(dest="mode")
    for mode in ("supervise", "once", "status", "stop"):
        p = sub.add_parser(mode)
        p.add_argument("--lab")
        if mode == "supervise":
            p.add_argument("--interval-min", type=int)
    args = ap.parse_args(argv)
    if not args.mode:
        ap.print_help()
        return 2
    lab = lab_dir(args.lab)
    if args.mode == "supervise":
        outcome = supervise(lab, getattr(args, "interval_min", None))
        if outcome == "hot-update":
            relaunch(lab, getattr(args, "interval_min", None))
        print("Pipeline guardian: %s." % outcome)
    elif args.mode == "once":
        return once(lab)
    elif args.mode == "status":
        print(status_text(lab))
    elif args.mode == "stop":
        return stop(lab)
    return 0


if __name__ == "__main__":
    sys.exit(main())
