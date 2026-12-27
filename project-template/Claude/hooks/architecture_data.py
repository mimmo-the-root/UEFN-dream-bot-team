#!/usr/bin/env python3
"""Data behind the Architecture page (Claude/hooks/agent-console-flow.html).

architecture.json (next to this file) says WHAT exists and how it is wired (columns, nodes, flows).
This module adds what is true right now, read from the files the kit already writes:
  - registry: agents, skills, hooks (from settings.json), commands, MCP toolsets, providers, second brain
  - tracks:   what is running in parallel (relay commands, roadmap tasks, Cod session, orchestrator),
              rebuilt from the logs; every event names the node it touched, so the page can draw
              the line from node to node in the order it really happened.
Nothing here writes anything. Every source is optional: a missing file just means fewer events.
CLI: python architecture_data.py [claude_dir] [window_seconds]   (prints the payload as JSON)
"""
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import log_archive  # noqa: E402  (T-844: archived days + live file)


def _read(path, default=""):
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return default


def _tail_lines(path, n=3000):
    return [ln.rstrip("\r\n") for ln in log_archive.tail(path, n)]


def _jsonl(path, n=3000):
    out = []
    for ln in _tail_lines(path, n):
        ln = ln.strip()
        if ln.startswith("{"):
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
    return out


def watchdog_last_lines(claude_dir):
    """Newest decision line per worker, in a stable order, for the Architecture node."""
    path = os.path.join(claude_dir, "logs", "watchdog-decisions.jsonl")
    by_worker = {}
    for r in _jsonl(path, 4000):
        w = str(r.get("worker") or "").strip()
        if w:
            by_worker[w] = r
    order = [w for w in ("cod", "opencode") if w in by_worker]
    order += sorted(w for w in by_worker if w not in order)
    return [{"worker": w, "ts": int(by_worker[w].get("ts") or 0),
             "inbox_count": int(by_worker[w].get("inbox_count") or 0),
             "running_count": int(by_worker[w].get("running_count") or 0),
             "ready_count": int(by_worker[w].get("ready_count") or 0),
             "decision": str(by_worker[w].get("decision") or ""),
             "reason": str(by_worker[w].get("reason") or "")[:300]} for w in order]


def _epoch_iso(s):
    """'2026-11-24T00:09:56.16Z' -> epoch (UTC)."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})", s or "")
    if not m:
        return None
    import calendar
    return calendar.timegm(tuple(int(x) for x in m.groups()) + (0, 0, 0))


def _epoch_local(s):
    """'2026-11-24 21:45:27' -> epoch (local time, as the kit logs write it)."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?", s or "")
    if not m:
        return None
    p = [int(x) if x else 0 for x in m.groups()]
    try:
        return time.mktime((p[0], p[1], p[2], p[3], p[4], p[5], 0, 0, -1))
    except (OverflowError, ValueError):
        return None


def load_map(path=None):
    return json.loads(_read(path or os.path.join(HERE, "architecture.json"), "{}") or "{}")


def _frontmatter_desc(path):
    txt = _read(path)
    m = re.search(r"^description:\s*(.+)$", txt, re.M)
    return (m.group(1).strip().strip("\"'") if m else "")[:160]


def _dirs(claude_dir, sub):
    proj = os.path.dirname(os.path.abspath(claude_dir))
    home = os.path.expanduser("~")
    return [(os.path.join(proj, ".claude", sub), "project"), (os.path.join(home, ".claude", sub), "user")]


def _md_names(d):
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(d, "*.md")))


def registry(claude_dir):
    reg = {}
    # agents: project + user folder, union by name
    ag = {}
    for d, where in _dirs(claude_dir, "agents"):
        for n in _md_names(d):
            ag.setdefault(n, {"name": n, "where": [], "desc": _frontmatter_desc(os.path.join(d, n + ".md"))})
            ag[n]["where"].append(where)
    reg["agents"] = sorted(ag.values(), key=lambda a: a["name"])
    sk = {}
    for d, where in _dirs(claude_dir, "skills"):
        for p in glob.glob(os.path.join(d, "*", "SKILL.md")):
            n = os.path.basename(os.path.dirname(p))
            sk.setdefault(n, {"name": n, "where": [], "desc": _frontmatter_desc(p)})
            sk[n]["where"].append(where)
    reg["skills"] = sorted(sk.values(), key=lambda a: a["name"])
    cm = {}
    for d, where in _dirs(claude_dir, "commands"):
        for n in _md_names(d):
            cm[n] = {"name": n, "where": where}
    reg["commands"] = sorted(cm.values(), key=lambda a: a["name"])
    # hooks from settings.json
    hooks = []
    try:
        st = json.loads(_read(os.path.join(os.path.dirname(os.path.abspath(claude_dir)), ".claude", "settings.json"), "{}") or "{}")
    except ValueError:
        st = {}
    for ev, arr in (st.get("hooks") or {}).items():
        for e in arr or []:
            for h in e.get("hooks", []):
                cmd = h.get("command", "")
                m = re.findall(r"[\w.-]+\.(?:py|ps1|sh|cmd)", cmd)
                hooks.append({"event": ev, "matcher": e.get("matcher", ""), "script": m[0] if m else cmd[:40]})
    reg["hooks"] = hooks
    # MCP toolsets: counts from the explore ledger
    cnt, last = {}, {}
    for r in _jsonl(os.path.join(claude_dir, "logs", "explore-ledger.jsonl"), 6000):
        t = r.get("toolset") or "?"
        cnt[t] = cnt.get(t, 0) + 1
        last[t] = r.get("d", "") + " " + r.get("t", "")
    known = []
    try:
        known = list((json.loads(_read(os.path.join(HERE, "mcp-known-tools.json"), "{}") or "{}").get("toolsets") or {}))
    except (ValueError, AttributeError):
        known = []
    names = sorted(set(cnt) | set(known))
    reg["toolsets"] = [{"name": n, "calls": cnt.get(n, 0), "last": last.get(n, "")} for n in names]
    # providers
    chain = []
    m = re.findall(r"chain=([\w,.-]+)", _read(os.path.join(claude_dir, "logs", "start-router.log")))
    if m:
        chain = m[-1].split(",")
    reg["providers"] = chain
    # second brain
    bl = [l for l in _tail_lines(os.path.join(claude_dir, "logs", "console-start.log"), 400) if " brain:" in l]
    reg["brain"] = {
        "status": (bl[-1].split("brain:", 1)[1].strip() if bl else "unknown"),
        "agents": [a["name"] for a in reg["agents"] if a["name"].startswith("second-brain")],
        "skills": [s["name"] for s in reg["skills"] if s["name"].startswith("second-brain")],
        "hooks": sorted({h["script"] for h in hooks if h["script"].startswith("brain")}),
    }
    return reg


def _relay_header(path):
    h = {}
    for ln in _tail_lines(path, 60)[:0] or _read(path).splitlines()[:14]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            if re.match(r"^[a-z_]+$", k.strip()):
                h[k.strip()] = v.strip()
    return h


def opencode_last_progress(claude_dir):
    """Epoch of the last time OpenCode's token counters moved (heartbeats written by the watchdog repeat the same numbers while it is frozen), 0 = never."""
    last, prev = 0, None
    for r in _jsonl(os.path.join(claude_dir, "plan", "telemetry", "events.jsonl"), 1500):
        if r.get("event") != "worker_heartbeat" or r.get("worker") != "opencode" or r.get("source") == "watchdog":
            continue
        t, cur = _epoch_iso(r.get("ts", "")), (r.get("tokens_in"), r.get("tokens_out"), r.get("last_msg_ts"))
        if t and (prev is None or cur != prev or cur == (None, None, None)):
            last = max(last, t)
        if r.get("last_msg_ts"):
            last = max(last, int(r["last_msg_ts"]))   # the newest message in OpenCode's own storage
        prev = cur
    return last


def cod_last_activity(claude_dir):
    return max([r.get("ts") for r in _jsonl(os.path.join(claude_dir, "logs", "cod-activity.jsonl"), 80) if isinstance(r.get("ts"), (int, float))] or [0])


def progress_last(claude_dir, worker, now, window=600):
    """Epoch of the newest progress beat (tools/progress_beat.py, logs/progress.jsonl) of `worker` younger than `window` seconds, 0 = none."""
    ts = [r.get("ts") for r in _jsonl(os.path.join(claude_dir, "logs", "progress.jsonl"), 80)
          if r.get("event") == "progress" and r.get("worker") == worker and isinstance(r.get("ts"), (int, float)) and 0 <= now - r["ts"] <= window]
    return max(ts or [0])


AGENT_NODES = {"coder": "coder", "coder-prep": "coder", "intent-gate": "reviewers", "intent-reviewer": "reviewers",
               "compliance-reviewer": "reviewers", "planner-docs": "planner_docs"}
AGENT_RUN_SECONDS = 1800   # a started sub-agent with no SubagentStop counts as running this long after its last row
SILENT_SECONDS = 180       # a running package quiet this long is "waiting for the model"
GUARDIAN_STALL_SECONDS = 900
ACTOR_NAMES = {"cod": "Cod", "opencode": "OpenCode"}


def running_agents(claude_dir, now):
    """T-853: sub-agents started and not yet ended (SubagentStart / agent fields of a tool call, SubagentStop ends them)."""
    live = {}
    for r in _jsonl(os.path.join(claude_dir, "logs", "cod-activity.jsonl"), 1500):
        name, t = r.get("agent"), r.get("ts")
        if not name or not r.get("agent_id") or not isinstance(t, (int, float)):
            continue
        if r.get("event") == "SubagentStop":
            live.pop(r["agent_id"], None)
        else:
            a = live.setdefault(r["agent_id"], {"id": r["agent_id"], "name": name, "pkg": "", "since": int(t), "t": 0})
            a["t"], a["pkg"] = int(t), r.get("pkg") or a["pkg"]
    return [a for a in live.values() if 0 <= now - a["t"] <= AGENT_RUN_SECONDS]


def _relay_lib():
    try:
        import relay_lease
        return relay_lease
    except Exception:
        return None


def running_packages(claude_dir, now):
    """T-853: one row per package in relay/running: actor, task, sub-agents, model and state (working / waiting / paused / blocked / stopped) with the reason."""
    relay = os.path.join(claude_dir, "relay")
    lib = _relay_lib()
    rows = _jsonl(os.path.join(claude_dir, "logs", "cod-activity.jsonl"), 1500)
    agents = running_agents(claude_dir, now)
    models = {}
    for r in _jsonl(os.path.join(claude_dir, "logs", "router-calls.jsonl"), 1500):
        if r.get("pkg") and r.get("model"):
            models[str(r["pkg"]).lower().replace("pkg-", "")] = str(r["model"])
    runs = dict(re.findall(r"^--- [\d-]+ [\d:]+ (\S+) (\S+) ---\s*$", "\n".join(_tail_lines(os.path.join(claude_dir, "logs", "cod-run.log"), 3000)), re.M))
    out = []
    for path in sorted(glob.glob(os.path.join(relay, "running", "*.md"))):
        base = os.path.splitext(os.path.basename(path))[0]
        m = re.match(r"(\d{3,}[a-z]?)-", base)
        if not m:
            continue
        num = m.group(1)
        head = _relay_header(path)
        worker = "opencode" if head.get("worker") == "opencode" else "cod"
        lease = {}
        try:
            lease = json.loads(_read(os.path.join(relay, "lease", num + ".json"), "{}") or "{}")
        except ValueError:
            pass
        ids = (base, "pkg-" + num, num)
        seen = [r["ts"] for r in rows if r.get("pkg") in ids and isinstance(r.get("ts"), (int, float))]
        moved = (lease.get("cursor") or {}).get("moved_at")
        try:
            since = os.path.getmtime(path)
        except OSError:
            since = now
        last = int(max(seen + [moved or 0, lease.get("claimed_at") or 0]) or since)
        silent = max(0, int(now - last))
        task = re.search(r"T-\d+", head.get("title", ""))
        blocked = next(("%s %s" % (k, v) for k, v in (lease.get("rows") or {}).items() if str(v).startswith("Blocked")), "")
        busy = lib.busy_runs(claude_dir, base)[0] if lib else 0
        until = float(lease.get("lease_until") or 0)
        if not lease:
            state, why = "stopped", "no lease: nobody holds this package"
        elif until and until < now:
            state, why = "stopped", "lease ran out %d min ago" % ((now - until) // 60)
        elif busy:
            state, why = "paused", "provider paused (529): no free model could answer, %d run%s in a row" % (busy, "" if busy == 1 else "s")
        elif blocked:
            state, why = "blocked", blocked
        elif silent >= SILENT_SECONDS:
            state, why = "waiting", "waiting for the model (silent %d min)" % (silent // 60)
        else:
            state, why = "working", ""
        out.append({"pkg": "pkg-" + num, "cmd": num, "base": base, "task": task.group(0) if task else "", "title": head.get("title", base),
                    "worker": worker, "state": state, "why": why[:200], "last": last,
                    "model": models.get(num) or head.get("model", "") or runs.get(base, ""),
                    "agents": sorted({a["name"] for a in agents if a["pkg"] in ids})})
    return out


def package_line(p):
    """The one line shown for a running package: actor, package, sub-agent, model, then why it waits or stopped."""
    bits = [ACTOR_NAMES[p["worker"]], p["pkg"] + (" " + p["task"] if p["task"] else "")]
    if p["agents"]:
        bits.append("sub-agent " + ", ".join(p["agents"]))
    bits.append("model " + (p["model"] or "not reported"))
    bits.append(p["why"] or "working")
    return " · ".join(bits)


def guardian_state(claude_dir, now):
    """(badge, alert, failed steps {name: result}, last beat) from logs/pipeline-guardian.json; all empty when the guardian never ran here."""
    try:
        g = json.loads(_read(os.path.join(claude_dir, "logs", "pipeline-guardian.json"), "") or "null")
        ts = float(g["ts"])
        interval = float(g.get("interval_min") or 5)
    except (ValueError, TypeError, KeyError, AttributeError):
        return "", "", {}, 0
    failed = {str(s.get("name")): str(s.get("result")) for s in g.get("steps") or []
              if isinstance(s, dict) and not str(s.get("result", "")).startswith(("ok", "skipped"))}
    age = now - ts
    alert = ""
    if age > max(GUARDIAN_STALL_SECONDS, interval * 180):
        alert = "guardian stalled: no heartbeat for %d min" % (age // 60)
    badge = "cycle %s · %s" % (g.get("cycle", "?"), g.get("status", "?"))
    return badge, alert, failed, int(ts)


def keeper_lines(claude_dir):
    """Lines written by the relay keeper (relay_lease.py) in plan/PROBLEMS-FROM-COD.md: [(epoch, text)]."""
    out = []
    for ln in _tail_lines(os.path.join(claude_dir, "plan", "PROBLEMS-FROM-COD.md"), 300):
        m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \| relay-keeper \| ([^|]+)", ln)
        if m:
            out.append((_epoch_local(m.group(1)) or 0, m.group(2).strip()))
    return out


def failures(claude_dir, now, packages):
    """T-853: {node: reason} for what stopped or failed, so it shows on the actor instead of nowhere."""
    out = {}

    def add(node, text):
        out[node] = (out[node] + " | " if node in out else "") + text
    for p in packages:
        if p["state"] in ("paused", "blocked", "stopped"):
            add(p["worker"], "%s %s" % (p["pkg"], p["why"]))
            if p["state"] == "paused":
                add("free", "%s %s" % (p["pkg"], p["why"]))
            if p["state"] == "stopped":
                add("relay_keeper", "%s %s" % (p["pkg"], p["why"]))
    badge, alert, failed, _ = guardian_state(claude_dir, now)
    if alert:
        add("guardian", alert)
    for name, res in failed.items():
        add("guardian", "%s failed: %s" % (name, res[:100]))
        add({"orchestrate": "orchestrator", "watchdog": "watchdog", "pm_routine": "pm", "dc_auto": "directors_cut"}.get(name, "guardian"),
            "%s failed: %s" % (name, res[:100]))
    tail = _tail_lines(os.path.join(claude_dir, "logs", "orchestrator.log"), 1)
    if tail and "roadmap locked" in tail[-1]:
        add("orchestrator", "roadmap locked: nothing was done")
        add("plan", "roadmap locked")
    return out


def events(claude_dir, now, since):
    ev = []
    t0 = now - since

    def add(t, node, track, text, title="", executor=""):
        if t is not None and t >= t0:
            ev.append({"t": int(t), "node": node, "track": track, "text": text[:160], "title": title, "executor": executor})

    logs = os.path.join(claude_dir, "logs")
    real_last = {"cod": cod_last_activity(claude_dir), "opencode": opencode_last_progress(claude_dir)}
    alias = {}
    for ln in _tail_lines(os.path.join(logs, "task-status.log"), 600):
        m = re.match(r"(\S+ \S+) (T-\d+) -> (.*)", ln)
        if m:
            p = re.search(r"package (\d+)", m.group(3))
            if p:
                alias[p.group(1)] = m.group(2)
    for ln in _tail_lines(os.path.join(logs, "task-status.log"), 600):
        m = re.match(r"(\S+ \S+) (T-\d+) -> (.*)", ln)
        if m:
            p = re.search(r"package (\d+)", m.group(3))
            tr = "cmd-" + p.group(1) if p else next(("cmd-" + k for k, v in alias.items() if v == m.group(2)), "task-" + m.group(2))
            add(_epoch_local(m.group(1)), "plan", tr, m.group(2) + " " + m.group(3), executor="Roadmap")
    # relay files
    for state in ("inbox", "running", "done", "outbox", "later"):
        for p in glob.glob(os.path.join(claude_dir, "relay", state, "*.md")):
            b = os.path.basename(p)
            m = re.match(r"(\d{3,}[a-z]?)-([\w-]+?)(?:\.result|\.followup)?\.md$", b)
            if not m or b.startswith("HEARTBEAT"):
                continue
            cid, slug = m.group(1), m.group(2)
            try:
                t = os.path.getmtime(p)
            except OSError:
                continue
            w = (_relay_header(p).get("worker") or "cod") if state != "outbox" else ""
            wn = "opencode" if w == "opencode" else "cod"
            tr = "cmd-" + cid
            title = slug.replace("-", " ")
            ex = {"opencode": "OpenCode", "cod": "Cod"}[wn]
            if state == "inbox":
                add(t - 1, "planner", tr, "the planner writes command " + cid, title, ex)
                add(t, "relay", tr, "command " + cid + " queued", title, ex)
            elif state == "running":
                add(t, "relay", tr, "command " + cid + " picked up", title, ex)
                add(t + 1, wn, tr, ex + " works on " + cid, title, ex)
                if real_last.get(wn, 0) >= t:   # "working" only at the moment the worker really did something
                    add(real_last[wn], wn, tr, "working", title, ex)
            elif state == "done":
                add(t, "relay", tr, "command " + cid + " closed", title, ex)
            elif state == "outbox":
                add(t, "relay", tr, "result " + cid + " written", title)
    # Cod's own tool calls (cod_activity.py): every call starts at the Cod node; MCP calls go through the guard, the server and the toolset
    for r in _jsonl(os.path.join(logs, "cod-activity.jsonl"), 600):
        t, tool = r.get("ts"), str(r.get("tool") or "")
        if not isinstance(t, (int, float)) or r.get("event") not in ("PostToolUse", "SubagentStart", "SubagentStop"):
            continue
        name, track = str(r.get("agent") or ""), "session"
        num = re.match(r"(?:pkg-)?(\d{3,}[a-z]?)(?:-|$)", str(r.get("pkg") or ""))
        if num:
            track = "cmd-" + num.group(1)
        if name and (r.get("agent_id") or r.get("event") != "PostToolUse"):
            what = {"SubagentStart": "starts", "SubagentStop": "ends"}.get(r.get("event"), "uses " + (tool or "a tool"))
            for node in ("agents", AGENT_NODES.get(name)):
                if node:
                    add(t, node, track, "agent %s %s" % (name, what), executor="Cod")
            if not tool.startswith("mcp__"):
                continue
        elif r.get("event") != "PostToolUse":
            continue
        add(t - 0.4, "cod", "session", "Cod: " + (tool or "tool"), "Claude Code session", "Cod")
        if tool.startswith("mcp__"):
            add(t - 0.3, "hook_pre", "session", "MCP guard: " + tool[5:60], "Claude Code session", "Cod")
            add(t - 0.2, "mcp", "session", tool[5:60], "Claude Code session", "Cod")
            add(t - 0.1, "toolsets", "session", tool[5:60], "Claude Code session", "Cod")
        elif r.get("agent"):
            add(t - 0.1, "agents", "session", "agent " + r["agent"], "Claude Code session", "Cod")
            if AGENT_NODES.get(r["agent"]):
                add(t - 0.1, AGENT_NODES[r["agent"]], "session", "agent " + r["agent"], "Claude Code session", "Cod")
        elif r.get("skill"):
            add(t - 0.1, "skills", "session", "skill " + r["skill"], "Claude Code session", "Cod")
    # Claude Code session (hooks log)
    for r in _jsonl(os.path.join(logs, "agent-console.jsonl"), 800):
        add((_epoch_iso(r.get("ts", "")) or 0) - 0.1 if _epoch_iso(r.get("ts", "")) else None, "cod", "session", "Cod", "Claude Code session", "Cod")
        add(_epoch_iso(r.get("ts", "")), "agents", "session", "%s %s: %s" % (r.get("event", ""), r.get("agent", ""), r.get("desc", "")), "Claude Code session", "Cod")
    for r in _jsonl(os.path.join(logs, "agent-console-mcp.jsonl"), 800):
        t = _epoch_iso(r.get("ts", ""))
        add(t, "hook_pre", "session", "MCP guard: " + str(r.get("label", ""))[:60], "Claude Code session", "Cod")
        add(t, "mcp", "session", "%s %s" % (r.get("event", ""), str(r.get("label", ""))[:60]), "Claude Code session", "Cod")
        add(t, "toolsets", "session", str(r.get("label", ""))[:60], "Claude Code session", "Cod")
    for r in _jsonl(os.path.join(logs, "explore-ledger.jsonl"), 800):
        add(_epoch_local((r.get("d", "") + " " + r.get("t", "")).strip()), "toolsets", "session", "%s.%s %s" % (r.get("toolset", ""), r.get("tool", ""), r.get("r", "")), "Claude Code session", "Cod")
    # router: one call line per request, in the project log or the router's own home
    router_home = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
    seen_paths = set()
    for rp in (os.environ.get("DREAM_ROUTER_CALLS", ""), os.path.join(logs, "router-calls.jsonl"),
               os.path.join(router_home, "router-calls.jsonl")):
        if not rp or rp in seen_paths:
            continue
        seen_paths.add(rp)
        for r in _jsonl(rp, 2000):
            model = str(r.get("model") or r.get("agent") or "?")
            rtr = str(r.get("track") or "")
            if rtr in ("", "session") and r.get("pkg"):
                rtr = "cmd-" + str(r["pkg"])
            add(_epoch_iso(str(r.get("ts", ""))), "router", rtr or "session",
                "router call via " + model[:100] + (" (agent %s)" % r["agent"] if r.get("agent") and r.get("agent") != model else ""), model[:80], "Router")
    # T-219: the package path (assigned > worker heartbeat provider > gate > integration > release) from plan/telemetry/events.jsonl
    for r in _jsonl(os.path.join(claude_dir, "plan", "telemetry", "events.jsonl"), 1500):
        t, kind = _epoch_iso(str(r.get("ts", ""))), r.get("event")
        pkg = str(r.get("pkg") or r.get("cmd") or "").lower().replace("pkg-", "").replace("cmd-", "")
        if t is None or not pkg:
            continue
        tr, w = "cmd-" + pkg, ("opencode" if r.get("worker") == "opencode" else "cod")
        ex = {"opencode": "OpenCode", "cod": "Cod"}[w]
        if kind == "assigned":
            add(t - 0.3, "planner", tr, "the planner writes package " + pkg, "", ex)
            add(t - 0.2, "orchestrator", tr, "the orchestrator assigns package %s to %s" % (pkg, ex), "", ex)
            add(t - 0.1, "relay", tr, "relay hands package " + pkg + " out", "", ex)
            add(t, w, tr, "%s takes package %s" % (ex, pkg), "", ex)
        elif kind == "worker_heartbeat" and r.get("provider"):
            prov, model = str(r.get("provider")), str(r.get("model") or "?")
            add(t - 0.2, w, tr, "working", "", ex)
            if prov in ("router", "dream-router"):
                add(t - 0.1, "router", tr, "router call via " + model[:100], "", ex)
            free = r.get("free") is not False and prov not in ("anthropic", "claude-plan")
            add(t, "free" if free else "paid", tr, "%s / %s" % (prov, model[:80]), "", ex)
        elif kind == "gate":
            add(t, "gate", tr, "gate passed for package " + pkg, "", ex)
        elif kind == "integration":
            add(t, "integ", tr, "package %s integrated %s" % (pkg, str(r.get("sha") or "")[:12]), "", ex)
        elif kind == "release":
            add(t, "release_notes", tr, "package %s released %s" % (pkg, str(r.get("sha") or "")[:12]), "", ex)
    # pipeline: orchestrator + guardian (collapse repeated lines)
    for t, text in keeper_lines(claude_dir):
        add(t, "relay_keeper", "pipeline", text, "Relay keeper", "Relay keeper")
    for fn, node in (("orchestrator.log", "orchestrator"), ("pipeline-guardian.log", "guardian")):
        prev = None
        for ln in _tail_lines(os.path.join(logs, fn), 400):
            m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})?)\s*\|?\s*(.*)", ln)
            if not m:
                continue
            body = re.sub(r"\d+", "#", m.group(2))[:70]
            if body == prev:
                continue
            prev = body
            add(_epoch_local(m.group(1)), node, "pipeline", m.group(2), "Orchestrator cycle", "Orchestrator")
    ev.sort(key=lambda e: e["t"])
    return ev


def _has_open_relay_task(claude_dir):
    """Check if there are any running relay tasks (open .md files in running/ directory)."""
    rl = os.path.join(claude_dir, "relay", "running")
    if not os.path.isdir(rl):
        return False
    running_files = glob.glob(os.path.join(rl, "*.md"))
    # Count non-.gitkeep files as open tasks
    return len([f for f in running_files if f.endswith(".md") and not f.endswith(".gitkeep")]) > 0

def tracks(ev, now, window=180, has_open_task=None, limit=12):
    by = {}
    for e in ev:
        by.setdefault(e["track"], []).append(e)
    out = []
    for tid, es in by.items():
        path = []
        for e in es:
            if not path or path[-1] != e["node"]:
                path.append(e["node"])
        last = es[-1]["t"]
        age = now - last
        # Active if: has recent activity within window OR has an open relay task
        is_active = age < window   # a package sitting in running/ is NOT activity (owner 2026-11-25: idle workers lit up the whole map)
        title = next((e["title"] for e in reversed(es) if e["title"]), tid)
        ex = next((e["executor"] for e in reversed(es) if e["executor"] and e["executor"] != "Roadmap"), "") or next((e["executor"] for e in reversed(es) if e["executor"]), "")
        out.append({"id": tid, "title": title, "executor": ex, "first": es[0]["t"], "last": last,
                    "state": "active" if is_active else ("recent" if age < 1800 else "closed"),
                    "path": path[-14:], "events": es[-40:],
                    "router_calls": sum(1 for e in es if e["node"] == "router"),
                    "last_activity": last})
    out.sort(key=lambda t: -t["last"])
    return out[:limit]


def sla_benched(now):
    """T-199: free providers the router benched for a high error rate (sla-bench.json in the router home), with their rate."""
    router_home = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
    try:
        with open(os.path.join(router_home, "sla-bench.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        return sorted(({"provider": p, "rate": v.get("rate"), "requests": v.get("requests"), "left_s": int(float(v.get("until", 0)) - now)}
                       for p, v in data.items() if isinstance(v, dict) and float(v.get("until", 0)) > now), key=lambda r: r["provider"])
    except (OSError, ValueError, TypeError, AttributeError):
        return []


def live_models(claude_dir, now, window=600):
    """Providers and models really in use right now, from the worker heartbeats in plan/telemetry/events.jsonl.
    Row: {"event":"worker_heartbeat","ts":ISO,"worker":"opencode","cmd":"330","provider":"nvidia","model":"minimax-m3.1","free":true,"tokens_in":N,"tokens_out":N,"tokens_cache":N};
    a {"event":"worker_end","worker","cmd"} row closes that worker's command. A model is live when its newest heartbeat is at most `window` seconds old."""
    latest, moved, prevtok = {}, {}, {}
    for r in _jsonl(os.path.join(claude_dir, "plan", "telemetry", "events.jsonl"), 1500):
        ev, t = r.get("event"), _epoch_iso(r.get("ts", ""))
        if not t or r.get("source") == "watchdog":
            continue
        if ev == "worker_end":
            for k in [k for k, v in latest.items() if v["worker"] == r.get("worker") and v["cmd"] == str(r.get("cmd", ""))]:
                del latest[k]
        elif ev == "worker_heartbeat" and r.get("provider"):
            key = (r.get("worker"), r.get("provider"), r.get("model"))
            tok = (r.get("tokens_in"), r.get("tokens_out"), r.get("last_msg_ts"))
            if key not in prevtok or tok != prevtok[key] or tok == (None, None, None):
                moved[key] = t           # counters moved (or none reported): a real sign of work
            prevtok[key] = tok
            latest[key] = {
                "worker": r.get("worker") or "?", "provider": r.get("provider"), "model": r.get("model") or "?", "cmd": str(r.get("cmd", "")),
                "free": (r.get("free") is not False) and str(r.get("provider")) not in ("anthropic", "claude-plan"), "t": t, "tokens_in": r.get("tokens_in") or 0, "tokens_out": r.get("tokens_out") or 0, "tokens_cache": r.get("tokens_cache") or 0}
    out = []
    for k, v in latest.items():
        if 0 <= now - v["t"] <= window and now - moved.get(k, v["t"]) <= 300:   # heartbeat fresh AND tokens moved in the last 5 min
            v = dict(v); v["age"] = int(now - v["t"]); out.append(v)
    ft = {}
    try:
        for x in (json.loads(_read(os.path.join(claude_dir, "community", "free-tokens.json"), "{}") or "{}").get("by_provider") or []):
            ft[(x.get("provider"), x.get("model"))] = x
    except (ValueError, AttributeError):
        pass
    for v in out:
        x = ft.get((v["provider"], v["model"]))
        if x:
            v["today"] = x.get("tokens_today") or ((x.get("tokens_in") or 0) + (x.get("tokens_out") or 0))
    return sorted(out, key=lambda v: v["age"])


def _get_agent_inuse_window(claude_dir):
    """Read agent_inuse_window setting from kit-settings.json, defaulting to 180 seconds."""
    try:
        cfg_path = os.path.join(claude_dir, "config", "kit-settings.json")
        if os.path.isfile(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("agents", {}).get("agent_inuse_window", 180)
    except Exception:
        pass
    return 180

STALL_ALERT_SECONDS = 600   # a worker silent this long while the roadmap still has work gets a red alert


def activity_now(claude_dir, now, window=300):
    """Agents and skills used in the last `window` seconds, from the rows cod_activity.py writes (fields agent / skill)."""
    ag, sk = {}, {}
    for r in _jsonl(os.path.join(claude_dir, "logs", "cod-activity.jsonl"), 1500):
        t = r.get("ts")
        if not isinstance(t, (int, float)) or not (0 <= now - t <= window):
            continue
        for fld, store in (("agent", ag), ("skill", sk)):
            if r.get(fld) and not (fld == "agent" and r.get("agent_id")):   # rows with an id: running_agents decides
                store[r[fld]] = max(store.get(r[fld], 0), int(t))
    for a in running_agents(claude_dir, now):
        ag[a["name"]] = max(ag.get(a["name"], 0), a["t"])
    mk = lambda d: sorted(({"name": k, "t": v, "age": int(now - v)} for k, v in d.items()), key=lambda x: x["age"])
    return mk(ag), mk(sk)


def router_live_models(claude_dir, now, window=300):
    """Free models called through the router in the last `window` seconds (the paid claude-plan is not counted)."""
    seen = {}
    router_home = os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")
    for rp in (os.environ.get("DREAM_ROUTER_CALLS", ""), os.path.join(claude_dir, "logs", "router-calls.jsonl"), os.path.join(router_home, "router-calls.jsonl")):
        if not rp:
            continue
        for r in _jsonl(rp, 2000):
            m, t = str(r.get("model") or ""), _epoch_iso(str(r.get("ts", "")))
            if not m or m.startswith("claude-plan") or t is None or not (0 <= now - t <= window):
                continue
            seen[m] = max(seen.get(m, 0), t)
    return sorted(({"worker": "router", "provider": m.split("/")[0], "model": m, "free": True, "t": t, "age": int(now - t), "cmd": ""} for m, t in seen.items()), key=lambda v: v["age"])


def worker_alerts(claude_dir, now, todo, inprog):
    """Red alert text for Cod and OpenCode when they have gone quiet while the roadmap still has open work ('' = fine)."""
    out = {"cod": "", "opencode": ""}
    if todo + inprog <= 0:
        return out
    rows = _jsonl(os.path.join(claude_dir, "logs", "cod-activity.jsonl"), 50)
    last = max([r.get("ts") for r in rows if isinstance(r.get("ts"), (int, float))] or [0])
    age = now - last if last else None
    if age is None or age > STALL_ALERT_SECONDS:
        out["cod"] = ("Cod has been silent for %d min" % (age // 60) if age is not None else "Cod has no recorded activity") + " while %d tasks are open" % (todo + inprog)
    try:
        hb = os.path.getmtime(os.path.join(claude_dir, "relay", "outbox", "HEARTBEAT-opencode.md"))
    except OSError:
        hb = 0
    oc_work = any(_relay_header(p).get("worker") == "opencode" for st in ("inbox", "running") for p in glob.glob(os.path.join(claude_dir, "relay", st, "*.md")))
    # a package in running/ means OpenCode is inside one long turn (it only touches the heartbeat between turns): allow 30 min
    oc_running = any(_relay_header(p).get("worker") == "opencode" for p in glob.glob(os.path.join(claude_dir, "relay", "running", "*.md")))
    if oc_work and (not hb or now - hb > (3 * STALL_ALERT_SECONDS if oc_running else STALL_ALERT_SECONDS)):
        out["opencode"] = ("OpenCode has been silent for %d min" % ((now - hb) // 60) if hb else "OpenCode has no heartbeat") + " with packages waiting"
    # tokens frozen: with a package running, OpenCode's own token counters (read by the watchdog) not moving for 20 min = stuck
    # (typically a permission prompt waiting in its window), even when the heartbeat file looks fresh
    if oc_running and not out["opencode"]:
        beats = [r for r in _jsonl(os.path.join(claude_dir, "plan", "telemetry", "events.jsonl"), 600) if r.get("event") == "worker_heartbeat" and r.get("worker") == "opencode"]
        if len(beats) >= 3:
            cur = (beats[-1].get("tokens_in"), beats[-1].get("tokens_out"), beats[-1].get("last_msg_ts"))
            since = None
            for r in reversed(beats):
                if (r.get("tokens_in"), r.get("tokens_out"), r.get("last_msg_ts")) != cur:
                    break
                since = _epoch_iso(r.get("ts", ""))
            if since and now - since >= 1200 and now - (_epoch_iso(beats[-1].get("ts", "")) or 0) < 900:
                out["opencode"] = "OpenCode token counters have not moved for %d min with a package running: probably waiting for a permission in its window" % ((now - since) // 60)
    return out


def _get_agent_use_window(claude_dir):
    """agents.inuse_window in kit-settings.json: seconds an agent without a heartbeat or open task still counts as in use (default 1800)."""
    try:
        with open(os.path.join(claude_dir, "config", "kit-settings.json"), "r", encoding="utf-8") as f:
            v = json.load(f).get("agents", {}).get("inuse_window", 1800)
        return int(v) if int(v) > 0 else 1800
    except Exception:
        return 1800


def agents_inuse(ev, now, window=1800, has_open_task=False):
    """Per agent: {"in_use": bool, "last": epoch of its last activity}. An agent whose newest start has no later stop is in use while it started
    within `window`, OR its track shows a heartbeat (any event newer than `window`), OR a relay task is open. Otherwise it only shows its last activity."""
    out = {}
    track_last = {}
    for e in ev:
        track_last[e["track"]] = max(track_last.get(e["track"], 0), e["t"])
    for e in ev:
        m = re.match(r"^(start|stop) (\S+):", e.get("text") or "")
        if not m or e["node"] != "agents":
            continue
        name = m.group(2)
        o = out.setdefault(name, {"in_use": False, "last": 0, "_open": False, "_track": e["track"]})
        o["last"] = max(o["last"], e["t"])
        o["_open"] = m.group(1) == "start"
        o["_track"] = e["track"]
    for o in out.values():
        recent = now - o["last"] < window
        beat = now - track_last.get(o.pop("_track"), 0) < window
        o["in_use"] = bool(o.pop("_open") and (recent or beat or has_open_task))
    return out


def pipeline_roles(claude_dir, now):
    """The PM, Director's Cut and Auditor have no process of their own: the pipeline guardian runs them
    (pm_routine, dc_auto; the Auditor is called by dc_auto). Their live state is the last guardian line per step
    plus the files the roles use. Returns {node: {"badge", "last"}}; every key always has a badge."""
    claude_dir = os.path.abspath(claude_dir)
    tools = os.path.join(claude_dir, "tools")
    last = {}
    for ln in _tail_lines(os.path.join(claude_dir, "logs", "pipeline-guardian.log"), 800):
        m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})?)\s+cycle \d+ \| (pm_routine|dc_auto) \| (.*)", ln)
        if m:
            last[m.group(2)] = (_epoch_local(m.group(1)) or 0, m.group(3).strip())

    def word(res):
        return "ok" if res.startswith("ok") else ("skipped" if res.startswith("skipped") else "failed")
    later = len(glob.glob(os.path.join(claude_dir, "relay", "later", "*.md")))
    out = {}
    pm = last.get("pm_routine")
    out["pm"] = {"badge": ("last pass %s · %d waiting" % (word(pm[1]), later)) if pm
                 else ("no pass yet · %d waiting" % later), "last": pm[0] if pm else 0}
    dc = last.get("dc_auto")
    out["directors_cut"] = {"badge": ("last pass " + word(dc[1])) if dc
                            else ("no pass yet" if os.path.isfile(os.path.join(tools, "dc_auto.py")) else "not installed"),
                            "last": dc[0] if dc else 0}
    aud = os.path.isfile(os.path.join(tools, "auditor.py"))
    out["auditor"] = {"badge": ("installed · runs inside Director's Cut" + (" · last " + word(dc[1]) if dc else "")) if aud else "not installed",
                      "last": dc[0] if dc else 0}
    return out


def model_keeper_line(claude_dir, now=None):
    """Keeper status line for the Architecture page; reads state only, never starts a probe."""
    here = os.path.dirname(os.path.abspath(__file__))
    for rel in ((os.path.join("..", "..", "tools")), (os.path.join("..", "..", "..", "tools"))):
        d = os.path.abspath(os.path.join(here, rel))
        if os.path.isfile(os.path.join(d, "model_keeper.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            try:
                import model_keeper
                return model_keeper.status(lab=claude_dir, now=now)["text"]
            except Exception:
                break
    return "keeper: last run never, next now, calls today 0/100"


def node_badges(claude_dir, reg, ev, now):
    rl = os.path.join(claude_dir, "relay")
    window = _get_agent_inuse_window(claude_dir)

    def n(d):
        return len(glob.glob(os.path.join(rl, d, "*.md")))
    last = {}
    for e in ev:
        last[e["node"]] = e["t"]
    hook_ev = {}
    for h in reg["hooks"]:
        hook_ev.setdefault(h["event"], 0)
        hook_ev[h["event"]] += 1
    rm = _read(os.path.join(claude_dir, "docs", "ROADMAP.md"))
    # T-603: "running" = a package in relay/running with a valid lease. ROADMAP "In progress" text is NOT a running task
    # (104 stale rows made the console say 114 running while relay/running held 2 packages).
    import console_state
    tc = console_state.task_counts(claude_dir, now)   # T-877: same numbers as the tasks page
    inprog = tc["in_progress"]   # also the open-work signal for the silence alert
    todo = len(re.findall(r"^\|\s*T-\d+\s*\|[^|]*\|\s*To do", rm, re.M))
    b = {
        "console": "9 pages",
        "relay": "%d queued · %d running" % (tc["queued"], tc["running"]) + (" · %d stale" % tc["stale"] if tc["stale"] else ""),
        "plan": "%d in progress" % inprog + (" (%d started, not running)" % tc["started_not_running"] if tc["started_not_running"] else "") + " · %d to do" % todo,
        "commands": "%d commands" % len(reg["commands"]),
        "hook_session": "%d hook" % hook_ev.get("SessionStart", 0),
        "hook_pre": "%d guards" % hook_ev.get("PreToolUse", 0),
        "hook_post": "%d checks" % (hook_ev.get("PostToolUse", 0) + hook_ev.get("PostToolUseFailure", 0)),
        "hook_stop": "%d hook" % (hook_ev.get("Stop", 0) + hook_ev.get("SubagentStop", 0)),
        "hook_resume": "%d hook" % (hook_ev.get("StopFailure", 0) + hook_ev.get("SessionEnd", 0)),
        "agents": "%d agents" % len([a for a in reg["agents"] if not a["name"].startswith("second-brain")]),
        "brain_agents": "%d agents" % len(reg["brain"]["agents"]),
        "skills": "%d skill" % len(reg["skills"]),
        "free": "%d provider" % len(reg["providers"]),
        "toolsets": "%d toolset" % len(reg["toolsets"]),
        "brain": reg["brain"]["status"][:28],
        "kit_repo": "v" + _read(os.path.join(claude_dir, "KIT-VERSION")).strip()[:12],
    }
    router_calls = sum(1 for e in ev if e["node"] == "router")
    if router_calls:
        b["router"] = "%d call%s" % (router_calls, "" if router_calls == 1 else "s")
    lm = live_models(claude_dir, now)
    oc = [v for v in lm if v["worker"] == "opencode"]
    fr = [v for v in lm if v["free"]]
    for v in router_live_models(claude_dir, now):
        if not any(x["model"] == v["model"] for x in fr):
            fr.append(v)
    ag_live, sk_live = activity_now(claude_dir, now)
    if ag_live:
        b["agents"] += " · %d active now" % len(ag_live)
    if sk_live:
        b["skills"] += " · %d active now" % len(sk_live)
    b["opencode"] = ("working %s · %s" % (oc[0]["cmd"], oc[0]["model"].split("/")[-1][:24])) if oc else ""
    wd = watchdog_last_lines(claude_dir)
    b["watchdog"] = " · ".join("%s %s" % (r["worker"], r["decision"]) for r in wd)[:70]
    if fr:
        b["free"] = "%d in use now" % len(fr)
    res = {}
    for k in set(b) | set(last):
        res[k] = {"badge": b.get(k, ""), "last": last.get(k, 0), "active": bool(last.get(k)) and now - last.get(k, 0) < window}
    for k in ("cod", "opencode", "agents", "skills", "free", "watchdog"):
        res.setdefault(k, {"badge": b.get(k, ""), "last": 0, "active": False})
    for k, v in pipeline_roles(claude_dir, now).items():
        res[k] = {"badge": v["badge"], "last": v["last"], "active": bool(v["last"]) and now - v["last"] < window}
    res["free"]["live"] = fr
    res["free"]["benched"] = sla_benched(now)
    res["free"]["keeper"] = model_keeper_line(claude_dir, now)
    res["opencode"]["live"] = oc
    res["agents"]["live"] = ag_live
    res["skills"]["live"] = sk_live
    res["watchdog"]["decisions"] = wd
    if wd:
        res["watchdog"]["last"] = max(r["ts"] for r in wd)
        res["watchdog"]["active"] = now - res["watchdog"]["last"] < window
    for k, txt in worker_alerts(claude_dir, now, todo, inprog).items():
        res[k]["alert"] = txt
    # a progress beat younger than 10 min means the worker is inside a long run: it is active
    for w in ("cod", "opencode"):
        pb = progress_last(claude_dir, w, now)
        if pb:
            res[w]["last"] = max(res[w].get("last", 0), pb)
            res[w]["active"] = True
            res[w]["alert"] = ""
    # OpenCode in an interactive session writes no heartbeat file: its own storage (newest message, token counters) is the proof of work
    prog = opencode_last_progress(claude_dir)
    if prog:
        res["opencode"]["last"] = max(res["opencode"].get("last", 0), prog)
        if now - prog < 300:
            res["opencode"]["active"] = True
        if now - prog < STALL_ALERT_SECONDS:
            res["opencode"]["alert"] = ""
    _flow_actors(claude_dir, res, ag_live, now, window)
    return res


def _flow_actors(claude_dir, res, ag_live, now, window):
    """T-853: the actors the map did not have, the line of each running package on its worker, and the failures. Never marks a node active for a silent package."""
    def node(k):
        return res.setdefault(k, {"badge": "", "last": 0, "active": False})
    for k in ("coder", "reviewers", "planner_docs"):
        mine = sorted({a["name"] for a in ag_live if AGENT_NODES.get(a["name"]) == k})
        node(k)["badge"] = ("running: " + ", ".join(mine)) if mine else ""
    badge, _, _, beat = guardian_state(claude_dir, now)
    g = node("guardian")
    g["badge"], g["last"], g["active"] = badge or "never ran here", max(g["last"], beat), bool(beat) and now - beat < window
    parked = len(glob.glob(os.path.join(claude_dir, "relay", "abandoned", "*.reason.md")))
    node("relay_keeper")["badge"] = "%d parked" % parked
    keeper = model_keeper_line(claude_dir, now)
    node("model_keeper")["badge"] = keeper.replace("keeper: ", "")[:60]
    pk = running_packages(claude_dir, now)
    for w in ("cod", "opencode"):
        mine = [p for p in pk if p["worker"] == w]
        if mine:
            node(w)["now"] = " | ".join(package_line(p) for p in mine)
            node(w)["badge"] = " · ".join("%s %s" % (p["pkg"], p["state"]) for p in mine)
    for k, text in failures(claude_dir, now, pk).items():
        have = node(k).get("alert", "")
        res[k]["alert"] = (have + " | " if have else "") + text


def package_tracks(claude_dir, out, now):
    """T-853: every running package has a track with its state line, even when its model has been silent for longer than the activity window."""
    by = {t["id"]: t for t in out}
    mine = []
    for p in running_packages(claude_dir, now):
        tid = "cmd-" + p["cmd"]
        t = by.pop(tid, None)
        if t is None:
            e = {"t": p["last"], "node": p["worker"], "track": tid, "text": "running", "title": p["title"], "executor": ACTOR_NAMES[p["worker"]]}
            t = {"id": tid, "title": p["title"], "executor": e["executor"], "first": e["t"], "last": e["t"], "path": [p["worker"]],
                 "events": [e], "router_calls": 0, "last_activity": e["t"], "state": "recent"}
        if p["state"] != "working":
            t["state"] = p["state"]
        t["note"] = package_line(p)
        mine.append(t)
    return mine + [t for t in out if t["id"] in by][:max(0, 12 - len(mine))]


def _console_state(claude_dir, fn, summary_only=False):
    """T-603: baseline version / progress summary for the Flow page KPIs; {} if console_state cannot be read (never breaks the page)."""
    try:
        import console_state
        r = getattr(console_state, fn)(claude_dir)
        return {k: r[k] for k in ("done", "total", "pct", "summary")} if summary_only else r
    except Exception:
        return {}


def payload(claude_dir, since=21600, now=None, map_path=None):
    now = int(now or time.time())
    reg = registry(claude_dir)
    ev = events(claude_dir, now, since)
    window = _get_agent_inuse_window(claude_dir)
    has_open_task = _has_open_relay_task(claude_dir)
    return {"map": load_map(map_path), "now": now, "window": since, "registry": reg,
            "tracks": package_tracks(claude_dir, tracks(ev, now, window=window, has_open_task=has_open_task, limit=None), now),
            "agents_inuse": agents_inuse(ev, now, _get_agent_use_window(claude_dir), has_open_task), "nodes": node_badges(claude_dir, reg, ev, now),
            "baseline": _console_state(claude_dir, "baseline_version"), "progress": _console_state(claude_dir, "task_progress", summary_only=True)}


if __name__ == "__main__":
    cd = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 21600
    print(json.dumps(payload(cd, w), ensure_ascii=False))
