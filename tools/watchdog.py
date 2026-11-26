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
import shutil
import subprocess
import sys
import time

try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import relay_lease
except ImportError:
    relay_lease = None
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import budget_governor
    import budget_read
except ImportError:
    budget_governor = budget_read = None
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import limit_resume
except ImportError:
    limit_resume = None

ABANDON_MIN = 20      # Cod's last event is a Stop this long ago and its package is still in running/: nobody is working on it
OC_ABANDON_MIN = 45   # OpenCode's heartbeat untouched this long with a package of its own in running/
MAX_REQUEUES = 3      # after this many returns to inbox a package is left alone and logged
START_GUARD_MIN = 3   # minutes between two starts of Cod (a run that ended must not block the next one for 10 minutes)
PARK_MIN = 3   # minutes after a Stop event before Cod counts as waiting (owner 2026-11-25: it must not sit idle)
DEFAULT_OC_CMD = "opencode run {do}"
OC_PROMPT = ("You are the relay worker for opencode. Read Claude/relay/OPENCODE-WORKER.md and follow it: run "
             "python Claude/hooks/relay_plan.py --worker opencode, take the next package from Claude/relay/inbox and keep working "
             "until nothing is left for opencode. Never ask the owner; write a DECISION line when unclear.")
# A headless run is ONE turn: without the loop suffix it did one package and ended, leaving the rest of the queue waiting (analysis T-228, 2026-11-25).
LOOP_SUFFIX = ("\n\nWhen this package is finished and its result is written, run `python Claude/hooks/relay_plan.py --worker cod`; "
               "if it names a next package (run_now), take it from Claude/relay/inbox and do it too. Keep going until it says nothing is left for Cod. "
               "Never ask the owner; write a DECISION line when unclear.")
DEFAULT_RUN_CMD = "claude -p {do}{loop} --permission-mode acceptEdits"
DEFAULT_FREE_CMD = "opencode run {do}{loop}"   # T-213: free route used when the budget governor says "free"
LIMIT_RE = re.compile(r"usage limit reached|rate[ _-]?limit(?:ed| reached| exceeded)?|limit (?:will )?reset|you.ve hit your (?:usage )?limit|out of extra usage|429 too many", re.I)
LIMIT_FALLBACK_MIN = 30   # DECISION: a limit message with no readable reset time holds paid starts for this long
DECISIONS_FILE = "watchdog-decisions.jsonl"
DECISIONS_MAX_BYTES = 2 * 1024 * 1024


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
        if result_for(lab, name):
            os.makedirs(done, exist_ok=True)
            os.replace(os.path.join(running, name), os.path.join(done, name))
            closed.append(os.path.splitext(name)[0])
    return closed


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
    for ln in read_text(path).splitlines()[-2000:]:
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


def append(path, line):
    os.makedirs(os.path.dirname(path), exist_ok=True)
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


def router_mode(lab):
    for n in ("routing.json", "router-mode.json", "router-state.json"):
        try:
            with open(os.path.join(lab, "logs", n), encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict) and d.get("mode"):
                return str(d["mode"])
        except (OSError, ValueError):
            pass
    t = read_text(os.path.join(lab, "logs", "router-mode.txt")).strip()
    return t.splitlines()[0][:40] if t else ""


def start_run(cmd_template, pkg_path, cwd, log_path=None, label="", log_dir=None):
    pid = os.path.splitext(os.path.basename(pkg_path))[0]
    do = package_do(pkg_path)
    argv = [tok.replace("{do}", do).replace("{loop}", LOOP_SUFFIX).replace("{id}", pid).replace("{file}", pkg_path) for tok in shlex.split(cmd_template)]
    kw = {"cwd": cwd, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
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
            out = open(log_path, "a", encoding="utf-8", errors="replace")
            out.write("\n--- %s %s %s ---\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), pid, label))
            out.flush()
            kw["stdout"], kw["stderr"] = out, subprocess.STDOUT
        except OSError:
            out = None
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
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
        import relay_plan
        return relay_plan.plan(os.path.join(lab, "relay"), worker=worker)
    except Exception:
        return None


def why_nothing_starts(p):
    """One short line: what relay_plan says about a worker that has packages but nothing to start."""
    if not p:
        return "relay_plan unreadable"
    bits = (p.get("waiting") or [])[:3] + ["active: %s" % ", ".join(os.path.splitext(n)[0] for n in p.get("active", [])[:3])] * bool(p.get("active"))
    return "; ".join(bits)[:300] or "no reason given"


def note_no_start(lab, now, st, who, reason):
    """Log WHY nothing was started (once per 30 min per worker in PROBLEMS-FROM-COD.md) so 'busy' is never a silent state."""
    key = "nostart_" + who
    if now - float(st.get(key, 0) or 0) < 1800:
        return
    st[key] = now
    append(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"),
           "%s | watchdog | %s has packages in inbox but relay_plan starts nothing: %s | none, watchdog only reports | "
           "finish the package named in the reason or lift its after:" % (now_str(now), who, reason))
def provider_label(cmd_template, tier):
    """'tier:tool/model' of a run command, for the log (model is 'default' when the command does not name one)."""
    try:
        toks = shlex.split(cmd_template)
    except ValueError:
        toks = (cmd_template or "").split()
    tool = os.path.splitext(os.path.basename(toks[0]))[0] if toks else "?"
    model = "default"
    for i, t in enumerate(toks):
        if t == "--model" and i + 1 < len(toks):
            model = toks[i + 1]
        elif t.startswith("--model="):
            model = t.split("=", 1)[1]
    return "%s:%s/%s" % (tier, tool, model)


def budget_gate(lab, now):
    """T-213: ask the budget governor whether a PAID run may start. Returns (mode, reason, resets_at_epoch_or_None, detail).
    mode 'plan' = go on as before; 'free' = block_pct/throttle reached, release budget used up, or a limit hit with a reset still ahead.
    A governor that cannot be imported or fails never blocks (old behaviour kept)."""
    if not budget_governor or not budget_read:
        return "plan", "no governor", None, ""
    try:
        project = os.path.dirname(os.path.abspath(lab))
        state = budget_read.read_budget_and_limit(project)
        lim = state.get("limit") or {}
        if lim.get("state") == "waiting":   # limit_resume.py's own record of a limit that is still ahead
            lim = dict(lim, state="hit")
            state["limit"] = lim
        d = budget_governor.decision(state, project)
        resets = lim.get("resets_at") if lim.get("state") == "hit" else None
        if not isinstance(resets, (int, float)):
            resets = None
        detail = "weekly_used_pct=%s block_pct=%s action=%s" % (d.get("weekly_used_pct"), d.get("block_pct"), d.get("action"))
        return d.get("mode", "plan"), d.get("reason", ""), resets, detail
    except Exception as e:
        return "plan", "governor error %s" % str(e)[:60], None, ""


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
    """A package can sit in running/ with nobody working on it (the headless run ended, or OpenCode froze on a prompt) and the queue
    looks 'busy' for hours (owner 2026-11-25 18:45). Put it back in inbox so the normal start/wake logic takes it again; at most
    MAX_REQUEUES times per package. Returns log fragments."""
    out = []
    rq = st.setdefault("requeues", {})
    relay = os.path.join(lab, "relay")
    if relay_lease:
        # T-234: the lease (a cursor that must move) decides; a package with no lease has no owner
        out += relay_lease.expire_leases(lab, now, dry_run)
        out += relay_lease.requeue_orphans(lab, now, st.setdefault("seen_running", {}), dry_run)

    def back(name, who):
        n = int(rq.get(name, 0))
        if n >= MAX_REQUEUES:
            if not st.setdefault("gave_up", {}).get(name):
                st["gave_up"][name] = now
                out.append("gave up requeueing %s (%d times)" % (os.path.splitext(name)[0], n))
            return
        if not dry_run:
            os.replace(os.path.join(relay, "running", name), os.path.join(relay, "inbox", name))
        rq[name] = n + 1
        out.append("requeued %s (%s)" % (os.path.splitext(name)[0], who))

    cod_quiet_stop = bool(rows) and rows[-1].get("event") in ("Stop", "SubagentStop") and quiet_min >= ABANDON_MIN
    if cod_quiet_stop:
        for name in cod_pkgs(os.path.join(relay, "running")):
            if relay_lease and relay_lease.is_alive(relay_lease.read_lease(lab, name), now):
                continue
            if not os.path.isfile(os.path.join(relay, "outbox", os.path.splitext(name)[0] + ".result.md")):
                back(name, "Cod idle %d min" % int(quiet_min))
    hb = mtime(os.path.join(relay, "outbox", "HEARTBEAT-opencode.md"))
    if hb and (now - hb) / 60.0 >= OC_ABANDON_MIN:
        for name in list_pkgs(os.path.join(relay, "running")):
            if pkg_worker(os.path.join(relay, "running", name)) == "opencode" and not os.path.isfile(os.path.join(relay, "outbox", os.path.splitext(name)[0] + ".result.md")):
                back(name, "OpenCode silent %d min" % int((now - hb) / 60))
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
        row = ot.beat(os.path.splitext(running[0])[0] if running else "(session)", storage, os.path.join(lab, "plan", "telemetry", "events.jsonl"))
        return "heartbeat opencode %s/%s" % (row.get("provider"), row.get("model"))
    except Exception as e:
        return "heartbeat opencode FAILED: %s" % str(e)[:80]


def wake_opencode(lab, now, st, oc_cmd, idle_min, dry_run):
    """OpenCode has no loop of its own once it ends a turn: when packages for it wait in inbox and its heartbeat file has not been
    touched for idle_min minutes, start one non-interactive run. At most one wake per 15 minutes. Returns a log fragment or ''."""
    if not oc_cmd:
        return ""
    inbox = [n for n in list_pkgs(os.path.join(lab, "relay", "inbox")) if pkg_worker(os.path.join(lab, "relay", "inbox", n)) == "opencode"]
    if not inbox:
        return ""
    hb = mtime(os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md"))
    age = (now - hb) / 60.0 if hb else 9999.0
    if age < idle_min or (now - float(st.get("oc_last_start", 0) or 0)) < 15 * 60:
        return ""
    p = plan_for(lab, "opencode")
    if p is not None and not (p.get("start") or p.get("run_now")):
        why = why_nothing_starts(p)
        if not dry_run:
            note_no_start(lab, now, st, "opencode", why)
        return "no opencode wake: relay_plan starts nothing (%s)" % why
    argv = [tok.replace("{do}", OC_PROMPT) for tok in shlex.split(oc_cmd)]
    if not shutil.which(argv[0]):
        if now - float(st.get("oc_missing_logged", 0) or 0) > 3600:
            st["oc_missing_logged"] = now
            return "opencode wake: '%s' not found on PATH" % argv[0]
        return ""
    if dry_run:
        return "would wake opencode (%d waiting, heartbeat %d min old)" % (len(inbox), min(int(age), 9999))
    try:
        os.makedirs(os.path.join(lab, "logs"), exist_ok=True)
        out = open(os.path.join(lab, "logs", "opencode-run.log"), "a", encoding="utf-8", errors="replace")   # no console window: output goes here
        out.write("\n--- %s wake ---\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        out.flush()
        kw = {"cwd": os.path.dirname(os.path.abspath(lab)), "stdin": subprocess.DEVNULL, "stdout": out, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kw["creationflags"] = 0x08000000 | 0x00000200   # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        else:
            kw["start_new_session"] = True
        subprocess.Popen(argv, **kw)
    except Exception as e:
        return "opencode wake FAILED: %s" % str(e)[:100]
    st["oc_last_start"] = now
    mode, why, _r, _d = budget_gate(lab, now)   # T-213: OpenCode is a free route; log what the governor said and which provider ran
    return "woke opencode (%d waiting, heartbeat %d min old) provider=free:opencode budget=%s/%s" % (len(inbox), min(int(age), 9999), mode, why)


def claimable(lab, inbox, p):
    """Inbox names the watchdog may claim: those relay_plan does not hold back for a BLOCKING reason (unmet after:, owner approval,
    lab permission). Slot and serial limits stay the watchdog's own (it starts a parallel run when one is slow). Without a readable
    plan: every inbox name (the old rule)."""
    if p is None:
        return list(inbox)
    held = {w.split(":", 1)[0] for w in (p.get("waiting") or []) if re.search(r"after \d|waits for the owner|lab permission", w)}
    return [n for n in inbox if n not in held]


def run(lab, run_cmd=DEFAULT_RUN_CMD, idle_min=10, dry_run=False, now=None, stall_min=60, max_parallel=5, oc_cmd=DEFAULT_OC_CMD, oc_storage=None, free_cmd=DEFAULT_FREE_CMD):
    now = time.time() if now is None else now
    closed = [] if dry_run else close_finished(lab)
    inbox = cod_pkgs(os.path.join(lab, "relay", "inbox"))
    running = cod_pkgs(os.path.join(lab, "relay", "running"))
    act_path = os.path.join(lab, "logs", "cod-activity.jsonl")
    fb_path = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
    log_path = os.path.join(lab, "logs", "watchdog.log")
    state_path = os.path.join(lab, "logs", "watchdog-state.json")
    st = load_state(state_path)
    foreign = foreign_worker_ids(lab)
    rows = read_activity(act_path)
    cod_rows = [r for r in rows if not foreign_activity(r, foreign)]
    # Cod also answers in relay/outbox with NNN-feedback.md, NNN-*.blocked.md, NNN-*.analysis.md:
    # any such file (not the OpenCode heartbeat) counts as Cod activity.
    ob = os.path.join(lab, "relay", "outbox")
    ob_acts = [mtime(os.path.join(ob, n)) for n in (os.listdir(ob) if os.path.isdir(ob) else [])
               if n[:1].isdigit() and not n.startswith("HEARTBEAT") and re.match(r"\d+", n).group(0) not in foreign]
    # PostToolUse hooks that are already wired in every running session write these two files after EVERY tool call, so a session
    # started before cod_activity.py was wired still shows a heartbeat. FEEDBACK-FROM-COD.md is not used: other workers append to it.
    hb = [mtime(os.path.join(lab, "logs", "agent-console-session.json")), mtime(os.path.join(lab, "logs", "agent-console-tokens.json"))]
    last_act = max(hb + ob_acts[-400:] + [float(r.get("ts", 0) or 0) for r in cod_rows[-1:]])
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
        slots = plan_now["max_parallel"]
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
    if (running and not parallel_ok and not parked) or (quiet_min < idle_min and not parked and not parallel_ok):
        cod = "blocked" if recent_block else "busy"
    else:
        cod = "idle"
    start_guard = since_start < min(idle_min, START_GUARD_MIN) and not (running and not parallel_ok and not parked)

    gap = min(max((now - float(st.get("last_run", now))) / 60.0, 0.0), idle_min) if st.get("last_run") else 0.0
    idle_total = int(st.get("idle_minutes", 0) or 0) + (int(round(gap)) if st.get("last_cod") == "idle" else 0)

    action = "closed " + ", ".join(closed) if closed else ""
    if requeued:
        action = (action + "; " if action else "") + "; ".join(requeued)
    if limit_seen:
        action = (action + "; " if action else "") + limit_seen
    if stalled:
        action = (action + "; " if action else "") + stalled
    held_reason = ""
    started_name = ""
    cod_started = False
    if not inbox:
        part = "IDLE (inbox empty)"
        action = (action + "; " if action else "") + part
    elif cod == "busy" or cod == "blocked":
        part = "none (Cod %s)" % cod
        action = (action + "; " if action else "") + part
    elif start_guard:
        part = "none (start guard %d min, running empty)" % max(1, int(round(idle_min - since_start)))
        action = (action + "; " if action else "") + part
    elif not claimable(lab, inbox, plan_now):
        why = why_nothing_starts(plan_now)
        part = "none (relay_plan starts nothing: %s)" % why
        action = (action + "; " if action else "") + part
        if not dry_run:
            note_no_start(lab, now, st, "cod", why)
    else:
        name = claimable(lab, inbox, plan_now)[0]
        started_name = os.path.splitext(name)[0]
        if dry_run:
            part = "would start %s" % started_name
            action = (action + "; " if action else "") + part
            cod_started = True
        else:
            mode, why, resets, detail = budget_gate(lab, now)
            use_cmd, tier = run_cmd, "paid"
            if mode == "free":
                use_cmd, tier = free_cmd, "free"
                if not free_cmd or not shutil.which((shlex.split(free_cmd) or [""])[0]):
                    use_cmd = None
            if use_cmd is None:
                until = (" until " + now_str(resets)) if resets else ""
                held_reason = "budget %s (%s), no free route is configured%s" % (why, detail, until)
                part = "held %s%s: %s" % (started_name, until, held_reason)
                action = (action + "; " if action else "") + part
            else:
                try:
                    pkg_path = claim_package(lab, name)
                    pid = start_run(use_cmd, pkg_path, os.path.dirname(os.path.abspath(lab)), os.path.join(lab, "logs", "cod-run.log"), provider_label(use_cmd, tier))
                    if relay_lease:
                        relay_lease.claim(lab, name, "cod", pid=getattr(start_run, "last_pid", 0), now=now)
                    part = "started %s provider=%s (free slot, %d running of %d)" % (pid, provider_label(use_cmd, tier), len(running) + 1, slots)
                    if tier == "free":
                        part += " (budget %s: %s)" % (why, detail)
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

    oc_wake = wake_opencode(lab, now, st, oc_cmd, idle_min, dry_run)
    oc_part = oc_wake
    if not dry_run:
        hb_part = beat_opencode(lab, oc_storage)
        oc_part = (oc_part + "; " if oc_part else "") + hb_part if hb_part else oc_part
    if oc_part:
        action = (action + "; " if action else "") + oc_part
    line = "%s | %s | cod=%s inbox=%d running=%d quiet_min=%d blocks_1h=%d idle_min_total=%d" % (
        now_str(now), action, cod, len(inbox), len(running), min(int(quiet_min), 9999), blocks_1h, idle_total)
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
    rm = router_mode(lab)
    if rm:
        status.append("router mode: %s" % rm)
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
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if relay_lease and not a.dry_run and not relay_lease.enter_cycle(a.lab):
        print("watchdog: another guardian cycle holds the lab lock")
        return 0
    lock = os.path.join(a.lab, "logs", "watchdog.lock")
    try:
        os.makedirs(os.path.dirname(lock), exist_ok=True)
        if os.path.exists(lock) and time.time() - mtime(lock) < 120:
            print("watchdog: another run is in progress")
            return 0
        with open(lock, "w") as f:
            f.write(str(time.time()))
    except OSError:
        pass
    try:
        action, cod = run(a.lab, a.run_cmd, a.idle_min, a.dry_run, stall_min=a.stall_min, oc_cmd=a.oc_cmd, oc_storage=a.oc_storage, free_cmd=a.free_cmd)
        print("%s | cod=%s" % (action, cod))
    except Exception as e:
        print("watchdog error: %s" % str(e)[:200])
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
        if relay_lease and not a.dry_run:
            relay_lease.release_cycle_lock(a.lab)
    return 0


if __name__ == "__main__":
    sys.exit(main())
