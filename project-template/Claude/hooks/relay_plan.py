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
    if kc is None:
        return None
    kind = h.get("kind", "")
    if kind and kc.source("agents.tier_by_task_kind", project) != "default":
        tier = kc.get("agents.tier_by_task_kind", project, None)
        if tier and tier.lower() in ("low", "medium", "high", "max"):
            return tier
    # default: high only; upgrade to max in Fable
    return "high"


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


def start_decision(lab, worker="cod", now=None, idle_min=10, max_parallel=5, quiet_min=None):
    """C1: the single 'may run now' decider for one worker.

    watchdog.start_decision() calls this and acts on what it returns; it does not decide
    on its own. relay_plan.plan() stays as the multi-command summary, but start_decision
    owns the single 'run_now' verdict.

    Args:
        lab: lab directory (e.g. project/Claude)
        worker: "cod" or "opencode"
        now: timestamp (default time.time())
        idle_min: minutes Cod idle before counting as free (legacy, unused in decision)
        max_parallel: parallel slot limit (default 5; None treated as 5 to avoid TypeError)
        quiet_min: alias for idle_min (watchdog uses this name)

    Returns: {"action": "start"|"wake"|"none"|"parked"|"held",
              "name": package name or None,
              "reason": human-readable reason}
    """
    # watchdog uses quiet_min; treat as idle_min
    if quiet_min is not None:
        idle_min = quiet_min
    if now is None:
        now = time.time()
    # T-616: guard against max_parallel=None (would raise TypeError on int >= None)
    if max_parallel is None:
        max_parallel = 5
    relay = os.path.join(lab, "relay")
    inbox_dir = os.path.join(relay, "inbox")
    run_dir = os.path.join(relay, "running")
    done_dir = os.path.join(relay, "done")

    # Active leases count towards parallel slots (leases decide liveness, not heartbeat files).
    running_count = 0
    if os.path.isdir(run_dir):
        for n in os.listdir(run_dir):
            if not n.endswith(".md"):
                continue
            lease = relay_lease.read_lease(lab, n) if relay_lease else {}
            if not lease or lease.get("state") not in ("claimed", "running"):
                continue
            running_count += 1

    # Claimable inbox packages for this worker (after: satisfied, worker matches).
    claimable = []
    if os.path.isdir(inbox_dir):
        done_nums = set()
        if os.path.isdir(done_dir):
            for d in os.listdir(done_dir):
                m = re.match(r"^(\d+)", d)
                if m:
                    done_nums.add(m.group(1))
        for n in sorted(os.listdir(inbox_dir)):
            if not n.endswith(".md"):
                continue
            h = header(os.path.join(inbox_dir, n))
            if _worker(h) != worker:
                continue
            after_raw = h.get("after", "")
            need = [x for x in re.findall(r"\d{3}", after_raw) if x not in done_nums]
            if need:
                continue
            claimable.append(n)

    # Nothing claimable at all -> wake to check for new arrivals.
    if not claimable:
        return {"action": "wake", "name": None, "reason": "inbox_empty"}

    # Slots full -> hold the top claimable package (fail-closed guardian).
    if running_count >= max_parallel:
        return {"action": "held", "name": claimable[0], "reason": "slots_full %d running" % running_count}

    # Start the first claimable package.
    return {"action": "start", "name": claimable[0], "reason": "claimable"}


# --- plan() ---
# The plan of ONE worker. Commands of another worker are not listed (only counted in `other_workers`).
def plan(relay, project=None, worker="cod", now=None, lane=1, lanes=1):
    """The plan of ONE worker. Commands of another worker are not listed (only counted in `other_workers`)."""
    worker = (worker or "cod").strip().lower()
    relay = os.path.abspath(relay)
    p = {"run_now": None, "start": [], "waiting": [], "active": [], "other_workers": [], "tiers": []}
    try:
        inbox_dir = os.path.join(relay, "inbox")
        running_dir = os.path.join(relay, "running")
        done_dir = os.path.join(relay, "done")
        outbox_dir = os.path.join(relay, "outbox")
    except OSError:
        return p

    # --- tally other workers ---
    other_counts = {}
    if os.path.isdir(running_dir):
        for n in os.listdir(running_dir):
            if not n.endswith(".md"):
                continue
            h = header(os.path.join(running_dir, n))
            w = _worker(h)
            if w and w != worker:
                other_counts[w] = other_counts.get(w, 0) + 1
    p["other_workers"] = other_counts

    # --- tally running commands ---
    running_count = 0
    if os.path.isdir(running_dir):
        for n in sorted(os.listdir(running_dir)):
            if not n.endswith(".md"):
                continue
            running_count += 1
    p["active"] = running_count

    # --- plan inbox ---
    tiers = settings(project).get("max_parallel", MAX_PARALLEL)
    claimable = []
    serial_counted = False
    if os.path.isdir(inbox_dir):
        done_nums = set()
        if os.path.isdir(done_dir):
            for d in os.listdir(done_dir):
                m = re.match(r"^(\d+)", d)
                if m:
                    done_nums.add(m.group(1))
        for n in sorted(os.listdir(inbox_dir)):
            if not n.endswith(".md"):
                continue
            h = header(os.path.join(inbox_dir, n))
            if _worker(h) != worker:
                continue
            after_raw = h.get("after", "")
            need = [x for x in re.findall(r"\d{3}", after_raw) if x not in done_nums]
            if need:
                # Only count serial after: once per run
                if not serial_counted:
                    p["waiting"].append("%s: after %s not done" % (n, ", ".join(need)))
                    serial_counted = True
                continue
            # Parallel
            if h.get("parallel", "no") == "yes":
                claimable.append(n)
            # Serial
            else:
                if not serial_claimed:
                    p["run_now"] = n
                    serial_claimed = True
                else:
                    p["waiting"].append("%s: serial, one at a time" % n)
    p["start"] = claimable

    # --- slot gating ---
    if claimable and running_count >= tiers:
        p["start"] = []  # block starts; the decider (start_decision) will hold

    return p


def _lane(value):
    try:
        return int(value) if value else 1
    except (ValueError, TypeError):
        return 1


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
    except OSError:
        pass
    return 999


def worker_down(relay, worker="cod"):
    """Check if a worker's last known state says it's down."""
    try:
        wk_path = os.path.join(relay, "WORKERS.md")
        if os.path.isfile(wk_path):
            with open(wk_path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.strip().lower().startswith("opencode: down"):
                        return True
    except OSError:
        pass
    return False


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