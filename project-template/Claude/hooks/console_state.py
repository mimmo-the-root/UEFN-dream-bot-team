#!/usr/bin/env python3
"""console_state.py - T-603: the numbers the Agent Console shows, with ONE definition each. Read-only, never raises.

  baseline_version(claude)       release tip + build from plan/RELEASE-BUILD.json (falls back to KIT-VERSION, says so)
  relay_counts(claude, now)      inbox / running / done; "running" = a package in relay/running WITH a valid (not expired) lease
  task_counts(claude, now)       running / queued / stale / in progress / started but not running: the one source of the Architecture and tasks pages
  task_progress(claude)          % per task from ROADMAP + relay state, plus overall done/total
  touch_log(claude) / log_touch  who (planner / Cod / OpenCode / owner) touched what and when
  mcp_numbers(claude, kit_data)  total (live tools, full dotted names) and proven (live call ok with real args), last live call date

  python console_state.py <Claude folder>     prints all of it as JSON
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
import log_archive  # noqa: E402  (T-844: archived days + live file)


def _read(path, default=""):
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    except OSError:
        return default


def _json(path, default=None):
    try:
        return json.loads(_read(path) or "null")
    except ValueError:
        return default


def _jsonl(path, n=4000):
    out = []
    for line in log_archive.tail(path, n):
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


# ------------------------------------------------------------------ 1. baseline version
def baseline_version(claude):
    """{"text", "base", "build", "tip", "known"}: the release baseline as the owner reads it. known=False when RELEASE-BUILD.json is missing or broken."""
    kit = _read(os.path.join(claude, "KIT-VERSION")).strip()[:20]
    rb = _json(os.path.join(claude, "plan", "RELEASE-BUILD.json"), None)
    rb = rb if isinstance(rb, dict) else {}
    if kit and rb.get("base") and str(rb.get("base")) != kit:
        # T-790: RELEASE-BUILD.json is from an older release (nothing in the kit writes it any more): ignore it and show the kit version alone
        return {"text": kit, "base": kit, "build": None, "tip": "", "known": False, "stale_file": str(rb.get("base"))}
    base = str(rb.get("base") or kit or "")
    tip = str(rb.get("tip") or "")[:7]
    build = rb.get("build")
    known = bool(rb.get("base") and tip)
    parts = [base or "unknown"]
    if build not in (None, ""):
        parts[0] += " build %s" % build
    if tip:
        parts.append("tip " + tip)
    text = " · ".join(parts)
    if not known and not tip:
        text = (base or "version") + " · build and tip unknown" if build in (None, "") else text
    return {"text": text, "base": base, "build": build, "tip": tip, "known": known}


# ------------------------------------------------------------------ 4. relay counts (running = present in running/ AND valid lease)
def _packages(claude, state):
    folder = os.path.join(claude, "relay", state)
    return sorted(p for p in glob.glob(os.path.join(folder, "*.md"))
                  if not os.path.basename(p).startswith(("HEARTBEAT", ".")) and not p.endswith((".result.md", ".followup.md")))


def _worker(path):
    for line in _read(path).splitlines()[:20]:
        m = re.match(r"^worker:\s*(\S+)", line.strip(), re.I)
        if m:
            return m.group(1).lower()
    return "cod"


def relay_counts(claude, now=None):
    """One definition: inbox / done = package files present in that folder; running = package file present in relay/running AND its lease
    (relay/lease/NNN.json) is alive (relay_lease.is_alive: state claimed/running and the cursor moved inside the worker's TTL).
    A package in running/ without a valid lease is `stale_running` (nobody owns it); lease files never add a count by themselves."""
    now = time.time() if now is None else float(now)
    try:
        import relay_lease as rl
    except Exception:
        rl = None
    blank = {"inbox": 0, "running": 0, "done": 0}
    out = {"inbox": 0, "running": 0, "done": 0, "stale_running": 0, "stale_running_ids": [], "running_ids": [], "leases_total": 0, "leases_expired": 0,
           "by_worker": {"cod": dict(blank), "opencode": dict(blank)}}

    def key(path):
        return rl.pkg_key(path) if rl else re.match(r"\d*", os.path.basename(path)).group(0)

    def alive(lease):
        if rl is not None:
            return rl.is_alive(lease, now)
        moved = float((lease.get("cursor") or {}).get("moved_at", 0) or 0)
        return lease.get("state") in ("claimed", "running") and now - moved <= 600

    for state in ("inbox", "done"):
        for p in _packages(claude, state):
            out[state] += 1
            out["by_worker"].setdefault(_worker(p), dict(blank))[state] += 1
    for p in _packages(claude, "running"):
        w = _worker(p)
        slot = out["by_worker"].setdefault(w, dict(blank))
        lease = _json(os.path.join(claude, "relay", "lease", key(p) + ".json"), None)
        if isinstance(lease, dict) and alive(dict(lease, worker=lease.get("worker") or w)):
            out["running"] += 1
            slot["running"] += 1
            out["running_ids"].append(os.path.splitext(os.path.basename(p))[0])
        else:
            out["stale_running"] += 1
            out["stale_running_ids"].append(os.path.splitext(os.path.basename(p))[0])
    for f in glob.glob(os.path.join(claude, "relay", "lease", "*.json")):
        out["leases_total"] += 1
        lease = _json(f, None)
        if not isinstance(lease, dict) or not alive(lease):
            out["leases_expired"] += 1
    return out


# ------------------------------------------------------------------ 2. progress per task + who touched what
def _roadmap_rows(claude):
    head, rows = None, []
    for line in _read(os.path.join(claude, "docs", "ROADMAP.md")).replace("\r\n", "\n").split("\n"):
        if head is None and re.match(r"^\|\s*ID\s*\|", line, re.I) and re.search(r"\|\s*Feature\s*\|", line, re.I):
            head = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        elif head and re.match(r"^\|\s*T-\d+\s*\|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(dict(zip(head, cells)))
    return rows


def _state_of(status):
    word = re.sub(r"[^a-z ]", "", (status or "").lower()).strip()
    for key, name in (("done", "done"), ("in progress", "in_progress"), ("in corso", "in_progress"), ("wip", "in_progress"), ("blocked", "blocked"), ("later", "later"), ("to do", "todo")):
        if word.startswith(key):
            return name
    return "todo"


def task_counts(claude, now=None):
    """The ONE definition behind the Architecture page and the tasks page (T-877).
    running / queued / stale count relay packages (relay_counts). in_progress counts ROADMAP rows marked In progress, Later/Backlog left out.
    started_not_running = those rows with no live package (file NNN-t-<task>-... or "title: T-<task> ..." in relay/running)."""
    rc = relay_counts(claude, now)
    live = set()
    for p in _packages(claude, "running"):
        stem = os.path.splitext(os.path.basename(p))[0]
        if stem not in rc["running_ids"]:
            continue
        m = re.match(r"^\d+[a-z]?-t-(\d+)", stem, re.I) or re.search(r"^title:.*?\bT-(\d+)", _read(p), re.M)
        if m:
            live.add(int(m.group(1)))
    marked = [r["id"] for r in _roadmap_rows(claude)
              if _state_of(r.get("status")) == "in_progress" and r.get("release", "").strip().lower() not in ("later", "backlog")]
    idle = [i for i in marked if int(re.sub(r"\D", "", i)) not in live]
    return {"running": rc["running"], "queued": rc["inbox"], "stale": rc["stale_running"], "in_progress": len(marked),
            "in_progress_ids": marked, "started_not_running": len(idle), "started_not_running_ids": idle}


def task_progress(claude, now=None):
    """{"tasks": [{id, title, state, pct, done, total, running, source}], "done", "total", "pct", "summary"}.
    pct per task: Done = 100; else the packages of the task (relay files named NNN-t-<task number>-...): done / total, a package running with a valid
    lease counts as running, never as done; else the % written in the ROADMAP status text (source "status-text"); else 0."""
    now = time.time() if now is None else float(now)
    pk = {}
    for state in ("inbox", "running", "done"):
        for p in _packages(claude, state):
            m = re.match(r"^\d+[a-z]?-t-(\d+)", os.path.basename(p), re.I)
            if m:
                pk.setdefault(int(m.group(1)), []).append((state, p))
    stale = set(relay_counts(claude, now)["stale_running_ids"])
    tasks, done_n = [], 0
    for r in _roadmap_rows(claude):
        tid = r.get("id", "")
        num = int(re.sub(r"\D", "", tid) or 0)
        status = r.get("status", "")
        state = _state_of(status)
        mine = pk.get(num, [])
        total = len(mine)
        done = sum(1 for s, _ in mine if s == "done")
        running = sum(1 for s, p in mine if s == "running" and os.path.splitext(os.path.basename(p))[0] not in stale)
        m = re.search(r"(\d{1,3})\s*%", status)
        if state == "done":
            pct, src = 100, "roadmap-done"
        elif total:
            pct, src = int(round(100.0 * done / total)), "relay"
        elif m and state == "in_progress":
            pct, src = min(99, int(m.group(1))), "status-text"
        else:
            pct, src = 0, "none"
        done_n += state == "done"
        tasks.append({"id": tid, "title": r.get("feature", "")[:120], "state": state, "pct": pct, "done": done, "total": total, "running": running, "source": src})
    pct = int(round(100.0 * done_n / len(tasks))) if tasks else 0
    return {"tasks": tasks, "done": done_n, "total": len(tasks), "pct": pct,
            "summary": ("%d of %d tasks done (%d%%)" % (done_n, len(tasks), pct)) if tasks else "no tasks in ROADMAP.md"}


WHO = {"planner": "planner", "cod": "Cod", "opencode": "OpenCode", "owner": "owner"}


def _local_epoch(s):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?", s or "")
    if not m:
        return 0
    p = [int(x) if x else 0 for x in m.groups()]
    try:
        return int(time.mktime((p[0], p[1], p[2], p[3], p[4], p[5], 0, 0, -1)))
    except (OverflowError, ValueError):
        return 0


def log_touch(claude, who, what, ref="", ts=None):
    """Append one line to logs/touch-log.jsonl. `who` must be planner, Cod, OpenCode or owner (case-insensitive); anything else is refused (False)."""
    w = WHO.get(str(who or "").strip().lower())
    if not w:
        return False
    row = {"ts": int(time.time() if ts is None else ts), "who": w, "what": str(what)[:200], "ref": str(ref)[:80]}
    try:
        os.makedirs(os.path.join(claude, "logs"), exist_ok=True)
        with open(os.path.join(claude, "logs", "touch-log.jsonl"), "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def touch_log(claude, now=None, limit=50):
    """Newest first: [{ts, who, what, ref}]. Read from the relay folders (planner writes inbox, the worker named in the package runs / closes it),
    task-status.log (a Done flip is the planner's, any other flip is Cod's) and the lines written by log_touch (the owner's own actions)."""
    rows = []
    for state, who_of, verb in (("inbox", lambda p: "planner", "wrote package"), ("running", lambda p: WHO.get(_worker(p), "Cod"), "picked up package"),
                                ("done", lambda p: WHO.get(_worker(p), "Cod"), "closed package")):
        for p in _packages(claude, state):
            try:
                ts = int(os.path.getmtime(p))
            except OSError:
                continue
            rows.append({"ts": ts, "who": who_of(p), "what": verb, "ref": os.path.splitext(os.path.basename(p))[0]})
    for p in glob.glob(os.path.join(claude, "relay", "outbox", "*.result.md")):
        stem = os.path.basename(p)[:-len(".result.md")]
        src = next(iter(glob.glob(os.path.join(claude, "relay", "*", stem + ".md"))), "")
        try:
            rows.append({"ts": int(os.path.getmtime(p)), "who": WHO.get(_worker(src), "Cod") if src else "Cod", "what": "wrote result", "ref": stem})
        except OSError:
            pass
    for line in _read(os.path.join(claude, "logs", "task-status.log")).splitlines()[-600:]:
        m = re.match(r"(\S+ \S+) (T-\d+) -> (.*)", line)
        if m and _local_epoch(m.group(1)):
            rows.append({"ts": _local_epoch(m.group(1)), "who": "planner" if m.group(3).lower().startswith("done") else "Cod",
                         "what": "status -> " + m.group(3)[:100], "ref": m.group(2)})
    for r in _jsonl(os.path.join(claude, "logs", "touch-log.jsonl"), 2000):
        if r.get("who") in WHO.values() and r.get("ts"):
            rows.append({"ts": int(r["ts"]), "who": r["who"], "what": str(r.get("what", "")), "ref": str(r.get("ref", ""))})
    rows.sort(key=lambda r: -r["ts"])
    return rows[:max(0, int(limit))]


# ------------------------------------------------------------------ 3. MCP page numbers
def _class_file(claude, given=None):
    if given:   # an explicit path is the only candidate: no silent fallback to another file
        return given if os.path.isfile(given) else ""
    for p in (os.path.join(os.path.dirname(os.path.abspath(claude)), "data", "mcp-tool-class.live.json"),
              os.path.join(HERE, "..", "..", "..", "data", "mcp-tool-class.live.json"),
              os.path.join(HERE, "mcp-tool-class.live.json")):
        if os.path.isfile(p):
            return p
    return ""


def _map_total():
    """Tools in the saved MCP map (latest.json of mcp_map.py), or None when there is no map. Never raises."""
    try:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import toolset_diff
        m = _json(os.path.join(toolset_diff.default_dir(), "latest.json"), {}) or {}
        n = len(m.get("tools") or {})
        return n or None
    except Exception:
        return None


def _real_args(args):
    """A call had real arguments: a non-empty object whose values are not placeholders ({...}, NEEDS_FIXTURE, FIXTURE)."""
    if not isinstance(args, dict) or not args:
        return False
    for v in args.values():
        if isinstance(v, str) and (re.match(r"^\{.*\}$", v.strip()) or "FIXTURE" in v.upper()):
            return False
    return True


def mcp_numbers(claude, class_file=None, telemetry=None):
    """The MCP page numbers with one definition each.
    total   = tools in the class file keyed by FULL dotted live names (data/mcp-tool-class.live.json, 858), None if the file is missing.
    proven  = a live call (plan/telemetry/mcp-battery-<date>/*.json, the newest folder wins per tool) answered ok WITH real arguments, or the tool
              takes none (no_args_needed). ok without arguments = answered; rejected / skipped (not sent) are counted apart, never proven.
    last_live_call = newest battery folder that holds at least one result. proven is None (not 0) when no live call is recorded.
    The explore ledger (logs/explore-ledger.jsonl, a rolling log older than the batteries) only adds `answered`; missing = said so, never zeros."""
    cf = _class_file(claude, class_file)
    tools = (_json(cf, {}) or {}).get("tools") if cf else None
    tools = set(tools) if isinstance(tools, dict) else None
    map_total = None
    if tools is None and not class_file:
        # T-721: the class file lives in the kit repo (data/), not in a project, so a project always said "class file missing". The saved MCP map
        # (mcp_map.py, one entry per live tool) is in the user folder and always there: its count is the live total then. Never when a path was given.
        map_total = _map_total()
    tele = telemetry or os.path.join(claude, "plan", "telemetry")
    state, last = {}, ""
    for d in sorted(glob.glob(os.path.join(tele, "mcp-battery-*"))):
        m = re.match(r"mcp-battery-(\d{4}-\d{2}-\d{2})$", os.path.basename(d))
        files = sorted(glob.glob(os.path.join(d, "*.json")))
        if not m or not files:
            continue
        got = False
        for f in files:
            r = _json(f, None)
            name = (r or {}).get("live_name") or (r or {}).get("tool") or "" if isinstance(r, dict) else ""
            if not name or (tools is not None and name not in tools):
                continue
            got = True
            st = str(r.get("status") or "")
            if st == "ok":
                state[name] = "proven" if (_real_args(r.get("args_used", r.get("args"))) or r.get("no_args_needed") is True) else "answered"
            elif st in ("skipped", "needs-args"):
                state[name] = "skipped"
            else:
                state[name] = "rejected"
        if got:
            last = max(last, m.group(1))
    led = os.path.join(claude, "logs", "explore-ledger.jsonl")
    rows = _jsonl(led, 20000) if log_archive.exists(led) else []
    ledger = {"present": log_archive.exists(led), "rows": len(rows), "last_write": max([str(r.get("d") or "") for r in rows] or [""])}
    ledger_ok = {(str(r["toolset"]) + "." + str(r["tool"])) for r in rows if r.get("r") == "ok" and r.get("toolset") and r.get("tool")}
    try:   # reuse recipes_status' reading of the ledger so both pages agree on what "answered in the lab" means
        import recipes_status
        ledger_ok |= {k.replace("/", ".") for k in recipes_status.ledger_ok_tools(led)}
    except Exception:
        pass
    count = lambda k: sum(1 for v in state.values() if v == k)
    answered = count("answered") + sum(1 for n in ledger_ok if n not in state and (tools is None or n in tools))
    live = bool(state)
    out = {"total": len(tools) if tools is not None else None, "proven": count("proven") if live else None, "answered": answered,
           "rejected": count("rejected"), "skipped": count("skipped"), "last_live_call": last if live else "", "ledger": ledger,
           "status": "no-class-file" if tools is None else ("ok" if live else ("ledger-only" if ledger_ok else "no-live-call"))}
    if tools is None and map_total:
        out["total"], out["total_source"] = map_total, "saved MCP map"
    bits = []
    if out["total"] is None:
        bits.append("live tool total unknown (class file missing)")
    elif tools is None:
        bits.append("%d live tools (saved MCP map)" % out["total"])
    else:
        bits.append("%d live tools" % out["total"])
    if live:
        bits.append("proven %d (live call ok with real arguments)" % out["proven"])
        bits.append("last live call %s" % out["last_live_call"])
    else:
        bits.append("no live call recorded")
    if not ledger["present"]:
        bits.append("explore ledger missing")
    elif ledger["last_write"]:
        bits.append("ledger last write %s" % ledger["last_write"])
    out["text"] = " · ".join(bits)
    return out
