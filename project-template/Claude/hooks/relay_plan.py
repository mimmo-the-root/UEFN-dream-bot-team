#!/usr/bin/env python3
"""relay_plan.py - what the mailbox worker does at this poll (1.124.47). No AI judgement: a fixed rule.

  python Claude/hooks/relay_plan.py            prints one JSON line: close / start / run_now / waiting / active
  python Claude/hooks/relay_plan.py --worker opencode   the same plan for another worker (header `worker: opencode`;
                                               no header = cod). One mailbox, one folder set, one plan per worker;
                                               STOP stops all, STOP-<worker> stops one.

- close:   commands in running/ whose result is already in outbox/ -> the worker does the shared steps (tests, version,
           CHANGELOG, commit when the command asks for them), moves them to done/, updates HEARTBEAT.
- start:   commands of inbox/ to start NOW as background agents (parallel: yes), up to agents.max_parallel running at once,
           lowest number first, skipping those whose `after:` commands are not in done/ yet. The old limit of 5 is kept
           only when the setting is absent; `tiers` gives the model tier chosen per command from agents.tier_by_task_kind.
- run_now: one command without `parallel: yes`, run by the worker itself while the background agents go on; one at a time.
           A command that must wait for others says so with `after: 062, 070` in its header.
- waiting: commands held back and why (after: / slots full / a serial command waits for the others / lab permission block).
The worker starts every `start` command in the SAME message (several Agent calls side by side, run_in_background).
"""
import json, os, re, sys

MAX_PARALLEL = 5  # legacy fallback when agents.max_parallel is not configured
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


def plan(relay, project=None, worker="cod"):
    """The plan of ONE worker. Commands of another worker are not listed (only counted in `other_workers`)."""
    worker = (worker or "cod").strip().lower()
    if project is None:
        project = _project_for(relay)
    cfg = settings(project)
    max_parallel = cfg["max_parallel"]

    def ls(d):
        p = os.path.join(relay, d)
        return sorted(n for n in os.listdir(p) if n.endswith(".md")) if os.path.isdir(p) else []
    outbox = os.path.join(relay, "outbox")
    results = {num(n) for n in (os.listdir(outbox) if os.path.isdir(outbox) else []) if n.endswith(".result.md")}
    done = {num(n) for n in ls("done")}
    running = [n for n in ls("running") if _worker(header(os.path.join(relay, "running", n))) == worker]
    close = [n for n in running if num(n) in results]
    active = [n for n in running if num(n) not in results]
    out = {"close": close, "start": [], "run_now": None, "waiting": [], "active": active,
           "max_parallel": max_parallel, "lab_permission_block": cfg["lab_permission_block"], "tiers": {},
           "worker": worker, "other_workers": {}}
    for stop in ("STOP", "STOP-" + worker):
        if os.path.isfile(os.path.join(relay, stop)):
            out["waiting"].append("%s: nothing starts" % stop)
            return out
    free = max_parallel - len(active)
    serial_active = any(header(os.path.join(relay, "running", n)).get("parallel", "no") != "yes" for n in active)
    for n in ls("inbox"):
        h = header(os.path.join(relay, "inbox", n))
        if _worker(h) != worker:
            out["other_workers"][_worker(h)] = out["other_workers"].get(_worker(h), 0) + 1
            continue
        out["tiers"][n] = _tier(h, project)
        need = [x for x in re.findall(r"\d{3}", h.get("after", "")) if x not in done]
        if need:
            out["waiting"].append("%s: after %s" % (n, ",".join(need)))
            continue
        if h.get("approved") != "yes" and (h.get("risk") == "high" or h.get("needs_owner", "no").startswith("yes")):
            out["waiting"].append("%s: waits for the owner's approved: yes" % n)
            continue
        if cfg["lab_permission_block"] and h.get("lab_permission", "").lower() in ("off", "remove", "false", "no") and h.get("approved") != "yes":
            out["waiting"].append("%s: lab permission block is on, needs the owner's approved: yes" % n)
            continue
        if h.get("parallel", "no") == "yes":
            if free > 0:
                out["start"].append(n)
                free -= 1
            else:
                out["waiting"].append("%s: %d running, slots full" % (n, max_parallel))
        else:
            if not serial_active and out["run_now"] is None:
                out["run_now"] = n   # the worker runs it itself; the background agents go on meanwhile
            else:
                out["waiting"].append("%s: serial, one at a time" % n)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    who = "cod"
    if "--worker" in args:
        i = args.index("--worker")
        who = args[i + 1] if i + 1 < len(args) else "cod"
        del args[i:i + 2]
    print(json.dumps(plan(os.path.join(args[0] if args else ROOT, "Claude", "relay"), worker=who)))
