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

MAX_PARALLEL = 5  # legacy fallback when agents.max_parallel is not configured
SOLO_FILE = "OPENCODE-SOLO"
SOLO_IDLE_SECONDS = 600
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


def header(path):
    h = {}
    try:
        with open(path, encoding="utf-8-sig") as f:
            for line in f.read().splitlines()[:20]:
                m = re.match(r"^([a-z_]+):\s*(.*)$", line.strip())
                if m:
                    h[m.group(1)] = m.group(2).strip()
    except OSError:
        pass
    return h


def num(name):
    m = re.match(r"^(\d+)", name)
    return m.group(1) if m else None


def _worker(h):
    """Which worker a command is for: header `worker: cod | opencode | ...`; no header = cod (the original worker)."""
    return (h.get("worker") or "cod").strip().lower() or "cod"


def _lane(value):
    """Lane number of a command; commands written before lanes existed belong to lane 1."""
    m = re.match(r"\d+", str(value or ""))
    return int(m.group(0)) if m else 1


def _heartbeat_age(path, now):
    """Seconds since a heartbeat file was written; None when it does not exist."""
    try:
        return max(0.0, now - os.path.getmtime(path))
    except OSError:
        return None


def worker_down(relay, worker):
    """True when relay/outbox/WORKERS.md declares this worker down after two failed wakes."""
    try:
        with open(os.path.join(relay, "outbox", "WORKERS.md"), encoding="utf-8-sig") as f:
            for line in f.read().splitlines()[:40]:
                m = re.match(r"^\s*([a-z_]+)\s*:\s*(up|down)\s*$", line, re.I)
                if m and m.group(1).lower() == worker.lower():
                    return m.group(2).lower() == "down"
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
    done = {num(n) for n in ls("done")}
    running = [n for n in ls("running") if _worker(header(os.path.join(relay, "running", n))) == worker]
    close = [n for n in running if num(n) in results and
             _lane(header(os.path.join(relay, "running", n)).get("lane")) == lane]
    active = [n for n in running if num(n) not in results]
    marker = os.path.isfile(os.path.join(relay, SOLO_FILE))
    cod_idle = _heartbeat_age(os.path.join(outbox, "HEARTBEAT-cod.md"), clock)
    solo = worker == "opencode" and marker and (cod_idle is None or cod_idle >= SOLO_IDLE_SECONDS)
    opencode_down = worker == "cod" and worker_down(relay, "opencode")
    out = {"close": close, "start": [], "run_now": None, "waiting": [], "active": active,
           "max_parallel": max_parallel, "lab_permission_block": cfg["lab_permission_block"], "tiers": {},
           "worker": worker, "other_workers": {}, "solo": solo, "opencode_down": opencode_down,
           "solo_marker": marker, "solo_idle_s": cod_idle, "lane": lane, "lanes": lanes, "release_lessons": release_lessons(project)}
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
        need = [x for x in re.findall(r"\d{3}", h.get("after", "")) if x not in done]
        if need:
            return "%s: after %s" % (name, ",".join(need))
        if h.get("approved") != "yes" and (h.get("risk") == "high" or h.get("needs_owner", "no").startswith("yes")):
            return "%s: waits for the owner's approved: yes" % name
        if cfg["lab_permission_block"] and h.get("lab_permission", "").lower() in ("off", "remove", "false", "no") and h.get("approved") != "yes":
            return "%s: lab permission block is on, needs the owner's approved: yes" % name
        return None

    for n in ls("inbox"):
        h = header(os.path.join(relay, "inbox", n))
        other = _worker(h)
        if other != worker:
            if ((solo and other == "cod") or (opencode_down and other == "opencode")) and h.get("parallel", "no") == "yes":
                out["tiers"][n] = _tier(h, project)
                reason = blocked(h, n)
                if reason:
                    out["waiting"].append(reason)
                else:
                    cod_candidates.append(n)
            else:
                out["other_workers"][other] = out["other_workers"].get(other, 0) + 1
            continue
        out["tiers"][n] = _tier(h, project)
        reason = blocked(h, n)
        if reason:
            out["waiting"].append(reason)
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
        else:
            mine = (serial_index % lanes) + 1 == lane
            serial_index += 1
            if not mine:
                continue
            if not serial_active and out["run_now"] is None:
                out["run_now"] = n   # the worker runs it itself; the background agents go on meanwhile
            else:
                out["waiting"].append("%s: serial, one at a time" % n)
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
    return out


def start_decision(relay, project=None, worker="cod", now=None, lane=1, lanes=1, max_parallel=None, quiet_min=None):
    """
    C1: The single 'may run now' decider. Returns the package name to start, or None.
    All blocking logic (after:, approved:, lab_permission, serial/parallel limits, STOP files)
    lives here. The watchdog (or any caller) just calls this and acts on the result.

    quiet_min: minutes of silence from the worker that count as "the worker is busy elsewhere",
    so a package held only by that silence is not reported as a blocker. Accepted and ignored
    by the rule here: the worker decides its own quiet, this function only decides what may run.

    Returns: dict { "run_now": <pkg_name or None>, "start": [...], "blocked_reason": <str or None>, "active": [...] }
    """
    p = plan(relay, project, worker, now, lane, lanes)
    if max_parallel is not None and isinstance(max_parallel, int):
        p["max_parallel"] = max_parallel
    start = list(p.get("start") or [])
    run_now = p.get("run_now") or (start[0] if start else None)
    if run_now:
        return {"run_now": run_now, "start": start, "blocked_reason": None, "active": p.get("active", [])}
    # If nothing to start, explain why
    waiting = p.get("waiting", [])
    reason = waiting[0] if waiting else ("inbox_empty" if not p.get("tiers") else "no_slot_or_serial")
    return {"run_now": None, "start": [], "blocked_reason": reason, "active": p.get("active", [])}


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
    try:   # T-219: the Architecture page sees the hand-out planner > orchestrator > relay > worker (once per package)
        import package_events
        for _n in out.get("start", []) + ([out["run_now"]] if out.get("run_now") else []):
            package_events.emit(os.path.join(args[0] if args else ROOT, "Claude"), "assigned", num(_n), who)
    except Exception:
        pass
    print(json.dumps(out))
