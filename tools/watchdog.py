#!/usr/bin/env python3
"""Watchdog for Cod (T-111). Called by a schedule every 5 minutes. It reads FILES only, never the terminal of Cod.

Looks at: LAB/relay/inbox, LAB/relay/running, LAB/logs/cod-activity.jsonl (written by hooks/cod_activity.py) and the mtime of
LAB/plan/FEEDBACK-FROM-COD.md.
  - inbox empty                                  -> logs IDLE
  - something in running, or Cod active < --idle-min minutes ago -> busy, does nothing
  - inbox has packages, running empty, no activity for --idle-min minutes -> moves the oldest package to running/ and starts ONE
    non-interactive run (--run-cmd; {do} = the package "do:" text, {id} = package id, {file} = package path) and logs 'started pkg-N'
  - a real outbox/<id>.result.md for a running package -> moves that package to done/ and logs 'closed pkg-N'
It never starts a second run within --idle-min minutes of its own last start, but reports cod=idle while that guard is active: only a package in running/ (or recent Cod activity) means busy. No answer from an owner is ever waited for.
Also: counts classifier blocks (last hour) and idle minutes in LAB/logs/watchdog.log; after 3 blocks in one hour it appends one
line to LAB/plan/PROBLEMS-FROM-COD.md (at most once per hour); writes LAB/plan/STATUS.md (max 15 lines). One plain JSON decision
line per worker and cycle goes to LAB/logs/watchdog-decisions.jsonl (rolled at 2 MB) for the Architecture page.

Usage: watchdog.py [--lab DIR] [--run-cmd "claude -p {do} --permission-mode acceptEdits"] [--idle-min 10] [--dry-run]
LAB defaults to $UEFN_LAB, else $CLAUDE_PROJECT_DIR/Claude, else ./Claude. Exit code is always 0 unless the arguments are wrong.
Stdlib only.
"""
import argparse
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
import uuid
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import relay_lease
except ImportError:
    relay_lease = None
try:
    import problems_summary  # T-852: same hooks folder as relay_lease
except ImportError:
    problems_summary = None
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import model_route
except ImportError:
    model_route = None
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import worker_resolve   # T-796: which worker programs exist (claude, opencode); neither is required
except ImportError:
    worker_resolve = None
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import limit_resume
except ImportError:
    limit_resume = None
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
    import budget_governor
    import budget_read
except ImportError:
    budget_governor = budget_read = None

ABANDON_MIN = 20      # Cod's last event is a Stop this long ago and its package is still in running/: nobody is working on it
OC_ABANDON_MIN = 45   # OpenCode's heartbeat untouched this long with a package of its own in running/
MAX_REQUEUES = 3      # after this many returns to inbox a package is left alone and logged
START_GUARD_MIN = 3   # minutes between two starts of Cod (a run that ended must not block the next one for 10 minutes)
PARK_MIN = 3   # minutes after a Stop event before Cod counts as waiting (owner 2026-11-25: it must not sit idle)
COD_INTERACTIVE_IDLE_MIN = 5  # T-270: interactive Cod with no tool call for N minutes is idle even if window open
DEFAULT_OC_CMD = "opencode run {do}"
OC_PROMPT = ("You are the relay worker for opencode. Read Claude/relay/OPENCODE-WORKER.md and follow it: run "
             "python Claude/hooks/relay_plan.py --worker opencode, take the next package from Claude/relay/inbox and keep working "
             "until nothing is left for opencode. Never ask the owner; write a DECISION line when unclear.")
# T-808: the free-mode close rule, in the text every worker receives. A package is finished only when its file is in relay/done.
FREE_MODE_RULE = ("\n\nCLOSE RULE (every package): (A) at the START write 3 lines at the top of the night log: package, goal, steps left. "
                  "(B) Steps in this order, each ticked in the night log: commit, result file in relay/outbox, move the package file to relay/done, roadmap row Done. "
                  "A package is NOT finished until its file is in relay/done. (C) Before stopping, or when the context gets long, write STOPPED AT <step> in the night log. "
                  "(D) At the start of a session read the last 20 night-log lines and relay/running first, and finish what is there before anything new. "
                  "A kit version is never typed: in the kit folder run python tools/bump_version.py --task T-NNN --roadmap <path to ROADMAP.md> (1.RELEASE.TASK).")
OC_PROMPT += FREE_MODE_RULE
# A headless run is ONE turn: without the loop suffix it did one package and ended, leaving the rest of the queue waiting (analysis T-228, 2026-11-25).
LOOP_SUFFIX = ("\n\nWhen this package is finished and its result is written, run `python Claude/hooks/relay_plan.py --worker cod`; "
               "if it names a next package (run_now), take it from Claude/relay/inbox and do it too. Keep going until it says nothing is left for Cod. "
               "Never ask the owner; write a DECISION line when unclear. "
               "Every commit subject starts with its T-NNN or pkg-NNN." + FREE_MODE_RULE)
# T-860: the worker is a sub-orchestrator. Paid sessions only: a sub-agent of a free session could ask for a paid model.
ORCHESTRATE_RULE = ("\n\nORCHESTRATE (you decide, package by package): before you start, judge whether sub-agents (Agent tool) "
                    "would finish it sooner. Use them for independent read-only work: searching several parts of the code, running "
                    "different test files, reviewing. At most {max} at once. Only one agent writes files; never git worktrees or "
                    "branches; never two agents on the same file. Never start a sub-agent on a model dearer than yours. Do a small "
                    "task alone. Write one line in the result file: SUBAGENTS: <how many> - <why>.")
DEFAULT_RUN_CMD = "claude -p {do}{loop} --permission-mode acceptEdits {model}"   # T-218: {model} becomes --model when routing picked one
DEFAULT_FREE_CMD = "opencode run {do}{loop} {model}"   # T-213: free route; T-218: with the selected free model when known
LIMIT_RE = re.compile(r"usage limit reached|rate[ _-]?limit(?:ed| reached| exceeded)?|limit (?:will )?reset|you.ve hit your (?:usage )?limit|out of extra usage|429 too many", re.I)
LIMIT_FALLBACK_MIN = 30   # DECISION: a limit message with no readable reset time holds paid starts for this long
OC_FROZEN_MIN = 20
OC_STALE_HB_MIN = 10          # T-270: OpenCode heartbeat older than this with startable work and no live pid may be restarted
OC_ABANDON_MIN = 45          # OpenCode's heartbeat untouched this long with a package of its own in running/
OC_FAIL_LIMIT = 2
OC_BRIEF_LINES = 20
DECISIONS_FILE = "watchdog-decisions.jsonl"
DECISIONS_MAX_BYTES = 2 * 1024 * 1024


def budget_gate(lab, now):
    """T-213: ask the budget governor whether a PAID run may start. Returns (mode, reason, resets_at_epoch_or_None, detail).
    mode 'plan' = go on as before; 'free' = block_pct/throttle reached, release budget used up, or a limit hit with a reset still ahead.
    A governor that cannot be imported or fails never blocks (old behaviour kept)."""
    if not budget_governor or not budget_read:
        return "plan", "no governor", None, ""
    try:
        project = os.path.dirname(os.path.abspath(lab))
        state = budget_read.read_budget_and_limit(project)
        # T-698: model_route is the ONLY caller of the governor decision (test_model_route "no other tool calls the governor decision");
        # model_route.governor() also turns a limit that is still "waiting" into "hit" and reads resets_at, exactly as this code did.
        if model_route is not None and hasattr(model_route, "governor"):
            mode, reason, resets, detail = model_route.governor(state, project, now)
        else:
            return "plan", "no governor", None, ""
        if not isinstance(resets, (int, float)):
            resets = None
        return mode, reason, resets, detail
    except Exception as e:
        return "plan", "governor error %s" % str(e)[:60], None, ""


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import reconcile  # noqa: E402  (T-839)
except ImportError:
    reconcile = None


def now_str(t=None):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() if t is None else t))


def list_pkgs(d):
    try:
        return sorted(n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n)) and n.lower().endswith(".md") and not n.startswith("."))
    except OSError:
        return []


def result_for(lab, name):
    outbox = os.path.join(lab, "relay", "outbox")
    pid = os.path.splitext(name)[0]
    try:
        matches = sorted(n for n in os.listdir(outbox) if n.endswith(".result.md") and n.startswith(pid))
    except OSError:
        return ""
    for n in matches:
        text = read_text(os.path.join(outbox, n))
        if text.strip():
            return os.path.join(outbox, n)
    return ""


def close_finished(lab):
    running = os.path.join(lab, "relay", "running")
    done = os.path.join(lab, "relay", "done")
    closed = []
    for name in list_pkgs(running):
        if relay_lease:
            # T-808: result AND a commit naming the package -> close it, never restart it; result only -> hold it (one night-log
            # line, no worker started for it); no result -> untouched, restarted as before.
            # T-839: with no result yet, commits are only evidence once the worker stopped (dead or frozen lease)
            if not relay_lease.result_file(lab, name) and relay_lease.is_alive(relay_lease.read_lease(lab, name), time.time()):
                continue
            fin = relay_lease.finish_state(lab, name)
            if fin == "closed":
                relay_lease.close_package(lab, name)
                closed.append(os.path.splitext(name)[0])
            elif fin == "held":
                relay_lease.hold_package(lab, name)
            continue
        if result_for(lab, name):
            os.makedirs(done, exist_ok=True)
            os.replace(os.path.join(running, name), os.path.join(done, name))
            closed.append(os.path.splitext(name)[0])
    return closed


def clean_problems(lab, now):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    days = problems_summary.RETENTION_DAYS
    try:
        import kit_config
        days = max(1, int(kit_config.get("console.problems_retention_days", os.path.dirname(os.path.abspath(lab)), days)))
    except Exception:
        pass
    try:
        n = problems_summary.clean_lab(lab, repo=repo if os.path.exists(os.path.join(repo, ".git")) else None, now=now, retention_days=days)
        if n:
            append(os.path.join(lab, "logs", "watchdog.log"), "%s | problems: %d solved or old line(s) removed" % (now_str(now), n))
    except (OSError, ValueError) as e:
        append(os.path.join(lab, "logs", "watchdog.log"), "%s | problems cleaning failed: %s" % (now_str(now), e))


def pkg_worker(path):
    """Worker named in the package header ('worker: opencode'); packages without the field belong to Cod."""
    m = re.search(r"^worker:\s*(\S+)", read_text(path), re.M | re.I)
    return m.group(1).strip().lower() if m else "cod"


def cod_pkgs(folder):
    """Packages in a relay folder that Cod must handle (OpenCode packages are not the watchdog's business)."""
    return [n for n in list_pkgs(folder) if pkg_worker(os.path.join(folder, n)) == "cod"]


def other_worker_ids(lab):
    """Numbers of packages that belong to another worker (their outbox files are not Cod activity)."""
    ids = set()
    for d in ("inbox", "running", "done"):
        folder = os.path.join(lab, "relay", d)
        for n in list_pkgs(folder):
            if pkg_worker(os.path.join(folder, n)) != "cod":
                ids.add(re.match(r"\d+", n).group(0) if re.match(r"\d+", n) else n)
    return ids


def foreign_worker_ids(lab):
    """Package numbers whose activity rows belong to another worker, including outbox/later headers."""
    ids = other_worker_ids(lab)
    for d in ("outbox", "later"):
        folder = os.path.join(lab, "relay", d)
        for n in list_pkgs(folder):
            if pkg_worker(os.path.join(folder, n)) != "cod":
                m = re.match(r"\d+", n)
                ids.add(m.group(0) if m else n)
    return ids


def foreign_activity(row, foreign):
    """True when an activity row names a package of another worker; unknown packages are Cod's."""
    pkg = str(row.get("pkg") or "")
    m = re.match(r"(\d+)", pkg)
    key = m.group(1) if m else pkg
    return bool(key and key in foreign)


def cod_attributed_rows(rows, lab, foreign=None):
    """Activity rows attributable to Cod. Ignore rows without pkg and rows from OpenCode runs
    (pkg owned by another worker via relay headers, or pkg in the OpenCode registry/session)."""
    foreign = foreign_worker_ids(lab) if foreign is None else foreign
    oc_reg = {}
    try:
        st = load_state(os.path.join(lab, "logs", "watchdog-state.json"))
        oc_reg = oc_registry(lab, st) or {}
    except Exception:
        oc_reg = {}
    oc_pkg = str((oc_reg.get("cursor") or {}).get("pkg") or oc_reg.get("pkg") or "")
    oc_key = re.match(r"(\d+)", oc_pkg).group(1) if re.match(r"(\d+)", oc_pkg) else ""
    out = []
    for r in rows:
        pkg = str(r.get("pkg") or "").strip()
        if not pkg:
            continue
        if foreign_activity(r, foreign):
            continue
        m = re.match(r"(\d+)", pkg)
        key = m.group(1) if m else pkg
        if oc_key and key == oc_key:
            continue
        # rows emitted by a known OpenCode agent/session marker
        agent = str(r.get("agent") or "").lower()
        session = str(r.get("session") or "")
        if "opencode" in agent:
            continue
        if oc_reg.get("session") and session and session == str(oc_reg.get("session")):
            continue
        out.append(r)
    return out


def night_log(lab, now, name, note):
    """T-796: one line per claim in plan/NIGHT-LOG-<date>.md: HH:MM | pkg-N | step | ok | note."""
    try:
        m = re.match(r"(\d+)", os.path.basename(name))
        d = os.path.join(lab, "plan")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "NIGHT-LOG-%s.md" % time.strftime("%Y-%m-%d", time.localtime(now))), "a", encoding="utf-8", newline="\n") as f:
            f.write("%s | pkg-%s | claim | ok | %s\n" % (time.strftime("%H:%M", time.localtime(now)), m.group(1) if m else name, note))
    except OSError:
        pass


def claim_package(lab, name):
    inbox = os.path.join(lab, "relay", "inbox")
    running = os.path.join(lab, "relay", "running")
    path = os.path.join(running, name)
    os.replace(os.path.join(inbox, name), path)
    return path


def read_text(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def package_do(path):
    """The text of the 'do:' field of a package (front matter style), up to the next 'key:' line. Falls back to a pointer to the file."""
    lines = read_text(path).splitlines()
    out, on = [], False
    for ln in lines:
        m = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", ln)
        if on and m and m.group(1).lower() != "do":
            break
        if m and m.group(1).lower() == "do":
            on = True
            out.append(m.group(2))
        elif on:
            out.append(ln)
    text = "\n".join(out).strip()
    return text or "Read and carry out the relay package %s" % path


def read_activity(path):
    rows = []
    for ln in read_tail(path).splitlines()[-2000:]:
        try:
            r = json.loads(ln)
            if isinstance(r, dict):
                rows.append(r)
        except ValueError:
            pass
    return rows


def mtime(p):
    try:
        return os.path.getmtime(p)
    except OSError:
        return 0.0


def load_state(p):
    try:
        with open(p, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {}
    except (OSError, ValueError):
        return {}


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


def read_tail(p, max_bytes=LOG_MAX_BYTES):
    """The last max_bytes of a log, from a whole line on."""
    try:
        with open(p, "rb") as f:
            size = f.seek(0, os.SEEK_END)
            f.seek(max(0, size - max_bytes))
            data = f.read()
    except OSError:
        return ""
    if size > max_bytes:
        data = data[data.find(b"\n") + 1:]
    return data.decode("utf-8", "replace")


def append(path, line):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith((".log", ".jsonl")):
        trim_log(path)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(line.rstrip("\n") + "\n")


def ready_count(p):
    """Commands relay_plan would start now: parallel starts plus the one serial command."""
    if not p:
        return 0
    return len(p.get("start") or []) + (1 if p.get("run_now") else 0)


def worker_pkgs(lab, folder, worker):
    d = os.path.join(lab, "relay", folder)
    return [n for n in list_pkgs(d) if pkg_worker(os.path.join(d, n)) == worker]


def append_decision(lab, worker, inbox, running, ready, decision, reason, now):
    """One JSON line per worker and cycle; keep the newest lines and roll the file at 2 MB."""
    path = os.path.join(lab, "logs", DECISIONS_FILE)
    line = json.dumps({"ts": int(now), "worker": worker, "inbox_count": int(inbox), "running_count": int(running),
                       "ready_count": int(ready), "decision": decision, "reason": reason[:300]},
                      ensure_ascii=False, separators=(",", ":")) + "\n"
    data = line.encode("utf-8")
    try:
        size = os.path.getsize(path)
    except OSError:
        size = 0
    if size + len(data) > DECISIONS_MAX_BYTES and os.path.isfile(path):
        with open(path, "rb") as f:
            old = f.readlines()
        kept, total = [], len(data)
        for ln in reversed(old):
            if total + len(ln) > DECISIONS_MAX_BYTES:
                break
            kept.append(ln)
            total += len(ln)
        kept.reverse()
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            for ln in kept:
                f.write(ln)
        os.replace(tmp, path)
    append(path, line)


def last_committed(lab):
    for ln in reversed(read_text(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")).splitlines()):
        if "COMMITTED" in ln:
            return " ".join(ln.split())[:200]
    return "none"


def subagent_limit(project):
    """Sub-agents a paid worker may start: 0 = switched off, else 1-5 (Configuration page: pipeline.subagents, max_subagents)."""
    if os.environ.get("UEFN_NO_SUBAGENTS") == "1":
        return 0
    try:
        import kit_config
        if kit_config.get("pipeline.subagents", project, True) is False:
            return 0
        return max(1, min(5, int(kit_config.get("pipeline.max_subagents", project, 5))))
    except Exception:
        return 5   # no readable settings: the defaults


def package_model(pkg_path):
    """Value of the `model:` header line of a package (a plan model such as haiku); "" = none or not a plain name."""
    try:
        with open(pkg_path, encoding="utf-8-sig") as f:
            for line in f.read().splitlines()[:20]:
                key, sep, value = line.partition(":")
                if sep and key.strip().lower() == "model":
                    value = value.strip().lower()
                    return value if re.fullmatch(r"[a-z0-9][a-z0-9.-]*", value) else ""
    except OSError:
        pass
    return ""


def start_run(cmd_template, pkg_path, cwd, log_path=None, label="", log_dir=None, model=None, env=None):
    pid = os.path.splitext(os.path.basename(pkg_path))[0]
    do = package_do(pkg_path)
    argv = []
    first = (cmd_template.strip().strip('"').split() or [""])[0] if not cmd_template.strip().startswith('"') else cmd_template.strip().split('"')[1]
    if model and os.path.basename(first).lower().startswith("claude") and not str(model).startswith("dream:"):
        model = "dream:" + str(model)   # T-796: the router pins a free model with --model dream:<provider>/<model>
    elif not model and os.path.basename(first).lower().startswith("claude"):
        model = package_model(pkg_path) or model   # a paid package may name its plan model: `model: haiku`
    # T-318 (pkg-518): shlex.split on Windows with posix=True treats backslashes as
    # shell escapes, destroying paths like C:\Foo\bar.exe. On nt use posix=False so
    # quotes still split but backslashes survive.
    for tok in shlex.split(cmd_template, posix=(os.name != "nt")):
        if tok.startswith('"') and tok.endswith('"'):
            tok = tok[1:-1]
        if tok == "{model}":
            if model:   # T-218: only a command that asks for {model} receives --model (fake/legacy commands stay unchanged)
                argv.extend(["--model", model])
        elif "{model}" in tok:
            argv.append(tok.replace("{model}", model or ""))
        else:
            argv.append(tok)
    loop = LOOP_SUFFIX
    # T-860: only a paid Claude worker may split its work; OpenCode is the free lane, with or without a model name
    free_lane = os.path.basename(first).lower().startswith("opencode") or str(model or "").startswith("dream:")
    limit = 0 if free_lane else subagent_limit(cwd)
    if limit:
        loop += ORCHESTRATE_RULE.replace("{max}", str(limit))
    argv = [tok.replace("{do}", do).replace("{loop}", loop).replace("{id}", pid).replace("{file}", pkg_path) for tok in argv]
    kw = {"cwd": cwd, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if env is not None:
        kw["env"] = env
    out = None
    if log_dir:   # a run that dies at once must leave its output somewhere (T-215 keep this side)
        try:
            os.makedirs(log_dir, exist_ok=True)
            lf = open(os.path.join(log_dir, "cod-run.log"), "ab", buffering=0)
            lf.write(("\n[%s] START %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), pid)).encode("utf-8"))
            kw["stdout"] = lf
            kw["stderr"] = subprocess.STDOUT
            out = lf
        except OSError:
            out = None
    if log_path:   # T-213: keep the run output so a usage-limit message can be seen (scan_cod_limit)
        try:
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            trim_log(log_path)
            out = open(log_path, "a", encoding="utf-8", errors="replace")
            out.write("\n--- %s %s %s ---\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), pid, label))
            out.flush()
            kw["stdout"], kw["stderr"] = out, subprocess.STDOUT
        except OSError:
            out = None
    if os.name == "nt":
        kw["creationflags"] = 0x08000000 | 0x00000200  # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP (DETACHED_PROCESS made every child console visible)
    else:
        kw["start_new_session"] = True
    try:
        proc = subprocess.Popen(argv, **kw)
    finally:
        if out:
            out.close()
    start_run.last_pid = proc.pid
    return pid


def plan_for(lab, worker):
    """relay_plan's verdict for one worker (the same blocked() rules the worker itself obeys), or None when it cannot be read."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
        import relay_plan
        return relay_plan.start_decision_lab(lab, worker=worker, quiet_min=10)
    except Exception:
        return None


def start_decision(lab, worker, now=None, max_parallel=None):
    """C1: the single 'may run now' decider. Returns the package to start or None with reason.

    T-318 (pkg-518): relay_plan.start_decision_lab() takes the LAB directory and joins 'relay'
    itself; passing lab/relay made it look in lab/relay/relay/inbox and always returned
    action='none'. It also returns {"action", "name", "reason"} - not run_now/blocked_reason -
    so the callers read the right keys now.
    """
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
        import relay_plan
        # T-616: max_parallel=None would raise TypeError (int >= None) in relay_plan.start_decision_lab
        # and get swallowed by the except below, silently returning action="none". Only forward it
        # when it is actually set so relay_plan's own default (5) applies.
        if max_parallel is None:
            return relay_plan.start_decision_lab(lab, worker=worker, now=now)
        return relay_plan.start_decision_lab(lab, worker=worker, now=now, max_parallel=max_parallel)
    except Exception:
        return {"action": "none", "name": None, "reason": "error", "active": []}


def why_nothing_starts(p):
    """One short line: what relay_plan says about a worker that has packages but nothing to start."""
    if not p:
        return "relay_plan unreadable"
    bits = (p.get("waiting") or [])[:3] + ["active: %s" % ", ".join(os.path.splitext(n)[0] for n in p.get("active", [])[:3])] * bool(p.get("active"))
    return "; ".join(bits)[:300] or "no reason given"


def note_no_start(lab, now, st, who, reason):
    """Log WHY nothing was started (once per 30 min per worker in PROBLEMS-FROM-COD.md) so 'busy' is never a silent state."""
    if problems_summary and not problems_summary.stuck_forever(lab, who, now):
        return   # T-852: waiting for its turn (something runs or can still start) is not a problem
    key = "nostart_" + who
    if now - float(st.get(key, 0) or 0) < 1800:
        return
    st[key] = now
    append(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"),
           "%s | watchdog | %s has packages in inbox but relay_plan starts nothing: %s | none, watchdog only reports | "
           "finish the package named in the reason or lift its after:" % (now_str(now), who, reason))
def provider_label(cmd_template, tier, model=None):
    """'tier:tool/model' of a run command, for the log (model is 'default' when the command does not name one)."""
    try:
        toks = [t.strip('"') for t in shlex.split(cmd_template, posix=(os.name != "nt"))]
    except ValueError:
        toks = (cmd_template or "").split()
    tool = os.path.splitext(os.path.basename(toks[0]))[0] if toks else "?"
    if model:
        return "%s:%s" % (tier, model) if "/" in model else "%s:%s/%s" % (tier, tool, model)
    model = "default"
    for i, t in enumerate(toks):
        if t == "--model" and i + 1 < len(toks):
            model = toks[i + 1]
        elif t.startswith("--model="):
            model = t.split("=", 1)[1]
    return "%s:%s/%s" % (tier, tool, model)


def scan_cod_limit(lab, now, st):
    """T-213: look at the output a Cod run wrote since the last look; when it holds a usage-limit message, write
    relay/outbox/LIMIT.json (state hit, kind limit, hit_at, resets_at) so the governor holds paid starts until the reset.
    Returns a log fragment or ''."""
    path = os.path.join(lab, "logs", "cod-run.log")
    try:
        size = os.path.getsize(path)
    except OSError:
        return ""
    off = int(st.get("run_log_off", 0) or 0)
    if off > size:
        off = 0
    if size == off:
        return ""
    try:
        with open(path, "rb") as f:
            f.seek(off)
            text = f.read().decode("utf-8", "replace")
    except OSError:
        return ""
    st["run_log_off"] = size
    if not LIMIT_RE.search(text):
        return ""
    reset = None
    if limit_resume:
        try:
            reset = limit_resume.parse_reset_text(text[-4000:], now)
        except Exception:
            reset = None
    guessed = reset is None
    if guessed:
        reset = now + LIMIT_FALLBACK_MIN * 60
    lp = os.path.join(lab, "relay", "outbox", "LIMIT.json")
    try:
        with open(lp, encoding="utf-8") as f:
            prev = json.load(f)
        if prev.get("state") == "hit" and isinstance(prev.get("resets_at"), (int, float)) and prev["resets_at"] > now:
            return ""   # a limit is already recorded
    except (OSError, ValueError, AttributeError):
        pass
    rec = {"state": "hit", "kind": "limit", "hit_at": now, "hit_at_text": now_str(now), "resets_at": reset,
           "resets_at_text": now_str(reset) + (" (guessed)" if guessed else ""), "source": "watchdog run log"}
    try:
        os.makedirs(os.path.dirname(lp), exist_ok=True)
        tmp = lp + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, indent=2)
            f.write("\n")
        os.replace(tmp, lp)
    except OSError as e:
        return "limit seen but LIMIT.json FAILED: %s" % str(e)[:80]
    return "limit message in Cod run: LIMIT.json written, resets %s" % rec["resets_at_text"]


def requeue_abandoned(lab, now, st, rows, quiet_min, dry_run=False):
    """C3: every running→inbox/later/abandoned move goes through relay_lease._requeue.
    The watchdog is a thin caller; relay_lease owns the move and the attempt count.
    C3 (pkg-494): track requeues per package; after MAX_REQUEUES times, stop requeueing and log 'gave up'."""
    out = []
    relay = os.path.join(lab, "relay")
    if relay_lease:
        # T-234: the lease (a cursor that must move) decides; a package with no lease has no owner
        out += relay_lease.expire_leases(lab, now, dry_run)
        out += relay_lease.requeue_orphans(lab, now, st.setdefault("seen_running", {}), dry_run)

        # C3: Cod idle packages - delegate to relay_lease._requeue (it handles attempt tracking)
        cod_quiet_stop = bool(rows) and rows[-1].get("event") in ("Stop", "SubagentStop") and quiet_min >= ABANDON_MIN
        rq = st.setdefault("requeues", {})
        gave_up = st.setdefault("gave_up", {})
        if cod_quiet_stop:
            for name in cod_pkgs(os.path.join(relay, "running")):
                if relay_lease.is_alive(relay_lease.read_lease(lab, name), now):
                    continue
                if not os.path.isfile(os.path.join(relay, "outbox", os.path.splitext(name)[0] + ".result.md")):
                    n = int(rq.get(name, 0))
                    if n >= MAX_REQUEUES:
                        if not gave_up.get(name):
                            gave_up[name] = now
                            out.append("gave up requeueing %s (%d times)" % (os.path.splitext(name)[0], n))
                        continue
                    if not dry_run:
                        out.append(relay_lease._requeue(lab, name, relay_lease.read_lease(lab, name), now, "Cod idle %d min" % int(quiet_min)))
                    else:
                        out.append("would requeue %s (Cod idle %d min)" % (os.path.splitext(name)[0], int(quiet_min)))
                    if not dry_run:
                        rq[name] = n + 1

        # C2 + C3: OpenCode silent packages - the oc-wake lease cursor decides (not the heartbeat
        # file), and relay_lease._requeue does the move.
        hb = mtime(os.path.join(relay, "outbox", "HEARTBEAT-opencode.md"))
        if hb and (now - hb) / 60.0 >= OC_ABANDON_MIN:
            for name in list_pkgs(os.path.join(relay, "running")):
                if pkg_worker(os.path.join(relay, "running", name)) == "opencode" and not os.path.isfile(os.path.join(relay, "outbox", os.path.splitext(name)[0] + ".result.md")):
                    n = int(rq.get(name, 0))
                    if n >= MAX_REQUEUES:
                        if not gave_up.get(name):
                            gave_up[name] = now
                            out.append("gave up requeueing %s (%d times)" % (os.path.splitext(name)[0], n))
                        continue
                    if not dry_run:
                        out.append(relay_lease._requeue(lab, name, relay_lease.read_lease(lab, name), now, "OpenCode silent %d min" % int((now - hb) / 60)))
                    else:
                        out.append("would requeue %s (OpenCode silent %d min)" % (os.path.splitext(name)[0], int((now - hb) / 60)))
                    if not dry_run:
                        rq[name] = n + 1
        oc_fresh, oc_why = oc_cursor_fresh(lab, now)
        if not oc_fresh:
            for name in list_pkgs(os.path.join(relay, "running")):
                if pkg_worker(os.path.join(relay, "running", name)) == "opencode" and not os.path.isfile(os.path.join(relay, "outbox", os.path.splitext(name)[0] + ".result.md")):
                    n = int(rq.get(name, 0))
                    if n >= MAX_REQUEUES:
                        if not gave_up.get(name):
                            gave_up[name] = now
                            out.append("gave up requeueing %s (%d times)" % (os.path.splitext(name)[0], n))
                        continue
                    if not dry_run:
                        out.append(relay_lease._requeue(lab, name, relay_lease.read_lease(lab, name), now, "OpenCode %s" % oc_why))
                    else:
                        out.append("would requeue %s (OpenCode %s)" % (os.path.splitext(name)[0], oc_why))
                    if not dry_run:
                        rq[name] = n + 1
    return out


def read_worker_states(lab):
    """Worker states from relay/outbox/WORKERS.md (`opencode: down` means its lane may be taken over)."""
    states = {}
    for ln in read_text(os.path.join(lab, "relay", "outbox", "WORKERS.md")).splitlines():
        m = re.match(r"^\s*([a-z_]+)\s*:\s*(up|down)\s*$", ln, re.I)
        if m:
            states[m.group(1).lower()] = m.group(2).lower()
    return states


def set_worker_state(lab, worker, state):
    path = os.path.join(lab, "relay", "outbox", "WORKERS.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = read_text(path).splitlines()
    for i, ln in enumerate(lines):
        if ln.strip().lower().startswith(worker.lower() + ":"):
            lines[i] = "%s: %s" % (worker, state)
            break
    else:
        lines.append("%s: %s" % (worker, state))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


def oc_cursor_fresh(lab, now):
    """T-696: is the oc-wake lease cursor younger than OC_FROZEN_MIN? (relay_lease.oc_wake_fresh(lab, now) without `st`
    always answers fresh, so it cannot be used for this.) (fresh, reason)."""
    lease = relay_lease.read_lease(lab, "oc-wake") if relay_lease else None
    if not lease:
        return True, "no oc-wake lease"   # nothing woke OpenCode, so there is no cursor to call frozen (a manual worker is left alone)
    moved = float((lease.get("cursor") or {}).get("moved_at", lease.get("claimed_at", lease.get("started_at", 0))) or 0)
    age = max(0.0, (now - moved) / 60.0)
    return age <= OC_FROZEN_MIN, "oc-wake cursor %.1f min old" % age


def oc_registry(lab, st):
    """Who owns the current OpenCode wake: {worker, pid, session, log, cursor:{moved_at}}."""
    reg = st.get("oc_wake") or {}
    if not reg and relay_lease:
        reg = relay_lease.read_lease(lab, "oc-wake")
    return reg if str(reg.get("worker", "opencode")).lower() == "opencode" else {}


def save_oc_registry(lab, st, reg):
    st["oc_wake"] = reg
    if relay_lease:
        relay_lease._write_json(relay_lease.lease_path(lab, "oc-wake"), reg)


def pid_is_alive(pid):
    return bool(relay_lease and relay_lease.pid_alive(pid))


def kill_owned_pid(pid, alive=None, killer=None):
    """Terminate ONLY the pid recorded by our own wake; never a UEFN editor or a guessed process."""
    if not isinstance(pid, int) or pid <= 0 or pid in (os.getpid(), os.getppid()):
        return False
    if (alive or pid_is_alive)(pid) is False:
        return False
    try:
        if killer:
            killer(pid)
        else:
            os.kill(pid, signal.SIGTERM)
        return True
    except Exception:
        return False


def log_brief(path, lines=OC_BRIEF_LINES):
    tail = read_text(path).splitlines()[-lines:]
    return "\n".join(tail)


def wake_failed(lab, st, now, why):
    """One failure is retried; the second marks OpenCode down, alerts once, and frees its parallel lane for Cod."""
    st["oc_fail_streak"] = int(st.get("oc_fail_streak", 0) or 0) + 1
    if st["oc_fail_streak"] < OC_FAIL_LIMIT:
        return "opencode wake failed (%s), retry allowed" % why[:80]
    set_worker_state(lab, "opencode", "down")
    if now - float(st.get("oc_down_alert", 0) or 0) > 3600:
        st["oc_down_alert"] = now
        append(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"),
               "%s | watchdog | opencode wake failed twice (%s): marked down; Cod may take its parallel packages | "
               "none, watchdog only reports | restart OpenCode and clear opencode: down in relay/outbox/WORKERS.md" % (now_str(now), why[:120]))
    return "opencode DOWN after %d wake failures (%s)" % (OC_FAIL_LIMIT, why[:80])


def requeue_oc_running(lab, now, reason):
    """Requeue the OpenCode packages still in running/ so the fresh wake can pick one up."""
    out = []
    for name in list_pkgs(os.path.join(lab, "relay", "running")):
        path = os.path.join(lab, "relay", "running", name)
        if pkg_worker(path) != "opencode" or os.path.isfile(os.path.join(lab, "relay", "outbox", os.path.splitext(name)[0] + ".result.md")):
            continue
        if relay_lease:
            out.append(relay_lease._requeue(lab, name, relay_lease.read_lease(lab, name), now, reason))
        else:
            os.replace(path, os.path.join(lab, "relay", "inbox", name))
            out.append("requeued %s (%s)" % (os.path.splitext(name)[0], reason))
    return out


def beat_opencode(lab, storage=None):
    """While OpenCode has a package in relay/running, write one worker_heartbeat (provider, model, tokens read from OpenCode's own
    storage) into plan/telemetry/events.jsonl, so the Architecture page shows the model in use in real time. '' when nothing to do."""
    running = [n for n in list_pkgs(os.path.join(lab, "relay", "running")) if pkg_worker(os.path.join(lab, "relay", "running", n)) == "opencode"]
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import opencode_telemetry as ot
        if not running and time.time() - ot.collect(storage).get("last_ts", 0) > 900:   # no package of its own and no message for 15 min: nothing to report
            return ""
        row = ot.beat(os.path.splitext(running[0])[0] if running else "(session)", storage, os.path.join(lab, "plan", "telemetry", "events.jsonl"), source="watchdog")
        return "heartbeat opencode %s/%s" % (row.get("provider"), row.get("model"))
    except Exception as e:
        return "heartbeat opencode FAILED: %s" % str(e)[:80]


def wake_opencode(lab, now, st, oc_cmd, idle_min, dry_run, alive=None, killer=None, health_path=None, tiers_path=None, assign_path=None):
    """Wake OpenCode, and replace only our OWN frozen wake. A live pid with a moving cursor is never woken twice.

    T-236: the wake records pid/session/log in its lease and in watchdog-state.json. When the cursor has not
    moved for 20 min the pid is killed (never a UEFN editor), its package requeued, and a fresh run starts with
    the last 20 log lines. Two failures mark the worker down; relay_plan then gives its parallel packages to Cod."""
    if not oc_cmd:
        return ""
    inbox = [n for n in list_pkgs(os.path.join(lab, "relay", "inbox")) if pkg_worker(os.path.join(lab, "relay", "inbox", n)) == "opencode"]
    if not inbox:
        return ""
    brief, replaced = "", ""
    frozen_min = 0
    reg = oc_registry(lab, st)
    if reg:
        # C2: OpenCode freshness from the oc-wake lease cursor (HEAD) + pkg-486's oc_wake_fresh fallback
        moved = float((reg.get("cursor") or {}).get("moved_at", reg.get("started_at", 0)) or 0)
        frozen_min = (now - moved) / 60.0
        live = bool(reg.get("pid")) and bool((alive or pid_is_alive)(reg["pid"]))
        if live and frozen_min < OC_FROZEN_MIN:
            return ""
        # pkg-486: also check relay_lease.oc_wake_fresh if available
        # T-696: relay_lease.oc_wake_fresh() without `st` answers (True, "no st provided") for every call, which made a
        # dead wake with a stale cursor look fresh and kept OpenCode asleep. The same cursor test is done here
        # on the registry that was just read (cursor age < OC_FROZEN_MIN = fresh); no second lease read, no signature dependency.
        why = "cursor age"
        if frozen_min < OC_FROZEN_MIN:
            return ""
        if frozen_min >= OC_FROZEN_MIN:
            if dry_run:
                return "would replace frozen opencode pid %s (cursor %d min old, %s)" % (reg.get("pid"), int(frozen_min), why)
            brief = log_brief(reg.get("log", ""))
            if live and not kill_owned_pid(reg["pid"], alive=alive, killer=killer):
                return "opencode frozen pid %s could not be killed" % reg.get("pid")
            save_oc_registry(lab, st, {})
            parts = requeue_oc_running(lab, now, "frozen wake replaced")
            replaced = "; ".join(parts)
            inbox = [n for n in list_pkgs(os.path.join(lab, "relay", "inbox")) if pkg_worker(os.path.join(lab, "relay", "inbox", n)) == "opencode"]
            if not inbox:
                return "replaced frozen opencode wake pid %s; no package left to restart" % reg.get("pid")
    moved = float((reg.get("cursor") or {}).get("moved_at", reg.get("started_at", 0)) or 0) if reg else 0.0
    age = (now - moved) / 60.0 if moved else 9999.0
    # C2: OpenCode freshness comes only from the oc-wake lease cursor, renewed by the activity hook.
    # HEARTBEAT-opencode.md is for the console; it never restarts a live worker.
    if not brief:
        if age < OC_STALE_HB_MIN:
            return ""
        # pkg-486: additional recent-start guard
        if (now - float(st.get("oc_last_start", 0) or 0)) < OC_STALE_HB_MIN * 60:
            return ""
    # C1: start_decision() is the single 'may run now' decider - the watchdog executes what it says.
    dec = start_decision(lab, "opencode", now=now)
    if dec is None or dec.get("action") != "start":
        # T-696 + T-697: the verdict is obeyed; the reason comes from the plan, and the no-start note is kept.
        why = why_nothing_starts(plan_for(lab, "opencode"))
        if why in ("relay_plan unreadable", "no reason given"):
            why = (dec or {}).get("blocked_reason") or (dec or {}).get("reason") or "relay_plan holds"
        if not dry_run:
            note_no_start(lab, now, st, "opencode", why)
        return "no opencode wake: relay_plan starts nothing (%s)" % why
    prompt = OC_PROMPT + ("\n\nLast %d lines of the replaced run:\n%s" % (OC_BRIEF_LINES, brief) if brief else "")
    if dry_run:
        # T-318 (pkg-518): shlex.split on Windows with posix=True treats backslashes as
        # shell escapes, destroying paths like C:\Foo\bar.exe. Use posix=False on nt.
        argv = [tok.replace("{do}", prompt) for tok in shlex.split(oc_cmd, posix=(os.name != "nt"))]
        prefix = "would replace frozen opencode and wake" if brief else "would wake"
        return "%s opencode (%d waiting, wake cursor %d min old)" % (prefix, len(inbox), min(int(age), 9999))
    hp = health_path or os.path.join(lab, "logs", "model-health.json")
    if hp and not os.path.isfile(hp):
        hp = None
    ap = assign_path or os.path.join(lab, "logs", "router-assignments.json")
    if model_route:
        route = model_route.current_route(lab, "opencode", os.path.join(lab, "relay", "inbox", inbox[0]), now=now,
                                          health_path=hp, tiers_path=tiers_path, assign_path=ap,
                                          run_cmd=oc_cmd, free_cmd=oc_cmd)
    else:
        route = {"cli": oc_cmd, "cli_model": "", "provider": "opencode", "model": "", "reason": "model decision unavailable",
                 "source": "model_route", "stale": True}
    cli = route.get("cli") or ""
    if not cli:
        return "no opencode wake: model decision unavailable route.source=%s route.reason=%s" % (
            route.get("source") or "model_route", route.get("reason") or "")
    cli_model = route.get("cli_model") or ""
    if cli_model and "{model}" not in cli and route.get("provider") != "plan":
        cli = cli + " {model}"
    argv = []
    for tok in shlex.split(cli, posix=(os.name != "nt")):
        # T-318 (pkg-518): strip surrounding quotes so paths with spaces survive on Windows
        if tok.startswith('"') and tok.endswith('"'):
            tok = tok[1:-1]
        if tok == "{model}":
            if cli_model:
                argv.extend(["--model", cli_model])
        else:
            argv.append(tok.replace("{do}", prompt))
    try:
        os.makedirs(os.path.join(lab, "logs"), exist_ok=True)
        log_path = os.path.join(lab, "logs", "opencode-run.log")
        trim_log(log_path)
        out = open(log_path, "a", encoding="utf-8", errors="replace")   # no console window: output goes here
        out.write("\n--- %s wake ---\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        if brief:
            out.write(brief + "\n")
        out.flush()
        # T-616: claim the lease FIRST (pid 0) so the child gets the real token; the pid is written after the start
        child_env = None
        if relay_lease and inbox:
            lease = relay_lease.claim(lab, inbox[0], "opencode", pid=0, now=now)
            child_env = os.environ.copy()
            child_env["UEFN_RUN_TOKEN"] = lease.get("token", "")
            child_env["CLAUDE_SESSION_ID"] = lease.get("session", "")
            pkg_id = os.path.splitext(os.path.basename(inbox[0]))[0]
            child_env["UEFN_PACKAGE_ID"] = pkg_id
            child_env["COD_PACKAGE_ID"] = pkg_id
            child_env["CLAUDE_PACKAGE_ID"] = pkg_id
        kw = {"cwd": os.path.dirname(os.path.abspath(lab)), "stdin": subprocess.DEVNULL, "stdout": out, "stderr": subprocess.STDOUT,
              "env": child_env or os.environ}
        if os.name == "nt":
            kw["creationflags"] = 0x08000000 | 0x00000200   # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        else:
            kw["start_new_session"] = True
        proc = subprocess.Popen(argv, **kw)
        # T-616: write the real pid into the lease after successful start
        if relay_lease and inbox:
            lease_path = relay_lease.lease_path(lab, inbox[0])
            lease = relay_lease.read_lease(lab, inbox[0])
            if lease:
                lease["pid"] = proc.pid
                relay_lease._write_json(lease_path, lease)
        # Close the parent's handle to the log file (the child inherited it).
        # Keeping it open locks the file on Windows and breaks temp-dir cleanup in tests.
        try:
            out.close()
        except Exception:
            pass
    except Exception as e:
        return wake_failed(lab, st, now, "spawn: %s" % str(e)[:90])
    session = uuid.uuid4().hex[:12]
    save_oc_registry(lab, st, {"worker": "opencode", "pid": proc.pid, "session": session,
                               "log": log_path, "started_at": now, "attempt": int(st.get("oc_fail_streak", 0) or 0) + 1,
                               "cursor": {"calls": 0, "commit": "", "moved_at": now}})
    st["oc_last_start"] = now
    st["oc_fail_streak"] = 0
    set_worker_state(lab, "opencode", "up")
    prefix = "replaced frozen wake and woke" if brief else "woke"
    route_source = route.get("source") or "model_route"
    route_reason = str(route.get("reason") or "").replace("|", "/").replace("\n", " ")
    route_provider = route.get("provider") or "opencode"
    route_model = route.get("model") or ""
    route_label = "free:%s" % (route_model if "/" in route_model else
                               ("%s/%s" % (route_provider, route_model) if route_model else route_provider))
    result = "%s opencode (%d waiting, frozen cursor %d min old) pid=%s session=%s log=%s provider=%s route.source=%s route.reason=%s" % (
        prefix, len(inbox), int(frozen_min) if frozen_min else 0, proc.pid, session, log_path, route_label, route_source, route_reason)
    return result + ("; " + replaced if replaced else "")


def claimable(lab, inbox, p):
    """Inbox names the watchdog may claim: those relay_plan does not hold back for a BLOCKING reason (unmet after:, owner approval,
    lab permission). Slot and serial limits stay the watchdog's own (it starts a parallel run when one is slow). Without a readable
    plan: every inbox name (the old rule)."""
    if p is None:
        return list(inbox)
    held = {w.split(":", 1)[0] for w in (p.get("waiting") or []) if re.search(r"after \d|waits for the owner|lab permission", w)}
    return [n for n in inbox if n not in held]


def run(lab, run_cmd=DEFAULT_RUN_CMD, idle_min=10, dry_run=False, now=None, stall_min=60, max_parallel=5, oc_cmd=DEFAULT_OC_CMD, oc_storage=None, free_cmd=DEFAULT_FREE_CMD,
        health_path=None, tiers_path=None, assign_path=None):
    now = time.time() if now is None else now
    wres = None
    free_from_worker = free_cmd == DEFAULT_FREE_CMD  # T-804: False when --free-cmd was given: the worker is then not looked up on PATH
    if worker_resolve:
        # T-796: the defaults are built from the program that was found; a command given on the command line is never touched
        try:
            wres = worker_resolve.resolve(lab)
            if free_cmd == DEFAULT_FREE_CMD:
                free_cmd = worker_resolve.cod_cmd(wres)
            if run_cmd == DEFAULT_RUN_CMD:
                run_cmd = worker_resolve.cod_cmd(wres)
            if not dry_run:
                worker_resolve.report(lab, wres, now)
        except Exception:
            wres = None
    closed = [] if dry_run else close_finished(lab)
    if not dry_run and reconcile and relay_lease:   # T-839: close what is done in inbox/, queue the missing gate packages
        try:
            reconcile.reconcile(lab, now)
        except (OSError, ValueError) as e:
            append(os.path.join(lab, "logs", "reconcile.log"), "%s reconcile failed: %s" % (now_str(now), e))
    if not dry_run and problems_summary:   # T-852: solved and old problem lines go away without anybody pressing anything
        clean_problems(lab, now)
    inbox = cod_pkgs(os.path.join(lab, "relay", "inbox"))
    running = cod_pkgs(os.path.join(lab, "relay", "running"))
    act_path = os.path.join(lab, "logs", "cod-activity.jsonl")
    fb_path = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
    log_path = os.path.join(lab, "logs", "watchdog.log")
    state_path = os.path.join(lab, "logs", "watchdog-state.json")
    st = load_state(state_path)
    foreign = foreign_worker_ids(lab)
    rows = read_activity(act_path)
    cod_rows = cod_attributed_rows(rows, lab, foreign)
    # T-270: a row without pkg cannot be attributed to Cod and never counts as Cod activity or as a block.
    # Cod also answers in relay/outbox with NNN-feedback.md, NNN-*.blocked.md, NNN-*.analysis.md:
    # any such file (not the OpenCode heartbeat) counts as Cod activity.
    ob = os.path.join(lab, "relay", "outbox")
    ob_acts = [mtime(os.path.join(ob, n)) for n in (os.listdir(ob) if os.path.isdir(ob) else [])
               if n[:1].isdigit() and not n.startswith("HEARTBEAT") and re.match(r"\d+", n).group(0) not in foreign]
    # T-270: hb (agent-console-session/tokens mtime) is shared with OpenCode and must be used ONLY
    # as fallback when cod-activity.jsonl is missing or has no row in the last 24 h.
    # Otherwise last_act comes only from Cod rows and Cod's own outbox files.
    hb = [mtime(os.path.join(lab, "logs", "agent-console-session.json")), mtime(os.path.join(lab, "logs", "agent-console-tokens.json"))]
    act_exists = os.path.isfile(act_path)
    has_recent_any = act_exists and any(now - float(r.get("ts", 0) or 0) <= 86400 for r in rows)
    hb_fallback = (not act_exists) or (not has_recent_any)
    act_sources = ob_acts[-400:] + [float(r.get("ts", 0) or 0) for r in cod_rows[-1:]]
    if hb_fallback:
        act_sources += hb
    last_act = max(act_sources) if act_sources else 0.0
    quiet_min = (now - last_act) / 60.0 if last_act else 9999.0
    stall_quiet = (now - max(last_act, float(st.get("last_start", 0) or 0))) / 60.0 if last_act else 0.0
    limit_seen = "" if dry_run else scan_cod_limit(lab, now, st)
    requeued = requeue_abandoned(lab, now, st, cod_rows, quiet_min, dry_run)
    if requeued:
        inbox = cod_pkgs(os.path.join(lab, "relay", "inbox"))
        running = cod_pkgs(os.path.join(lab, "relay", "running"))
    start_before = float(st.get("last_start", 0) or 0)
    oc_start_before = float(st.get("oc_last_start", 0) or 0)
    plans = {"cod": plan_for(lab, "cod"), "opencode": plan_for(lab, "opencode")}
    snap = {"cod": (len(inbox), len(running), ready_count(plans["cod"])),
            "opencode": (len(worker_pkgs(lab, "inbox", "opencode")), len(worker_pkgs(lab, "running", "opencode")),
                         ready_count(plans["opencode"]))}
    blocks_1h = sum(1 for r in cod_rows if r.get("blocked") and now - float(r.get("ts", 0) or 0) <= 3600)
    recent_block = bool(cod_rows) and bool(cod_rows[-1].get("blocked")) and now - float(cod_rows[-1].get("ts", 0) or 0) <= idle_min * 60
    since_start = (now - float(st.get("last_start", 0) or 0)) / 60.0
    # A package that is only slow must be left alone (it may still finish). When Cod shows no activity for stall_min minutes,
    # keep it in running/ and start the NEXT package in a fresh run in parallel (at most max_parallel Cod packages at once).
    slow = bool(running) and stall_quiet >= stall_min and not recent_block
    # T-214: a free slot is enough. With a Cod package running, a ready package (relay_plan does not hold it back) and fewer than
    # max_parallel running, the next one starts without waiting for the first to go quiet; slow only decides the SLOW report line.
    plan_now = plans["cod"]
    slots = max_parallel
    if plan_now and isinstance(plan_now.get("max_parallel"), int):
        slots = plan_now["max_parallel"] if max_parallel >= 5 else min(plan_now["max_parallel"], max_parallel)   # T-796: a lowered max_parallel is a ceiling
    parallel_ok = bool(running) and bool(claimable(lab, inbox, plan_now)) and len(running) < slots and since_start >= idle_min and not recent_block
    if parallel_ok and bool(cod_rows) and cod_rows[-1].get("event") in ("Stop", "SubagentStop") and quiet_min < min(idle_min, PARK_MIN):
        parallel_ok = False   # a Stop only minutes old: the session may be about to continue (existing guard, unchanged)
    stalled = ""
    if slow:
        stalled = "SLOW %s quiet %d min, kept running" % (os.path.splitext(running[0])[0], int(stall_quiet))
        if not parallel_ok and not inbox:
            stalled += ", nothing queued"
    # The last session event is a Stop for at least idle_min minutes: Cod ended its turn and is waiting, even if its package is
    # still in running/ (no result file yet). It must not hold the queue for the whole stall time (owner 2026-11-25).
    parked = bool(cod_rows) and cod_rows[-1].get("event") in ("Stop", "SubagentStop") and quiet_min >= min(idle_min, PARK_MIN) and not recent_block and len(running) < max_parallel
    active_window = COD_INTERACTIVE_IDLE_MIN
    # T-838: an interactive session's recent tool calls are another lane and never hold the pipeline; only packages in relay/running
    # (headless runs the watchdog started, packages a session claimed with a lease) and a recent limit/block count as busy.
    if (running and not parallel_ok and not parked) or recent_block:
        cod = "blocked" if recent_block else "busy"
    else:
        cod = "idle"
    start_guard = since_start < min(idle_min, START_GUARD_MIN) and not (running and not parallel_ok and not parked)
    if not cod_rows and rows:
        idle_cause = "OpenCode_or_unattributed_activity_ignored"
    elif quiet_min >= COD_INTERACTIVE_IDLE_MIN:
        idle_cause = "Cod_idle_%dmin_no_tool_call" % int(min(quiet_min, 9999))
    else:
        idle_cause = "Cod_idle"
    decision_reason = idle_cause

    gap = min(max((now - float(st.get("last_run", now))) / 60.0, 0.0), idle_min) if st.get("last_run") else 0.0
    idle_total = int(st.get("idle_minutes", 0) or 0) + (int(round(gap)) if st.get("last_cod") == "idle" else 0)

    action = "closed " + ", ".join(closed) if closed else ""
    if requeued:
        action = (action + "; " if action else "") + "; ".join(requeued)
    if limit_seen:
        action = (action + "; " if action else "") + limit_seen
    if stalled:
        action = (action + "; " if action else "") + stalled
    dec = {"action": "none", "name": None, "reason": "not_checked", "active": []}
    checked = False
    held_reason = ""
    started_name = ""
    part = ""   # set on every branch below; a successful start sets none
    cod_started = False
    decided = True   # T-696: the first three branches decide on their own; only the `else` asks relay_plan
    if not inbox:
        decision_reason = "inbox_empty"
        part = "IDLE (inbox empty)"
        action = (action + "; " if action else "") + part
    elif cod == "busy" or cod == "blocked":
        decision_reason = "recent_block" if recent_block else "Cod_active"
        part = "none (Cod %s)" % cod
        action = (action + "; " if action else "") + part
    elif start_guard:
        decision_reason = "start_guard"
        part = "none (start guard %d min, running empty)" % max(1, int(round(idle_min - since_start)))
        action = (action + "; " if action else "") + part
        # start_guard blocks the start even if start_decision says "start"
        dec = {"action": "none", "name": None, "reason": "start_guard", "active": []}
    else:
        # C1: start_decision() is the single 'may run now' decider — the watchdog does not recheck.
        decided = False
        dec = start_decision(lab, "cod", now=now, max_parallel=slots)
    if decided:
        pass
    elif dec.get("action") != "start":
        decision_reason = "relay_plan_holds"
        why = dec.get("reason") or why_nothing_starts(plan_for(lab, "cod"))
        part = "none (relay_plan starts nothing: %s)" % why
        action = (action + "; " if action else "") + part
        if not dry_run:
            note_no_start(lab, now, st, "cod", why)   # never a silent state (pkg-304 / T-238): one PROBLEMS line per 30 min
    elif not claimable(lab, inbox, plan_now):
        why = why_nothing_starts(plan_now)
        part = "none (relay_plan starts nothing: %s)" % why
        action = (action + "; " if action else "") + part
        if not dry_run and dec.get("reason") != "not_checked":
            note_no_start(lab, now, st, "cod", why)
    else:
        name = dec.get("name") or dec.get("run_now")
        started_name = os.path.splitext(name)[0] if name else ""
        if dry_run:
            part = "would start %s" % started_name
            route = {}
            if model_route and name:   # T-796: a dry run shows the command it would start, or why it would hold
                try:
                    route = model_route.current_route(lab, "cod", os.path.join(lab, "relay", "inbox", name), now=now,
                                                      health_path=health_path, tiers_path=tiers_path, assign_path=assign_path,
                                                      run_cmd=run_cmd, free_cmd=free_cmd)
                except Exception:
                    route = {}
            if route and not route.get("cli") and route.get("status") != "parked":
                part = "would hold %s: %s" % (started_name, route.get("reason") or "no command")
                if wres and not wres["workers"]["cod"]["ready"]:
                    part = "would hold %s: cod: %s (pipeline.worker=%s)" % (started_name, wres["workers"]["cod"]["why"], wres["setting"])
            elif route and route.get("cli"):
                part += " | command: %s" % route["cli"].replace("{model}", ("--model dream:" + route["cli_model"]) if route.get("cli_model") and "claude" in route["cli"].lower() else (("--model " + route["cli_model"]) if route.get("cli_model") else "")).replace("{do}{loop}", "<package text>")
            action = (action + "; " if action else "") + part
            cod_started = not part.startswith("would hold")
        else:
            go = True   # T-696: the start block below runs for BOTH routes unless a hold/park clears this
            # HEAD: model_route picks the route when available; pkg-438: budget_gate is the fallback
            route, cli_model, label_model, source, hold_start = {}, "", "", "budget_gate", False
            if model_route:
                hp = health_path or os.path.join(lab, "logs", "model-health.json")
                if hp and not os.path.isfile(hp):
                    hp = None
                ap = assign_path or os.path.join(lab, "logs", "router-assignments.json")
                route = model_route.current_route(lab, "cod", os.path.join(lab, "relay", "inbox", name), now=now,
                                                  health_path=hp, tiers_path=tiers_path, assign_path=ap,
                                                  run_cmd=run_cmd, free_cmd=free_cmd)
                use_cmd = route.get("cli") or ""
                tier = route.get("route_tier") or "free"
                why = route.get("reason") or ""
                detail = route.get("detail") or ""
                resets = route.get("resets")
                cli_model = route.get("cli_model") or ""
                label_model = cli_model or (("%s/%s" % (route.get("provider"), route.get("model"))
                                             if route.get("provider") and route.get("model") else ""))
                source = route.get("source") or "model_route"
                if route.get("status") == "parked":
                    go = False
                    part = "parked %s: %s route.source=%s route.reason=%s" % (os.path.splitext(name)[0], why, source, why)
                    action = (action + "; " if action else "") + part
                    hold_start = True
                elif not use_cmd:
                    until = (" until " + now_str(resets)) if isinstance(resets, (int, float)) else ""
                    go = False
                    held_reason = "budget %s (%s), %s route.source=%s" % (why, detail, why, source)
                    if wres and free_from_worker and not wres["workers"]["cod"]["ready"]:   # T-804: only when the command came from the worker found on PATH; T-796: a missing or switched-off worker says so, not "no free route"
                        held_reason = "cod: %s (pipeline.worker=%s); other workers' packages go on" % (wres["workers"]["cod"]["why"], wres["setting"])
                    part = "held %s%s: %s" % (os.path.splitext(name)[0], until, held_reason)
                    action = (action + "; " if action else "") + part
                    hold_start = True
            else:
                # budget_gate fallback (pkg-438)
                mode, why, resets, detail = budget_gate(lab, now)
                use_cmd, tier = run_cmd, "paid"
                if mode == "free":
                    use_cmd, tier = free_cmd, "free"
                    if not free_cmd or not shutil.which((shlex.split(free_cmd, posix=(os.name != "nt")) or [""])[0].strip('"')):
                        use_cmd = None
                if use_cmd is None:
                    until = (" until " + now_str(resets)) if resets else ""
                    go = False
                    held_reason = "budget %s (%s), no free route is configured%s" % (why, detail, until)
                    part = "held %s%s: %s" % (started_name, until, held_reason)
                    action = (action + "; " if action else "") + part
                    hold_start = True
            if go and not hold_start and relay_lease and hasattr(relay_lease, "busy_runs"):   # T-856: growing pause, same package
                tries, last_at = relay_lease.busy_runs(lab, started_name)
                until = last_at + relay_lease.busy_wait_s(tries)
                if tries and now < until:
                    go, hold_start = False, True
                    part = "held %s until %s: free models busy (%d tries), same package again after the pause" % (started_name, now_str(until), tries)
                    action = (action + "; " if action else "") + part
            if go and not hold_start:
                try:
                    pkg_path = claim_package(lab, name)
                    label = provider_label(use_cmd, tier, label_model)
                    child_env = None
                    if relay_lease:   # T-616: claim FIRST (pid 0) so the child gets the real token; the pid is written after the start
                        lease = relay_lease.claim(lab, name, "cod", pid=0, now=now)
                        child_env = os.environ.copy()
                        child_env["UEFN_RUN_TOKEN"] = lease.get("token", "")
                        child_env["UEFN_PACKAGE_ID"] = lease.get("pkg", "")
                        child_env["COD_PACKAGE_ID"] = lease.get("pkg", "")
                        child_env["CLAUDE_PACKAGE_ID"] = lease.get("pkg", "")
                    pid = start_run(use_cmd, pkg_path, os.path.dirname(os.path.abspath(lab)), os.path.join(lab, "logs", "cod-run.log"), label, model=cli_model, env=child_env)
                    if relay_lease:
                        lease["pid"] = getattr(start_run, "last_pid", 0)
                        relay_lease._write_json(relay_lease.lease_path(lab, name), lease)
                    night_log(lab, now, name, "watchdog claimed it (running/ + lease), worker %s pid=%s" % (label, getattr(start_run, "last_pid", 0)))
                    part = "started %s provider=%s (free slot, %d running of %d) route.source=%s route.reason=%s" % (
                        pid, label, len(running) + 1, slots, source, why)
                    if tier == "free":
                        part += " (budget %s: %s)" % (why, detail)
                    if route.get("stale"):
                        part += " (stale route kept)"
                    action = (action + "; " if action else "") + part
                    st["last_start"] = now
                    st["last_pkg"] = pid
                    cod_started = True
                    cod = "busy"
                    inbox = cod_pkgs(os.path.join(lab, "relay", "inbox"))
                    running = cod_pkgs(os.path.join(lab, "relay", "running"))
                except Exception as e:
                    part = "START FAILED %s: %s" % (name, str(e)[:100])
                    action = (action + "; " if action else "") + part

    oc_missing = bool(wres and oc_cmd == DEFAULT_OC_CMD and not wres["workers"]["opencode"]["ready"])
    if oc_missing:   # T-796: opencode is optional; no spawn, no failure count, its own packages wait with a clear reason
        oc_part = ""
        oc_wake = "no opencode wake: %s" % wres["workers"]["opencode"]["why"]
    else:
        if wres and oc_cmd == DEFAULT_OC_CMD:
            oc_cmd = worker_resolve.oc_cmd(wres)
        oc_part = wake_opencode(lab, now, st, oc_cmd, idle_min, dry_run,
                                health_path=health_path, tiers_path=tiers_path, assign_path=assign_path)
        oc_wake = oc_part or ""   # T-696: the decision chain below reads the wake text; the name was never bound after the merge
    if not dry_run and not oc_missing:
        hb_part = beat_opencode(lab, oc_storage)
        oc_part = (oc_part + "; " if oc_part else "") + hb_part if hb_part else oc_part
    if oc_part:
        action = (action + "; " if action else "") + oc_part
    decision_reason = re.sub(r"\s+", "_", decision_reason).replace("|", "/")
    line = "%s | %s | cod=%s inbox=%d running=%d quiet_min=%d blocks_1h=%d idle_min_total=%d reason=%s" % (
        now_str(now), action, cod, len(inbox), len(running), min(int(quiet_min), 9999), blocks_1h, idle_total, decision_reason)
    append(log_path, line)

    oc_started = ((not dry_run and oc_start_before != float(st.get("oc_last_start", 0) or 0)
                   and float(st.get("oc_last_start", 0) or 0) == now) or (dry_run and oc_wake.startswith("would wake")))
    oc_hb_path = os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")
    oc_hb_age = (now - mtime(oc_hb_path)) / 60.0 if os.path.isfile(oc_hb_path) else 9999.0
    if cod_started:
        cod_decision, cod_reason = "started", "started %s: a package was waiting and a slot was free" % started_name
    elif held_reason:
        cod_decision, cod_reason = "limit", "held %s: %s" % (started_name, held_reason)
    elif not snap["cod"][0]:
        cod_decision, cod_reason = "no-ready", "the Cod inbox is empty, so there is nothing to start"
    elif cod in ("busy", "blocked"):
        if recent_block:
            cod_decision, cod_reason = "busy", "a tool was just blocked, so Cod is left alone"
        elif snap["cod"][1] >= slots:
            cod_decision, cod_reason = "busy", "all %d slots are busy with Cod packages" % slots
        else:
            cod_decision, cod_reason = "busy", "Cod has a package in running/ and is left alone"
    elif start_guard:
        cod_decision, cod_reason = "quiet-wait", "Cod just started a package %d min ago, so the watchdog waits before another" % max(1, int(round(since_start)))
    elif not claimable(lab, inbox, plan_now):
        cod_decision, cod_reason = "no-ready", "relay_plan starts nothing: %s" % why_nothing_starts(plan_now)
    elif part.startswith("START FAILED"):
        cod_decision, cod_reason = "busy", part[:150]
    else:
        cod_decision, cod_reason = "no-ready", "the watchdog did not start a Cod package this cycle"
    if oc_started:
        oc_decision, oc_reason = "started", "OpenCode was woken: a package was waiting and its heartbeat was quiet"
    elif snap["opencode"][0] and oc_wake.startswith("no opencode wake: relay_plan starts nothing"):
        oc_decision, oc_reason = "no-ready", "relay_plan starts nothing for OpenCode: %s" % why_nothing_starts(plans["opencode"])
    elif snap["opencode"][0] and oc_hb_age < idle_min:
        oc_decision, oc_reason = "quiet-wait", "OpenCode's heartbeat is fresh (%d min old), so the watchdog waits" % max(0, int(oc_hb_age))
    elif snap["opencode"][0] and oc_start_before and (now - oc_start_before) < 15 * 60:
        oc_decision, oc_reason = "quiet-wait", "OpenCode just started a package %d min ago, so the watchdog waits" % max(1, int((now - oc_start_before) / 60))
    elif not snap["opencode"][0] and snap["opencode"][1]:
        oc_decision, oc_reason = "busy", "OpenCode has a package in running/ and is left alone"
    elif not snap["opencode"][0]:
        oc_decision, oc_reason = "no-ready", "the OpenCode inbox is empty, so there is nothing to wake"
    elif not oc_cmd:
        oc_decision, oc_reason = "quiet-wait", "no OpenCode wake command is configured, so the watchdog did not wake it"
    else:
        oc_decision, oc_reason = "quiet-wait", "the watchdog did not wake OpenCode this cycle (%s)" % (oc_wake[:120] or "no reason given")
    append_decision(lab, "cod", snap["cod"][0], snap["cod"][1], snap["cod"][2], cod_decision, cod_reason, now)
    append_decision(lab, "opencode", snap["opencode"][0], snap["opencode"][1], snap["opencode"][2], oc_decision, oc_reason, now)

    if blocks_1h >= 3 and now - float(st.get("last_problem", 0) or 0) > 3600:
        append(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"),
               "%s | watchdog | %d classifier/permission blocks in the last hour (see logs/cod-activity.jsonl) | none, watchdog only counts | "
               "look at the blocked tools and widen the allow list or change the package plan" % (now_str(now), blocks_1h))
        append(log_path, "%s | PROBLEM raised: %d blocks in one hour" % (now_str(now), blocks_1h))
        st["last_problem"] = now

    st["last_run"] = now
    st["last_cod"] = cod
    st["idle_minutes"] = idle_total
    if not dry_run:
        try:
            os.makedirs(os.path.dirname(state_path), exist_ok=True)
            with open(state_path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(st, f)
        except OSError:
            pass

    status = ["# STATUS (written by tools/watchdog.py; read this, not the terminal of Cod)",
              "time: %s" % now_str(now),
              "cod: %s (last activity %s min ago)" % (cod, "?" if quiet_min >= 9999 else int(quiet_min)),
              "inbox: %d  %s" % (len(inbox), ", ".join(os.path.splitext(n)[0] for n in inbox[:3]) + (" ..." if len(inbox) > 3 else "")),
              "running: %d  %s" % (len(running), ", ".join(os.path.splitext(n)[0] for n in running[:3])),
              "last watchdog action: %s" % action,
              "blocks in last hour: %d" % blocks_1h,
              "last COMMITTED: %s" % last_committed(lab)]
    rt = model_route.read_route(lab) if model_route else {}
    if model_route and not rt:
        hp = health_path or os.path.join(lab, "logs", "model-health.json")
        if hp and not os.path.isfile(hp):
            hp = None
        ap = assign_path or os.path.join(lab, "logs", "router-assignments.json")
        rt = model_route.current_route(lab, "watchdog", None, now=now, health_path=hp, tiers_path=tiers_path,
                                       assign_path=ap, run_cmd=run_cmd, free_cmd=free_cmd)
    if rt:
        status.append("current route: %s/%s mode=%s source=%s reason=%s" % (
            rt.get("provider") or "none", rt.get("model") or "none", rt.get("mode") or "?",
            rt.get("source") or "model_route", str(rt.get("reason") or "")[:80]))
    try:
        sp = os.path.join(lab, "plan", "STATUS.md")
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        with open(sp, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(status[:15]) + "\n")
    except OSError:
        pass
    return action, cod


def main(argv=None):
    ap = argparse.ArgumentParser(description="Starts one non-interactive Cod run when work is queued and Cod is idle.")
    ap.add_argument("--lab", default=os.environ.get("UEFN_LAB") or os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "Claude"))
    ap.add_argument("--run-cmd", default=DEFAULT_RUN_CMD, help="command line; {do}, {id}, {file} are replaced")
    ap.add_argument("--free-cmd", default=DEFAULT_FREE_CMD, help="command used when the budget governor says free ({do}, {loop}, {id}, {file}); empty = hold paid starts until the reset")
    ap.add_argument("--idle-min", type=int, default=10)
    ap.add_argument("--oc-storage", default=None, help="OpenCode storage folder (default ~/.local/share/opencode)")
    ap.add_argument("--oc-cmd", default=DEFAULT_OC_CMD, help="command that wakes OpenCode, {do} is the prompt; empty = never wake it")
    ap.add_argument("--stall-min", type=int, default=60, help="minutes without Cod activity before the next package is started in parallel (the slow one stays in running/)")
    ap.add_argument("--health-file", default=None, help="T-218: health table to read (default: lab logs, then the T-216 kit table)")
    ap.add_argument("--tiers-file", default=None, help="T-218: tier table to read (default: data/tiers.json)")
    ap.add_argument("--assign-file", default=None, help="T-218: where models pinned to packages are saved (default: lab logs/router-assignments.json)")
    ap.add_argument("--max-parallel", type=int, default=None, help="T-796: Cod packages at once (default: pipeline.max_parallel in kit-settings.json, else 5)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.max_parallel is None:
        a.max_parallel = 5
        try:
            import kit_config
            v = kit_config.get("pipeline.max_parallel", os.path.dirname(os.path.abspath(a.lab)), 5)
            a.max_parallel = max(1, int(v))
        except Exception:
            pass
    if relay_lease and not a.dry_run and not relay_lease.enter_cycle(a.lab):
        print(_msg("watchdog.watchdog_another_guardian_cycle_holds"))
        return 0
    lock = os.path.join(a.lab, "logs", "watchdog.lock")
    try:
        os.makedirs(os.path.dirname(lock), exist_ok=True)
        if os.path.exists(lock) and time.time() - mtime(lock) < 120:
            print(_msg("watchdog.watchdog_another_run_is_in"))
            return 0
        with open(lock, "w") as f:
            f.write(str(time.time()))
    except OSError:
        pass
    try:
        action, cod = run(a.lab, a.run_cmd, a.idle_min, a.dry_run, stall_min=a.stall_min, oc_cmd=a.oc_cmd, oc_storage=a.oc_storage, free_cmd=a.free_cmd,
                          health_path=a.health_file, tiers_path=a.tiers_file, assign_path=a.assign_file, max_parallel=a.max_parallel)
        print("%s | cod=%s" % (action, cod))
        return 0
    except Exception as e:
        print(_msg("watchdog.watchdog_error") % str(e)[:200])
        return 1
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
        if relay_lease and not a.dry_run:
            relay_lease.release_cycle_lock(a.lab)


if __name__ == "__main__":
    sys.exit(main())
