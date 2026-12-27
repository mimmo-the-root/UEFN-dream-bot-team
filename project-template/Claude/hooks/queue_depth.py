#!/usr/bin/env python3
"""Queue depth for the console's Cod and OpenCode cards, read from a project's relay folders.

inbox/running are command files carrying `worker: cod|opencode`; ready is what relay_plan would start
now; done_today counts closed commands modified since local midnight. idle_since is the beginning of
the current stretch with inbox > 0 and nothing running: newest watchdog decision chain when the log
exists, otherwise the older of the oldest waiting command and the last finished command. Read-only.
"""
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    import relay_plan
except Exception:
    relay_plan = None

WORKERS = ("cod", "opencode")


def _header(path):
    out = {}
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().splitlines()[:20]
    except OSError:
        return out
    for line in lines:
        m = re.match(r"^([a-z_]+):\s*(.*)$", line.strip(), re.I)
        if m:
            out[m.group(1).lower()] = m.group(2).strip()
    return out


def _mtime(path):
    try:
        return int(os.path.getmtime(path))
    except OSError:
        return 0


def _commands(claude, state):
    folder = os.path.join(claude, "relay", state)
    return sorted(p for p in glob.glob(os.path.join(folder, "*.md"))
                  if not os.path.basename(p).startswith("HEARTBEAT-"))


def _number(path):
    m = re.match(r"(\d+)", os.path.basename(path))
    return m.group(1) if m else ""


def _owner(claude, path):
    worker = (_header(path).get("worker") or "").strip().lower()
    if worker:
        return worker
    number = _number(path)
    if number:
        for state in ("running", "inbox", "done"):
            for other in _commands(claude, state):
                if _number(other) == number:
                    worker = (_header(other).get("worker") or "").strip().lower()
                    if worker:
                        return worker
    return "cod"


def _watchdog_rows(claude, worker):
    path = os.path.join(claude, "logs", "watchdog-decisions.jsonl")
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().splitlines()[-4000:]
    except OSError:
        return []
    rows = []
    for line in lines:
        if not line.startswith("{"):
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if str(row.get("worker") or "").strip().lower() == worker:
            rows.append(row)
    rows.sort(key=lambda r: int(r.get("ts") or 0))
    return rows


def _ready(claude, worker, inbox, running, now):
    relay = os.path.join(claude, "relay")
    if relay_plan is not None:
        try:
            plan = relay_plan.plan(relay, project=os.path.dirname(os.path.abspath(claude)), worker=worker, now=now)
            return len(plan.get("start") or []) + (1 if plan.get("run_now") else 0)
        except Exception:
            pass
    done = {_number(p) for p in _commands(claude, "done")}
    free = max(0, 5 - len(running))
    serial_busy = any((_header(p).get("parallel") or "").lower() != "yes" for p in running)
    ready = 0
    for path in inbox:
        head = _header(path)
        if any(n not in done for n in re.findall(r"\d{3,}", head.get("after", ""))):
            continue
        if head.get("approved") != "yes" and (head.get("risk") == "high" or (head.get("needs_owner") or "").lower().startswith("yes")):
            continue
        if (head.get("parallel") or "").lower() == "yes":
            if free:
                ready += 1
                free -= 1
        elif not serial_busy:
            ready += 1
            serial_busy = True
    return ready


def _idle_since(claude, worker, inbox, running, rows, now):
    if rows:
        last = rows[-1]
        if int(last.get("running_count") or 0) != 0 or int(last.get("inbox_count") or 0) <= 0:
            return 0
        start = int(last.get("ts") or 0)
        for row in reversed(rows[:-1]):
            if int(row.get("running_count") or 0) != 0 or int(row.get("inbox_count") or 0) <= 0:
                break
            start = int(row.get("ts") or 0)
        return start
    if not inbox or running:
        return 0
    queued = [_mtime(p) for p in inbox]
    finished = [_mtime(p) for p in _commands(claude, "done") if _owner(claude, p) == worker]
    finished += [_mtime(p) for p in _commands(claude, "outbox") if p.endswith(".result.md") and _owner(claude, p) == worker]
    start = min(queued) if queued else 0
    if finished:
        start = max([start] + finished)
    return start if 0 < start <= now else 0


def payload(claude_dir, now=None):
    """{"ok", "now", "workers": {worker: {"inbox", "running", "ready", "done_today", "idle_since",
    "idle_minutes", "level", "watchdog"}}} for the two console workers."""
    now = int(now or time.time())
    claude = os.path.abspath(claude_dir)
    local = time.localtime(now)
    midnight = int(time.mktime((local.tm_year, local.tm_mon, local.tm_mday, 0, 0, 0, 0, 0, -1)))
    out = {}
    try:   # T-603: the number shown as "running" counts only packages WITH a valid lease (the file list below still drives scheduling)
        import console_state
        valid = console_state.relay_counts(claude, now)["by_worker"]
    except Exception:
        valid = None
    for worker in WORKERS:
        inbox = [p for p in _commands(claude, "inbox") if _owner(claude, p) == worker]
        running = [p for p in _commands(claude, "running") if _owner(claude, p) == worker]
        closed = [p for p in _commands(claude, "done") if _owner(claude, p) == worker]
        closed += [p for p in _commands(claude, "outbox") if p.endswith(".result.md") and _owner(claude, p) == worker]
        rows = _watchdog_rows(claude, worker)
        ready = _ready(claude, worker, inbox, running, now)
        idle = _idle_since(claude, worker, inbox, running, rows, now)
        out[worker] = {
            "inbox": len(inbox), "running": (valid.get(worker, {}).get("running", 0) if valid is not None else len(running)),
            "stale_running": (len(running) - valid.get(worker, {}).get("running", 0)) if valid is not None else 0, "ready": ready,
            "done_today": sum(1 for p in closed if _mtime(p) >= midnight),
            "idle_since": idle, "idle_minutes": int((now - idle) // 60) if idle else 0,
            "level": "red" if ready == 0 else ("orange" if ready < 3 else "green"),
            "watchdog": str(rows[-1].get("decision") or "") if rows else "",
        }
    return {"ok": True, "now": now, "workers": out}


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else HERE
    print(json.dumps(payload(folder), ensure_ascii=False))
