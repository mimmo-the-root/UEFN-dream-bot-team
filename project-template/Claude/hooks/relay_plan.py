#!/usr/bin/env python3
"""relay_plan.py - what the mailbox worker does at this poll (1.124.47). No AI judgement: a fixed rule.

  python Claude/hooks/relay_plan.py            prints one JSON line: close / start / run_now / waiting / active
  python Claude/hooks/relay_plan.py --worker opencode   the same plan for another worker (header `worker: opencode`;
                                                   no header = cod). One mailbox, one folder set, one plan per worker;
                                                   STOP stops all, STOP-<worker> stops one.
  python Claude/hooks/relay_plan.py --worker opencode --lane 1 --lanes 2
                                               one worktree's share of the same worker's commands; each worktree
                                               gets a different serial command as `run_now`.

- close:   commands in running/ whose result is already in outbox/ -> the worker does the shared steps (tests, version,
           CHANGELOG, commit when the command asks for them), moves them to done/, updates HEARTBEAT. With lanes, each
           lane closes only the commands it owns (`lane:` header in running/, default lane 1).
- start:   commands of inbox/ to start NOW as background agents (parallel: yes), up to agents.max_parallel running at once,
           lowest number first, skipping those whose `after:` commands are not in done/ yet. The old limit of 5 is kept
           only when the setting is absent; `tiers` gives the model tier chosen per command from agents.tier_by_task_kind.
- run_now: one command without `parallel: yes`, run by the worker itself while the background agents go on; one at a time.
            A command that must wait for others says so with `after: 062, 070` in its header. With `--lanes N`, serial
            commands are given to lanes in turn, so two worktrees polling together never claim the same command.
- solo: with relay/OPENCODE-SOLO and no Cod heartbeat for 10 minutes, opencode may also take Cod's `parallel: yes`
        commands; `parallel: no` stays Cod-only and the marker never lets either worker take the other's serial lane.
        When outbox/WORKERS.md says `opencode: down`, Cod takes OpenCode's `parallel: yes` commands instead.
- waiting: commands held back and why (after: / slots full / a serial command waits for the others / lab permission block).
- release_lessons: the promoted lessons from Claude/docs/RELEASE-LESSONS.md, so the planner reads them before cutting a release.
The worker starts every `start` command in the SAME message (several Agent calls side by side, run_in_background).
"""
import json, os, re, sys, time

try:
    import relay_lease
except ImportError:
    relay_lease = None

MAX_PARALLEL = 5  # owner 2026-12-23: cap 5 (setting agents.max_parallel)

SOLO_FILE = "OPENCODE-SOLO"
SOLO_IDLE_SECONDS = 600
_BLOCK_RANK = {"parallel limit": 0, "needs_owner": 1, "after: not done": 2,
               "already has a result": 3, "worker mismatch": 4, "header error": 5}
_AGENT_KIND = {
    "coder": "code", "coder-prep": "code", "planner-docs": "plan", "qa-regression": "test",
    "intent-reviewer": "review", "compliance-reviewer": "review", "second-brain-librarian": "research",
}
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def _kit_config():
    """kit_config.py: next to this hook, in the installed project's tools/, or in the kit repo's tools/."""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.abspath(os.path.join(here, "..", "..", "..", "tools")),
              os.path.abspath(os.path.join(here, "..", "..", "..", "..", "tools"))):
        if os.path.isfile(os.path.join(d, "kit_config.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            import kit_config
            return kit_config
    return None


def _project_for(relay):
    """Project that owns a mailbox: <project>/Claude/relay -> <project>; a bare folder is itself the project."""
    relay = os.path.abspath(relay)
    parent = os.path.dirname(relay)
    return os.path.dirname(parent) if os.path.basename(parent).lower() == "claude" else relay


def settings(project=None):
    """Relay limits from the kit settings; absent keys keep the old behaviour (5 slots, no lab gate)."""
    out = {"max_parallel": MAX_PARALLEL, "lab_permission_block": False}
    kc = _kit_config()
    if kc is None:
        return out
    try:
        if kc.source("agents.max_parallel", project) != "default":
            value = kc.get("agents.max_parallel", project, MAX_PARALLEL)
            if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 6:
                out["max_parallel"] = value
        if kc.source("agents.lab_permission_block", project) != "default":
            out["lab_permission_block"] = kc.get("agents.lab_permission_block", project, False) is True
    except (OSError, ValueError, TypeError):
        pass
    return out


def _tier(h, project=None):
    """Model tier for one command: explicit `kind:` header, else the kind of its `agent:` field."""
    kc = _kit_config()
    kind = (h.get("kind") or _AGENT_KIND.get((h.get("agent") or "").lower(), "default")).lower()
    return kc.tier_for(kind, project) if kc else "T2"


def _worker(h):
    """Return the agent/worker header (lowercase) from a .md header dict h.
    T-318 (pkg-518): header(path) returns a dict {key: value}. Read worker or agent key directly."""
    if not h:
        return ""
    w = h.get("worker") or h.get("agent") or ""
    return str(w).strip().lower()


def header(path):
    """Parse the first 14 lines of a .md file into a dict {key: value}."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            h = {}
            for _ in range(14):
                ln = f.readline()
                if not ln:
                    break
                ln = ln.strip()
                if not ln or ln.startswith("#"):
                    continue
                m = re.match(r"^(\w+):\s*(.+)$", ln)
                if m:
                    h[m.group(1).lower()] = m.group(2).strip().lower()
            return h
    except OSError:
        return {}


def num(name):
    """Extract the leading number from a filename (for after: deduplication)."""
    m = re.match(r"(\d+)", name)
    return int(m.group(1)) if m else 0


# --- C1: Single owner of "may run now" ---
# watchdog.start_decision() calls this and acts on what it returns; it does not decide on its own.
# relay_plan.plan() stays as the multi-command summary, but start_decision owns the single 'run_now' verdict.
# Returns: {"action": "start"|"wake"|"none"|"parked"|"held",
#           "name": package name or None,
#           "reason": human-readable reason}
COD_INTERACTIVE_IDLE_MIN = 15  # minutes Cod idle before counting as free
PARK_MIN = 30
START_GUARD_MIN = 10




def _plan_worker(h):
    """Which worker a command is for: header `worker: cod | opencode | ...`; no header = cod (the original worker)."""
    return (h.get("worker") or "cod").strip().lower() or "cod"


def _lane(value):
    """Lane number of a command; commands written before lanes existed belong to lane 1."""
    m = re.match(r"\d+", str(value or ""))
    return int(m.group(0)) if m else 1


def _file_age_seconds(path, now):
    """Seconds since a heartbeat file was written; None when it does not exist."""
    try:
        return max(0.0, now - os.path.getmtime(path))
    except OSError:
        return None


def _heartbeat_age(path, now):
    """Minutes since heartbeat timestamp in a lease file."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for _ in range(14):
                ln = f.readline()
                if not ln:
                    break
                ln = ln.strip()
                if ln.lower().startswith("last_heartbeat:"):
                    ts = float(ln.split(":", 1)[1].strip())
                    return (now - ts) / 60.0
    except (OSError, ValueError):
        pass
    return 999


def worker_down(relay, worker="opencode"):
    """True when outbox/WORKERS.md (or relay/WORKERS.md) says `<worker>: down`."""
    for path in (os.path.join(relay, "outbox", "WORKERS.md"), os.path.join(relay, "WORKERS.md")):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.strip().lower().startswith(worker + ": down"):
                        return True
        except OSError:
            pass
    return False


def release_lessons(project):
    """Promoted rejection lessons the planner reads before cutting a release."""
    path = os.path.join(project, "Claude", "docs", "RELEASE-LESSONS.md")
    try:
        with open(path, encoding="utf-8-sig") as f:
            return [l[2:].strip() for l in f.read().splitlines() if l.startswith("- ")]
    except OSError:
        return []


# --- T-818: serial by habit ---
_EVERYWHERE = {"task_status.py", "relay_plan.py", "changelog.md", "roadmap.md", "status.md"}   # named by most packages


def _files_named(text):
    found = re.findall(r"[A-Za-z0-9_./\\-]+\.(?:py|ps1|cmd|md|json|html|js|yml|yaml|txt)\b", text)
    return {os.path.basename(x.replace("\\", "/")).lower() for x in found} - _EVERYWHERE


def serial_by_habit(relay, names):
    """A warning (never a block) for an inbox package whose `after:` points at a waiting package with no visible reason:
    both name files, none in common, the text never mentions the other package or its task, and there is no `why_after:`."""
    open_pkgs = {}
    for d in ("running", "inbox"):
        folder = os.path.join(relay, d)
        for n in (os.listdir(folder) if os.path.isdir(folder) else []):
            if n.endswith(".md") and num(n):
                open_pkgs["%03d" % num(n)] = os.path.join(folder, n)
    out = []
    for n in names:
        path = os.path.join(relay, "inbox", n)
        h = header(path)
        for dep in re.findall(r"\d{3,}", h.get("after", "")):
            if dep not in open_pkgs:
                continue
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    mine = re.sub(r"(?mi)^after:.*$", "", f.read())
                with open(open_pkgs[dep], encoding="utf-8", errors="replace") as f:
                    theirs = f.read()
            except OSError:
                continue
            tid = re.search(r"\d+-t-(\d+)", os.path.basename(open_pkgs[dep]), re.I)
            refs = r"pkg-%s\b" % dep + (r"|T-%s\b" % tid.group(1) if tid else "")
            a, b = _files_named(mine), _files_named(theirs)
            if a and b and not a & b and not re.search(refs + r"|(?m:^why_after:)", mine, re.I):
                out.append("%s: after %s looks serial by habit (no file or reference in common); drop it or add why_after:" % (n, dep))
    return out


# --- plan() ---
# The plan of ONE worker. Commands of another worker are not listed (only counted in `other_workers`).
def plan(relay, project=None, worker="cod", now=None, lane=1, lanes=1):
    """The plan of ONE worker. Commands of another worker are not listed (only counted in `other_workers`)."""
    worker = (worker or "cod").strip().lower()
    lanes = max(1, _lane(lanes))
    lane = min(max(1, _lane(lane)), lanes)
    if project is None:
        project = _project_for(relay)
    cfg = settings(project)
    max_parallel = cfg["max_parallel"]
    clock = time.time() if now is None else now

    def ls(d):
        p = os.path.join(relay, d)
        return sorted(n for n in os.listdir(p) if n.endswith(".md")) if os.path.isdir(p) else []
    outbox = os.path.join(relay, "outbox")
    results = {num(n) for n in (os.listdir(outbox) if os.path.isdir(outbox) else []) if n.endswith(".result.md")}
    done = {"%03d" % num(n) for n in ls("done") if num(n)}
    if relay_lease:   # T-848: a package whose tasks are already Done counts as met, filed or not
        done |= relay_lease.satisfied_after(os.path.dirname(os.path.abspath(relay)))
    running = [n for n in ls("running") if _plan_worker(header(os.path.join(relay, "running", n))) == worker]
    # M-8 (T-818): validate that each result file has a Check: block with command and last lines
    # results is a set of integers; map each to its validation status
    result_checks = {}
    for n in results:
        # n is an integer; look for a matching .result.md file in outbox
        matching = [f for f in os.listdir(outbox) if f.endswith(".result.md") and num(f) == n]
        if matching:
            result_path = os.path.join(outbox, matching[0])
            result_checks[n] = bool(relay_lease) and relay_lease.has_check_block(result_path)   # one rule for every closer
        else:
            result_checks[n] = False
    # close: packages whose result passes the check output block validation
    close = [n for n in running if num(n) in results and result_checks.get(num(n), False) and
             _lane(header(os.path.join(relay, "running", n)).get("lane")) == lane]
    # active: packages either not yet in results or whose result failed the check
    active = [n for n in running if num(n) not in results or not result_checks.get(num(n), False)]
    marker = os.path.isfile(os.path.join(relay, SOLO_FILE))
    cod_idle = _file_age_seconds(os.path.join(outbox, "HEARTBEAT-cod.md"), clock)
    solo = worker == "opencode" and marker and (cod_idle is None or cod_idle >= SOLO_IDLE_SECONDS)
    # WORKERS.md says `opencode: down`: Cod takes OpenCode's `parallel: yes` commands (same rule as solo, other direction).
    takeover = "cod" if solo else ("opencode" if worker == "cod" and worker_down(relay) else None)
    out = {"close": close, "start": [], "run_now": None, "waiting": [], "active": active,
           "max_parallel": max_parallel, "lab_permission_block": cfg["lab_permission_block"], "tiers": {},
           "worker": worker, "other_workers": {}, "solo": solo, "opencode_down": worker == "cod" and worker_down(relay),
           "solo_marker": marker, "solo_idle_s": cod_idle, "lane": lane, "lanes": lanes,
           "release_lessons": release_lessons(project),
           "blocked_by": {n: "already has a result" for n in close},
           "warnings": serial_by_habit(relay, [n for n in ls("inbox") if _plan_worker(header(os.path.join(relay, "inbox", n))) == worker])}
    blocked_by = out["blocked_by"]

    def mark(name, kind):
        if name not in blocked_by or _BLOCK_RANK[kind] >= _BLOCK_RANK[blocked_by[name]]:
            blocked_by[name] = kind

    for stop in ("STOP", "STOP-" + worker):
        if os.path.isfile(os.path.join(relay, stop)):
            out["waiting"].append("%s: nothing starts" % stop)
            return out
    free = max_parallel - len(active)
    serial_active = any(header(os.path.join(relay, "running", n)).get("parallel", "no") != "yes"
                        and _lane(header(os.path.join(relay, "running", n)).get("lane")) == lane for n in active)
    serial_index = 0
    parallel_index = 0
    cod_candidates = []

    def blocked(h, name):
        need = [x for x in re.findall(r"\d{3,}", h.get("after", "")) if x not in done]
        if need:
            # M-8 (T-818): say so when after: names a package that exists nowhere in the mailbox
            known = {"%03d" % num(f) for d in ("inbox", "running", "done", "outbox") for f in ls(d) if num(f)}
            missing = [n for n in need if n not in known]
            if missing:
                return ("%s: after %s references a non-existent package (T-818)" % (name, ",".join(missing)), "after: not done")
            return ("%s: after %s" % (name, ",".join(need)), "after: not done")
        if h.get("approved") != "yes" and (h.get("risk") == "high" or h.get("needs_owner", "no").startswith("yes")):
            return ("%s: waits for the owner's approved: yes" % name, "needs_owner")
        if cfg["lab_permission_block"] and h.get("lab_permission", "").lower() in ("off", "remove", "false", "no") and h.get("approved") != "yes":
            return ("%s: lab permission block is on, needs the owner's approved: yes" % name, "needs_owner")
        return None

    for n in ls("inbox"):
        h = header(os.path.join(relay, "inbox", n))
        other = _plan_worker(h)
        if not h:
            mark(n, "header error")
        if num(n) and num(n) in results:
            mark(n, "already has a result")
        if other != worker:
            mark(n, "worker mismatch")
            if takeover and other == takeover and h.get("parallel", "no") == "yes":
                out["tiers"][n] = _tier(h, project)
                reason = blocked(h, n)
                if reason:
                    out["waiting"].append(reason[0])
                    mark(n, reason[1])
                else:
                    cod_candidates.append(n)
            else:
                out["other_workers"][other] = out["other_workers"].get(other, 0) + 1
            continue
        out["tiers"][n] = _tier(h, project)
        reason = blocked(h, n)
        if reason:
            out["waiting"].append(reason[0])
            mark(n, reason[1])
            continue
        if h.get("parallel", "no") == "yes":
            mine = (parallel_index % lanes) + 1 == lane
            parallel_index += 1
            if not mine:
                continue
            if free > 0:
                out["start"].append(n)
                free -= 1
            else:
                out["waiting"].append("%s: %d running, slots full" % (n, max_parallel))
                mark(n, "parallel limit")
        else:
            mine = (serial_index % lanes) + 1 == lane
            serial_index += 1
            if not mine:
                continue
            if not serial_active and out["run_now"] is None:
                out["run_now"] = n   # the worker runs it itself; the background agents go on meanwhile
            else:
                out["waiting"].append("%s: serial, one at a time" % n)
                mark(n, "parallel limit")
    for n in cod_candidates:
        mine = (parallel_index % lanes) + 1 == lane
        parallel_index += 1
        if not mine:
            continue
        if free > 0:
            out["start"].append(n)
            free -= 1
        else:
            out["waiting"].append("%s: %d running, slots full" % (n, max_parallel))
            mark(n, "parallel limit")
    return out


def start_decision_lab(lab, worker="cod", now=None, idle_min=10, max_parallel=5, quiet_min=None):
    """
    C1: the single 'may run now' decider for one worker (LAB-based, for watchdog compatibility).

    watchdog.start_decision() calls this and acts on what it returns; it does not decide
    on its own. relay_plan.plan() stays as the multi-command summary, but start_decision
    owns the single 'run_now' verdict.

    Returns: {"action": "start"|"none", "name": package name or None, "reason": str,
              "run_now": ..., "blocked_reason": ..., "start": [...], "active": [...]}
    """
    if quiet_min is not None:
        idle_min = quiet_min
    if now is None:
        now = time.time()
    if max_parallel is None:   # T-616: int >= None would raise TypeError
        max_parallel = 5
    relay = os.path.join(lab, "relay")
    p = plan(relay, None, worker, now, 1, 1)
    start = list(p.get("start") or [])
    run_now = p.get("run_now") or (start[0] if start else None)
    if run_now:
        action = "start"
        reason = "parallel_claim" if start else "serial_claim"
    else:
        action = "none"
        waiting = p.get("waiting") or [""]
        reason = waiting[0] or ("inbox_empty" if not p.get("tiers") else "no_slot_or_serial")
    return {"action": action, "name": run_now, "reason": reason, "run_now": run_now,
            "blocked_reason": None if run_now else reason, "start": start, "active": p.get("active", []),
            # T-696: the watchdog reads the full waiting list (claimable() and why_nothing_starts() need every held name, not only the first)
            "waiting": list(p.get("waiting") or [])}


def start_decision(relay, project=None, worker="cod", now=None, lane=1, lanes=1, max_parallel=None, quiet_min=None):
    """
    C1: The single 'may run now' decider. Returns the package name to start, or None.
    All blocking logic (after:, approved:, lab_permission, serial/parallel limits, STOP files)
    lives here. The watchdog (or any caller) just calls this and acts on the result.

    quiet_min: accepted and ignored by the rule here: the worker decides its own quiet,
    this function only decides what may run.

    Returns: dict { "run_now": <pkg_name or None>, "start": [...], "blocked_reason": <str or None>, "active": [...] }
    """
    p = plan(relay, project, worker, now, lane, lanes)
    start = list(p.get("start") or [])
    run_now = p.get("run_now") or (start[0] if start else None)
    if run_now:
        return {"run_now": run_now, "start": start, "blocked_reason": None, "active": p.get("active", [])}
    waiting = p.get("waiting", [])
    reason = waiting[0] if waiting else ("inbox_empty" if not p.get("tiers") else "no_slot_or_serial")
    return {"run_now": None, "blocked_reason": reason, "start": [], "active": p.get("active", [])}


if __name__ == "__main__":
    args = sys.argv[1:]
    who = "cod"
    lane, lanes = 1, 1
    for flag, default in (("--worker", "cod"), ("--lane", 1), ("--lanes", 1)):
        if flag in args:
            i = args.index(flag)
            value = args[i + 1] if i + 1 < len(args) else default
            del args[i:i + 2]
            if flag == "--worker":
                who = value
            elif flag == "--lane":
                lane = _lane(value)
            else:
                lanes = _lane(value)
    out = plan(os.path.join(args[0] if args else ROOT, "Claude", "relay"), worker=who,
               lane=lane, lanes=lanes)
    try:
        # T-219: the Architecture page sees the hand-out planner > orchestrator > relay > worker (once per package)
        import package_events
        for _n in out.get("start", []) + ([out["run_now"]] if out.get("run_now") else []):
            package_events.emit(os.path.join(args[0] if args else ROOT, "Claude"), "assigned", num(_n), who)
    except Exception:
        pass
    print(json.dumps(out))