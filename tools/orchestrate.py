#!/usr/bin/env python3
"""Deterministic orchestrator (no model). One run: pick the active release, move finished
packages to relay/done, refill relay/inbox + relay/running from relay/later, call integrate.py,
check the release, write the ORCHESTRATOR section in plan/STATUS.md and one line in logs/orchestrator.log.
Usage: python tools/orchestrate.py --lab LAB [--repo REPO] [--target release/ibrido-0] [--integrate-cmd CMD] [--dry-run]
Exit 0 normally, 1 if the roadmap is locked or does not parse. Never pushes, tags or bumps a version."""
import argparse, datetime, json, os, re, shlex, shutil, subprocess, sys, time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.abspath(os.path.join(TOOLS, "..", "project-template", "Claude", "hooks"))
for _p in (TOOLS, HOOKS):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import lab_permissions
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project-template", "Claude", "hooks"))
    import relay_lease
except ImportError:
    relay_lease = None
try:
    import consumption_snapshot
except ImportError:
    consumption_snapshot = None
try:
    import telemetry_run
except ImportError:
    telemetry_run = None
try:
    import kit_config
except ImportError:
    kit_config = None

DEFAULT_PARALLEL = 5
DEFAULT_QUEUE_DEPTH = 10
WORKERS = ("cod", "opencode")
EXECUTOR_RE = re.compile(r"\[(Cod|OpenCode|Claude|Owner)\]", re.I)
OWNER_NEED_RE = re.compile(r"\[owner\]|needs? (?:the )?owner|ask(?:s|ing)? the owner", re.I)
PERSONAL_RE = re.compile(r"[A-Za-z]:\\Users\\[^\\\s\"']+|/(?:Users|home)/[^/\s\"']+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
LOG_CAP = 500
STALE_MIN = 45
CARRY_HOURS = 2
HEARTBEAT = "HEARTBEAT-opencode.md"
NAME_RE = re.compile(r"^(\d+)-t-(\d+)(?:-.*)?\.md$", re.I)   # the words after the task number are optional: 352-t-194.md is a package too
PKG_RE = re.compile(r"^(\d+)-")
SKIP_RE = re.compile(r"(?<![a-z])(frozen|later|owner-stop)(?![a-z])", re.I)
OUT_OF_TIME_RE = re.compile(r"out[\s_-]*of[\s_-]*time", re.I)
CARRIED_RE = re.compile(r"carried over from ", re.I)
EXECUTOR_RE = re.compile(r"\[(Cod|OpenCode|Claude|Owner)\]", re.I)
OWNER_NEED_RE = re.compile(r"\[owner\]|needs? (?:the )?owner|owner (?:decision|confirm|confirmation|step|approval|works|writes)|ask(?:s|ing)? the owner", re.I)
UEFN_NEED_RE = re.compile(r"\bUEFN\b(?![-/])|editor open|open editor|with the editor|play[- ]in[- ]editor|live (?:check|test) (?:on|in|with)", re.I)
FILE_RE = re.compile(r"(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:py|md|json|verse|ini|js|ts|html|css|cmd|ps1|txt|yaml|yml|toml)\b", re.I)
CODE_HINT_RE = re.compile(r"\.(?:py|verse|js|ts|html|css|ini|json|yaml|yml|toml|ps1|cmd)\b|\b(?:tools?|tests?|code|script|bug)\b", re.I)
DOC_HINT_RE = re.compile(r"\.md\b|\b(?:docs?|document|report|manual|changelog|whats-new|spec|audit|trace|guide|plan)\b", re.I)
ACCEPT_CMD_RE = re.compile(r"^\s*(?:python3?|py|pytest|node)\b", re.I)
SECTION = "## ORCHESTRATOR"
LOCKS = ("ROADMAP.md.lock", "ROADMAP.lock", ".ROADMAP.md.lock", ".ROADMAP.lock")


def read(path):
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError as e:
        r = subprocess.CompletedProcess(["git", *args], 1)
        r.stdout = ""
        r.stderr = str(e)
        return r


def append_log(path, message, now, dry_run=False):
    """One deduplicated line, capped at LOG_CAP; returns True when a line was written."""
    if dry_run:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [line for line in read(path).split("\n") if line] if os.path.isfile(path) else []
    previous = lines[-1].split(" ", 2)[2] if lines and lines[-1].count(" ") >= 2 else ""
    message = str(message)
    if previous == message:
        return False
    lines.append("%s %s" % (now, message))
    if len(lines) > LOG_CAP:
        lines = lines[-LOG_CAP:]
    write(path, "\n".join(lines) + "\n")
    return True


def project_dir(lab):
    """Project root for a lab path (<project>/Claude -> <project>)."""
    normalized = os.path.normpath(lab)
    return os.path.dirname(normalized) if os.path.basename(normalized).lower() == "claude" else normalized


def max_parallel(lab):
    """Queue slots from agents.max_parallel; the kit default when absent or invalid."""
    if kit_config is None:
        return DEFAULT_PARALLEL
    try:
        value = kit_config.get("agents.max_parallel", project_dir(lab), DEFAULT_PARALLEL)
    except (OSError, ValueError, TypeError):
        return DEFAULT_PARALLEL
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 6:
        return DEFAULT_PARALLEL
    return value


def queue_depth(lab):
    if kit_config is None:
        return DEFAULT_QUEUE_DEPTH
    try:
        value = kit_config.get("agents.queue_depth", project_dir(lab), DEFAULT_QUEUE_DEPTH)
    except (OSError, ValueError, TypeError):
        return DEFAULT_QUEUE_DEPTH
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        return DEFAULT_QUEUE_DEPTH
    return value


def anonymize(text):
    return PERSONAL_RE.sub("***anonymized***", str(text))


def row_cells(row):
    return [c.strip() for c in row["text"].strip().strip("|").split("|")]


def slug(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    return "-".join(words[:5])[:40] or "task"


def pick_worker(row, counts):
    tag = ""
    for cell in row_cells(row)[:2]:
        m = EXECUTOR_RE.search(cell)
        if m:
            tag = m.group(1).lower()
            break
    if tag in WORKERS:
        return tag
    return sorted(WORKERS, key=lambda w: (counts.get(w, 0), w != "cod"))[0]


def generated_package(num, row, worker):
    cells = row_cells(row)
    goal = anonymize(cells[1] if len(cells) > 1 else "task T-%d" % row["id"])
    accept = anonymize(cells[3] if len(cells) > 3 else "")
    do = "One goal: %s" % goal + (". Acceptance: %s" % accept if accept else "")
    lines = [
        "id: pkg-%d" % num,
        "title: T-%03d %s" % (row["id"], goal[:100]),
        "risk: low",
        "needs_owner: no",
        "needs_mcp: no",
        "worker: %s" % worker,
        "parallel: yes",
        "approved: yes",
        "after: ",
        "do: %s" % do,
        "report: max 3 lines: branch, sha, tests passed/total, what changed.",
    ]
    return "\n".join(lines) + "\n"


def update_queue_note(lab, counts, depth, missing, dry_run=False):
    path = os.path.join(lab, "plan", "QUEUE-EMPTY.md")
    short = ", ".join("%s %d/%d" % (w, counts.get(w, 0), depth) for w in WORKERS if counts.get(w, 0) < depth)
    if missing:
        line = ("queue empty: %s; missing %d startable package(s): no candidates left "
                "(relay/later has no eligible package; every To do row already has a package or is owner/blocked)"
                % (short, missing))
    else:
        line = "queue ok: %s (target %d per worker)" % (
            ", ".join("%s %d/%d" % (w, counts.get(w, 0), depth) for w in WORKERS), depth)
    if not os.path.isfile(path) and not missing:
        return "", False
    changed = not os.path.isfile(path) or read(path).strip() != line
    if changed and not dry_run:
        write(path, line + "\n")
    return line, changed and not dry_run


def artifact_ids(relay):
    """Package numbers with a finished artifact in relay/outbox (NNN*.result.md)."""
    ids = set()
    for name in pkg_files(os.path.join(relay, "outbox")):
        if name.endswith(".result.md"):
            m = re.match(r"^(\d+)", name)
            if m:
                ids.add(m.group(1))
    return ids


def parse_roadmap(path):
    """Return list of rows (dicts) in file order; raise ValueError when a task row is malformed."""
    rows = []
    for line in read(path).split("\n"):
        m = re.match(r"^\|\s*T-(\d+)\s*\|", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            raise ValueError("row T-%s has %d cells" % (m.group(1), len(cells)))
        rows.append({"id": int(m.group(1)), "task": cells[1], "status_cell": cells[-6],
                     "status": cells[-6].split(" - ")[0].strip(), "release": cells[-3],
                     "text": line, "idx": len(rows)})
    if not rows:
        raise ValueError("no task rows")
    return rows


def rel_key(name):
    m = re.search(r"R(\d+)", name)
    return (int(m.group(1)) if m else 10 ** 6, name)


def next_release(releases, current):
    ordered = sorted({r for r in releases if r}, key=rel_key)
    if current not in ordered:
        return None
    i = ordered.index(current)
    return ordered[i + 1] if i + 1 < len(ordered) else None


def branch_last_commit_ts(repo, branch):
    if not repo or not os.path.isdir(repo):
        return None
    r = git(repo, "log", "-1", "--format=%ct", branch)
    if r.returncode != 0:
        return None
    s = (r.stdout or "").strip()
    return int(s) if s.isdigit() else None


def package_activity_ts(lab, relay, name):
    latest = 0.0
    for sub in ("running", "inbox", "later", "done"):
        p = os.path.join(relay, sub, name)
        if os.path.isfile(p):
            try:
                latest = max(latest, os.path.getmtime(p))
            except OSError:
                pass
    # result note can show work product; include it as activity.
    rp = os.path.join(relay, "outbox", name[:-3] + ".result.md")
    if os.path.isfile(rp):
        try:
            latest = max(latest, os.path.getmtime(rp))
        except OSError:
            pass
    stem = name[:-3]
    # `mv` keeps the old date of a file, so a package that was just claimed looked untouched for hours (and was sent back to later
    # 12 seconds after the watchdog started it, 2026-11-25). Cod's own activity rows and the watchdog's last start count as activity.
    try:
        with open(os.path.join(lab, "logs", "watchdog-state.json"), encoding="utf-8") as f:
            ws = json.load(f)
        if ws.get("last_pkg") == stem:
            latest = max(latest, float(ws.get("last_start") or 0))
    except (OSError, ValueError, TypeError):
        pass
    try:
        with open(os.path.join(lab, "logs", "cod-activity.jsonl"), encoding="utf-8", errors="replace") as f:
            for ln in f.readlines()[-400:]:
                if stem in ln:
                    try:
                        r = json.loads(ln)
                    except ValueError:
                        continue
                    if r.get("pkg") == stem and isinstance(r.get("ts"), (int, float)):
                        latest = max(latest, float(r["ts"]))
    except OSError:
        pass
    return latest or None


def carried_note(status_cell, old_release):
    base = status_cell.strip()
    note = "carried over from %s" % old_release
    if CARRIED_RE.search(base):
        return re.sub(r"carried over from [A-Za-z0-9_.-]+", note, base)
    return base + (" - " if " - " in base or base else " - ") + note if base else note


def replace_row_release(line, new_release, new_status_cell=None):
    cells = line.rstrip("\n").split("|")
    # split("|") on "| a | b |" gives ["", " a ", " b ", ""]
    if len(cells) < 10:
        return line
    cells[-4] = " %s " % new_release
    if new_status_cell is not None:
        cells[-7] = " %s " % new_status_cell
    return "|".join(cells)


def write_roadmap_rows(path, rows):
    lines = read(path).split("\n")
    by_id = {r["id"]: r for r in rows}
    out = []
    for line in lines:
        m = re.match(r"^\|\s*T-(\d+)\s*\|", line)
        if m:
            rid = int(m.group(1))
            if rid in by_id:
                out.append(by_id[rid]["text"])
                continue
        out.append(line)
    write(path, "\n".join(out))


def pkg_files(d):
    if not os.path.isdir(d):
        return []
    return sorted(f for f in os.listdir(d) if f.endswith(".md") and os.path.isfile(os.path.join(d, f)))


def pkg_num(name):
    m = PKG_RE.match(name or "")
    return m.group(1) if m else ""


def is_out_of_time(name):
    return bool(OUT_OF_TIME_RE.search(name or ""))


def tid(name):
    m = NAME_RE.match(name)
    return int(m.group(2)) if m else None


def row_cells(row):
    return [c.strip() for c in row["text"].strip().strip("|").split("|")]


def active_releases(rows, active=None):
    releases = sorted({r["release"] for r in rows if r["release"]}, key=rel_key)
    result = [rel for rel in releases
              if any(r["release"] == rel and r["status"].lower() == "in progress" for r in rows)]
    if not result and active:
        result = [active]
    return result


def row_files(row):
    cells = row_cells(row)
    text = (cells[1] if len(cells) > 1 else "") + " " + (cells[3] if len(cells) > 3 else "")
    files = []
    for m in FILE_RE.finditer(text):
        path = m.group(0).strip(".,;:")
        if path not in files:
            files.append(path)
    return files[:5]


def row_executor(row):
    goal = row_cells(row)[1] if len(row_cells(row)) > 1 else ""
    m = EXECUTOR_RE.search(goal)
    return m.group(1).lower() if m else ""


def row_scope(row):
    cells = row_cells(row)
    text = (cells[1] if len(cells) > 1 else "") + " " + (cells[3] if len(cells) > 3 else "")
    files = row_files(row)
    code = bool(CODE_HINT_RE.search(text)) or any(not f.lower().endswith(".md") for f in files)
    doc = bool(DOC_HINT_RE.search(text)) or any(f.lower().endswith(".md") for f in files)
    if code and not doc:
        return "code"
    if doc and not code:
        return "docs"
    return "code" if code else ""


def acceptance_command(text):
    parts = re.split(r";\s*|\s+and\s+(?=(?:python3?|py|pytest|node)\b)", text or "", flags=re.I)
    for part in parts:
        cmd = part.strip(" .;:")
        if ACCEPT_CMD_RE.match(cmd):
            return cmd
    return "python tests/run_all.py"


def short(text, limit=72):
    flat = " ".join(str(text).split())
    return flat if len(flat) <= limit else flat[:limit - 3].rstrip() + "..."


def slug(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    return "-".join(words[:5])[:48] or "task"


def refill_render(plan):
    title = "T-%03d [%s] %s" % (plan["task_id"], "Cod" if plan["worker"] == "cod" else "OpenCode",
                                short(plan["goal"]))
    lines = [
        "id: pkg-%d" % plan["num"],
        "title: %s" % title,
        "risk: low",
        "needs_owner: no",
        "needs_mcp: no",
        "do: One goal: %s. Files (at most 5): %s. Acceptance command: %s."
        % (plan["goal"].rstrip("."), ", ".join(plan["files"]), plan["command"]),
        "report: max 2 lines: what changed, exact acceptance command output",
        "approved: yes",
        "parallel: yes",
        "after: ",
        "worker: %s" % plan["worker"],
        "executor: %s" % plan["worker"],
        "agent: coder",
        "kind: %s" % plan["kind"],
    ]
    if plan["reassigned"]:
        lines.append("reassigned_from: claude")
    return "\n".join(lines) + "\n"


def ready_inbox_later(relay, worker, artifacts, open_ids):
    count = 0
    for sub in ("inbox", "later"):
        for name in pkg_files(os.path.join(relay, sub)):
            path = os.path.join(relay, sub, name)
            task = tid(name)
            if task is None or task not in open_ids:
                continue
            if header(path, "worker").lower() != worker or SKIP_RE.search(name) or is_out_of_time(name):
                continue
            if header(path, "needs_owner").lower() == "yes":
                continue
            if any(dep not in artifacts for dep in re.findall(r"\d+", header(path, "after"))):
                continue
            count += 1
    return count


def refill_from_roadmap(lab, rows, active, limit, artifacts, dry_run=False, free=None):
    relay = os.path.join(lab, "relay")
    open_ids = {r["id"] for r in rows if r["status"].lower() in ("to do", "planned")}
    known_ids, names, top = set(), set(), 0
    for sub in ("inbox", "running", "later", "done", "outbox"):
        for name in pkg_files(os.path.join(relay, sub)):
            m = NAME_RE.match(name) or re.match(r"^(\d+)-t-(\d+)", name)
            if m:
                known_ids.add(int(m.group(2)))
            num = re.match(r"^(\d+)-", name)
            if num:
                top = max(top, int(num.group(1)))
            names.add(name)
    # Two budgets: rows with an executor tag (rich packages) are capped by `limit` (agents.max_parallel) per worker;
    # untagged rows (plain packages) fill the queue-depth target given in `free` (agents.queue_depth, per worker).
    tagged_free = {w: max(0, limit - ready_inbox_later(relay, w, artifacts, open_ids)) for w in ("cod", "opencode")}
    if free is None:
        free = dict(tagged_free)
    created, skipped = [], []
    for rel in active_releases(rows, active):
        for row in rows:
            if row["release"] != rel or row["status"].lower() not in ("to do", "planned"):
                continue
            tid_text = "T-%03d" % row["id"]
            cells = row_cells(row)
            goal = cells[1] if len(cells) > 1 else ""
            accept = cells[3] if len(cells) > 3 else ""
            if OWNER_NEED_RE.search(goal + " " + accept):
                skipped.append("%s: owner task" % tid_text)
                continue
            if UEFN_NEED_RE.search(goal + " " + accept):
                skipped.append("%s: needs UEFN" % tid_text)
                continue
            if row["id"] in known_ids or any(c["task_id"] == row["id"] for c in created):
                continue
            executor = row_executor(row)
            reassigned = False
            generic = False
            if executor == "claude":
                kind = row_scope(row)
                if not kind:
                    skipped.append("%s: executor Claude without code or document scope" % tid_text)
                    continue
                worker, reassigned = "cod", True
            elif executor in ("cod", "opencode"):
                worker = executor
                kind = row_scope(row) or "code"
            else:
                # No executor tag: balance across the workers (queue-depth refill) with a plain one-goal package.
                worker, kind, generic = pick_worker(row, {w: -free[w] for w in free}), "code", True
            files = row_files(row)
            if not files and not generic:
                skipped.append("%s: names no file artifact" % tid_text)
                continue
            budget = free if generic else tagged_free
            if budget[worker] <= 0:
                continue
            num = top + 1
            name = "%03d-t-%03d-%s.md" % (num, row["id"], slug(goal))
            while name in names:
                num += 1
                name = "%03d-t-%03d-%s.md" % (num, row["id"], slug(goal))
            top, names = num + 1, names | {name}
            plan = {"num": num, "name": name, "task_id": row["id"], "worker": worker,
                    "goal": goal, "files": files, "command": acceptance_command(accept),
                    "kind": kind, "reassigned": reassigned}
            if not dry_run:
                path = os.path.join(relay, "inbox", name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                write(path, refill_render(plan) if files else generated_package(num, row, worker))
            created.append({"name": name, "path": "relay/inbox/%s" % name, "worker": worker,
                            "task_id": row["id"], "reassigned": reassigned})
            budget[worker] -= 1
            known_ids.add(row["id"])
    return created, skipped


def header(path, key):
    m = re.search(r"^%s:[ \t]*(.*)$" % key, read(path), re.M | re.I)
    return m.group(1).strip() if m else ""


def parse_poll_time(raw):
    """Timestamp from a heartbeat 'last_poll:' line; naive times are local, like the worker's clock."""
    value = " ".join(str(raw).split())
    if not value or value.lower() in ("none", "unknown"):
        return None
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}(?::\d{2})?)(.*)$", value.replace("/", "-").replace("Z", "+00:00"))
    if not m:
        return None
    try:
        moment = datetime.datetime.fromisoformat(m.group(1) + "T" + m.group(2) + m.group(3))
        return moment.timestamp()
    except ValueError:
        return None


def heartbeat_age_minutes(path, now=None):
    """Minutes since OpenCode's last poll; None when there is no usable heartbeat."""
    stamp = None
    if os.path.isfile(path):
        m = re.search(r"^last_poll:\s*(.*)$", read(path), re.M | re.I)
        if m:
            stamp = parse_poll_time(m.group(1))
    if stamp is None:
        try:
            stamp = os.path.getmtime(path)
        except OSError:
            return None
    return max(0.0, ((time.time() if now is None else now) - stamp) / 60.0)


def next_package(lab):
    """The next package OpenCode should resume: its own inbox first, then the running folder."""
    relay = os.path.join(lab, "relay")
    for sub in ("inbox", "running"):
        for name in pkg_files(os.path.join(relay, sub)):
            path = os.path.join(relay, sub, name)
            worker = header(path, "worker").lower()
            if sub == "inbox" or worker in ("", "cod", "opencode"):
                return name
    return "none"


def check_stale_heartbeat(lab, logline, now=None):
    """When OpenCode has not polled for 45 minutes, leave the resume note and log the stall."""
    age = heartbeat_age_minutes(os.path.join(lab, "relay", "outbox", HEARTBEAT), now)
    if age is None or age < STALE_MIN:
        return ""
    package = next_package(lab)
    note = "\n".join([
        "# RESUME for OpenCode",
        "No OpenCode poll for %d minutes (the limit is %d). Restart the worker before taking work."
        % (int(age), STALE_MIN),
        "1) Read Claude/plan/HOT.md: the one thing to do now, blockers, last five closed tasks, rules and open questions.",
        "2) Read Claude/relay/OPENCODE-WORKER.md, then run python Claude/hooks/relay_plan.py --worker opencode.",
        "3) Next package: %s. Work on its r1/pkg-<id> branch; never push, publish, bump or delete." % package,
        "4) Rewrite relay/outbox/HEARTBEAT-opencode.md and write outbox/<id>.result.md with gate: pending.",
        "",
    ])
    write(os.path.join(lab, "plan", "RESUME-opencode.md"), note)
    logline("opencode heartbeat stale %d min: wrote plan/RESUME-opencode.md (next package %s)" % (int(age), package))
    return "opencode stale %d min" % int(age)


def consumption_step(lab, repo, logline, label="", force=False, now=None, script=None):
    """Append a consumption snapshot: routine <=1/hour, always at release close."""
    dest = os.path.join(lab, "plan", "telemetry", "consumption.jsonl")
    if consumption_snapshot is None:
        logline("consumption snapshot: module not installed")
        return "consumption: unavailable"
    if not force and not consumption_snapshot.due(dest, now):
        return "consumption: skipped (hourly limit)"
    clean = str(label or "").splitlines()[0][:40]
    cmd = [sys.executable, script or os.path.join(TOOLS, "consumption_snapshot.py"),
           "--lab", lab, "--repo", repo, "--label", clean]
    if now is not None:
        cmd += ["--now", str(now)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        logline("consumption snapshot: failed to run script")
        return "consumption: failed"
    if r.returncode != 0:
        logline("consumption snapshot: rc=%d %s" % (r.returncode, ((r.stderr or r.stdout).strip())[:200]))
        return "consumption: failed rc=%d" % r.returncode
    logline("consumption snapshot: %s label=%s" % ("forced" if force else "routine", clean or "none"))
    return "consumption: ok label=%s" % (clean or "none")


def _result_agent(lab, name):
    """Agent-file basename from the matching result note; never a personal path."""
    result = os.path.join(lab, "relay", "outbox", name[:-3] + ".result.md")
    if not os.path.isfile(result):
        return ""
    for line in read(result).splitlines():
        m = re.search(r"agent file used:\s*([A-Za-z0-9_-]+)", line, re.I)
        if m:
            return m.group(1)
        m = re.search(r"agent file:\s*(?:.*[/\\])?([A-Za-z0-9_-]+)\.md", line, re.I)
        if m:
            return m.group(1)
    return ""


def telemetry_step(lab, moves, logline, ledger=None, state=None, now=None):
    """One runs.jsonl row per finished relay command, including Cod, OpenCode and background agents."""
    dest = os.path.join(lab, "plan", "telemetry", "runs.jsonl")
    if telemetry_run is None:
        return "telemetry: unavailable"
    written = []
    for src, dst, name in moves:
        if dst != "done":
            continue
        path = os.path.join(lab, "relay", "done", name)
        worker = header(path, "worker").lower() or "cod"
        if worker not in telemetry_run.WORKERS:
            worker = "cod"
        agent = _result_agent(lab, name) or header(path, "agent") or worker
        try:
            t0 = os.path.getmtime(path)
        except OSError:
            t0 = time.time() if now is None else now
        t1 = time.time() if now is None else now
        if t0 > t1:
            t0 = max(0, t1 - 60)
        row = telemetry_run.record_worker_run(worker, name[:-3], t0, t1, agent=agent,
                                              path=dest, ledger=ledger, state=state if state is not None else {})
        if row:
            written.append(worker)
            logline("telemetry: run row cmd=%s worker=%s agent=%s" % (name[:-3], worker, agent))
    return "telemetry: %d run row(s) %s" % (len(written), ",".join(sorted(set(written))) or "none")


def carry_over_stale(lab, repo, rows, releases, now_ts, logline=None, dry_run=False):
    relay = os.path.join(lab, "relay")
    by_id = {r["id"]: r for r in rows}
    carry_moves, carry_problems = [], []
    changed = False
    for name in pkg_files(os.path.join(relay, "running")):
        if is_out_of_time(name) or SKIP_RE.search(name):
            continue
        path = os.path.join(relay, "running", name)
        worker = header(path, "worker").lower() or "cod"
        if worker != "cod":
            continue
        if relay_lease and relay_lease.is_alive(relay_lease.read_lease(lab, name), now_ts):
            continue   # T-234: a live lease (cursor moved lately) is never carried away; only the queue keeper moves a package out of running/
        t = tid(name)
        if t not in by_id:
            continue
        row = by_id[t]
        if is_out_of_time(row["text"]) or is_out_of_time(row.get("status_cell", "")):
            continue
        if row["status"].lower() == "done":
            continue
        pkg = pkg_num(name)
        if not pkg:
            continue
        act = package_activity_ts(lab, relay, name)
        if act is None or (now_ts - act) < CARRY_HOURS * 3600:
            continue
        branch = "r1/pkg-%s" % pkg
        commit_ts = branch_last_commit_ts(repo, branch)
        if commit_ts is not None and (now_ts - commit_ts) < CARRY_HOURS * 3600:
            continue
        old_release = row["release"]
        new_release = next_release(releases, old_release)
        if not new_release:
            carry_problems.append("%s stuck but no next release after %s" % (name, old_release))
            continue
        new_status = carried_note(row.get("status_cell", row["status"]), old_release)
        row["status_cell"] = new_status
        row["status"] = new_status.split(" - ")[0].strip()
        row["release"] = new_release
        row["text"] = replace_row_release(row["text"], new_release, new_status)
        carry_moves.append(("running", "later", name))
        changed = True
        if logline:
            logline("carry-over: %s T-%03d %s -> %s (no activity/commits for %dh)" % (name, t, old_release, new_release, CARRY_HOURS))
    if changed and not dry_run:
        write_roadmap_rows(os.path.join(lab, "docs", "ROADMAP.md"), rows)
    return carry_moves, carry_problems


def plan_run(lab, repo=None, now_ts=None, logline=None, dry_run=False):
    roadmap = os.path.join(lab, "docs", "ROADMAP.md")
    rows = parse_roadmap(roadmap)
    releases = sorted({r["release"] for r in rows if r["release"]}, key=rel_key)
    now_ts = time.time() if now_ts is None else now_ts
    carry_moves, carry_problems = carry_over_stale(lab, repo, rows, releases, now_ts, logline, dry_run=dry_run)
    if carry_moves and not dry_run:
        rows = parse_roadmap(roadmap)
    by_id = {r["id"]: r for r in rows}
    releases = sorted({r["release"] for r in rows if r["release"]}, key=rel_key)
    # Active release: the lowest-numbered release with an "In progress" task, else the lowest with a
    # "To do" task (not the first row in file order, which picks a later release when a task was moved there).
    active = next((rel for rel in releases if any(r["release"] == rel and r["status"].lower() == "in progress" for r in rows)), None)
    if not active:
        active = next((rel for rel in releases if any(r["release"] == rel and r["status"].lower() in ("to do", "planned") for r in rows)), None)
    relay = os.path.join(lab, "relay")
    moves, problems = [], list(carry_problems)
    done_names = set(pkg_files(os.path.join(relay, "done")))
    for sub in ("running", "inbox"):
        for f in pkg_files(os.path.join(relay, sub)):
            t = tid(f)
            if t in by_id and by_id[t]["status"].lower() == "done":
                if f in done_names:
                    problems.append("%s already in done, left in %s" % (f, sub))
                else:
                    moves.append((sub, "done", f))
                    done_names.add(f)
    moved_out = {(s, f) for s, _, f in moves} | {(s, f) for s, _, f in carry_moves}
    active_now = [f for sub in ("inbox", "running") for f in pkg_files(os.path.join(relay, sub)) if (sub, f) not in moved_out]
    artifacts = artifact_ids(relay)
    met = artifacts | (relay_lease.satisfied_after(lab, filed=False) if relay_lease else set())   # T-848: what an `after:` accepts
    depth = queue_depth(lab)
    where = {f: sub for sub in ("inbox", "running") for f in pkg_files(os.path.join(relay, sub))}
    worker_of = lambda f: header(os.path.join(relay, where.get(f, "inbox"), f), "worker").lower() or "cod"
    is_mcp = lambda f: header(os.path.join(relay, "later", f), "needs_mcp").lower() == "yes"

    def startable(f, sub="inbox"):
        if pkg_num(f) in artifacts or SKIP_RE.search(f) or is_out_of_time(f):
            return False
        t = tid(f)
        if t in by_id and by_id[t]["status"].lower() not in ("to do", "planned"):
            return False
        p = os.path.join(relay, sub, f)
        if header(p, "needs_owner").lower() == "yes" or "[owner]" in read(p).lower():
            return False
        if any(d not in met for d in re.findall(r"\d+", header(p, "after"))):
            return False
        return True

    loaded = {w: 0 for w in WORKERS}
    for f in pkg_files(os.path.join(relay, "inbox")):
        if ("inbox", f) in moved_out or not startable(f):
            continue
        w = worker_of(f)
        if w in loaded:
            loaded[w] += 1

    def candidate(f, any_release):
        if ("later", f) in {(x, n) for x, _, n in carry_moves}:   # T-211: a carried-over package stays in later
            return None
        if pkg_num(f) in artifacts or SKIP_RE.search(f) or is_out_of_time(f):
            return None
        t = tid(f)
        if t not in by_id:
            return None
        r = by_id[t]
        p = os.path.join(relay, "later", f)
        if (not any_release and r["release"] != active) or r["status"].lower() not in ("to do", "planned"):
            return None
        if "[owner]" in r["text"].lower() or header(p, "needs_owner").lower() == "yes":
            return None
        if header(p, "switch").lower() == "off":   # T-843: the owner switched this task off on the console
            return None
        if any(d not in met for d in re.findall(r"\d+", header(p, "after"))):
            return None
        return (is_mcp(f), rel_key(r["release"]) if any_release else (0,), r["idx"], f)

    later_files = pkg_files(os.path.join(relay, "later"))
    worker_later = lambda f: header(os.path.join(relay, "later", f), "worker").lower() or "cod"
    promoted = set()

    def promote(f):
        w = worker_later(f)
        if w not in loaded or loaded[w] >= depth:
            return False
        moves.append(("later", "inbox", f))
        active_now.append(f)
        loaded[w] += 1
        promoted.add(f)
        return True

    for _, _, _, f in sorted(c for c in (candidate(f, False) for f in later_files) if c):
        promote(f)
    for w in sorted(set(WORKERS) | {worker_later(f) for f in later_files}):
        if loaded.get(w, 0) >= depth:
            continue
        cands = sorted(c for c in (candidate(f, True) for f in later_files
                                   if f not in promoted and worker_later(f) == w) if c)
        plain = [c for c in cands if not c[0]]
        for _, _, _, f in plain + [c for c in cands if c[0]]:
            if loaded.get(w, 0) >= depth:
                break
            promote(f)

    skipped_result = [f for f in later_files if pkg_num(f) in artifacts]
    free = {w: max(0, depth - loaded[w]) for w in WORKERS}
    created, skipped = refill_from_roadmap(lab, rows, active, max_parallel(lab), artifacts, dry_run=dry_run, free=free)
    active_now.extend(c["name"] for c in created)
    for c in created:
        if c["worker"] in loaded:
            loaded[c["worker"]] += 1
    if created and logline:
        logline("refill: created %s" % ", ".join("%s worker=%s T-%03d" % (c["name"], c["worker"], c["task_id"]) for c in created))
    if skipped and logline:
        logline("refill: %s" % "; ".join("skip: %s" % s for s in skipped))

    missing = sum(max(0, depth - loaded[w]) for w in WORKERS)
    note, note_written = update_queue_note(lab, loaded, depth, missing, dry_run=dry_run)
    refill = ""
    if promoted or created or skipped_result or note_written:
        refill = ("refill reason=below target target=%d startable=%d/%d promoted_later=%d "
                  "created_roadmap=%d skip_result=%d missing=%d" % (
                      depth, loaded["cod"], loaded["opencode"], len(promoted), len(created),
                      len(skipped_result), missing))
        if logline:
            logline(refill)
    if note_written and logline:
        logline("queue empty: note=plan/QUEUE-EMPTY.md %s" % note)
    counts = {"To do": 0, "Planned": 0, "In progress": 0, "Done": 0}
    for r in rows:
        for k in counts:
            if r["status"].lower() == k.lower():
                counts[k] += 1
    ready = None
    if active:
        prev = [rel for rel in releases if rel_key(rel) < rel_key(active)]
        cand = prev[-1] if prev else None
    else:
        cand = releases[-1] if releases else None
    if cand and all(r["status"].lower() == "done" for r in rows if r["release"] == cand):
        ready = cand
    return {"active": active, "counts": counts, "moves": carry_moves + moves, "problems": problems,
            "ready": ready, "queue": [f for f in active_now], "carried": [m[2] for m in carry_moves],
            "refill": refill, "created": created, "skipped": skipped, "note_written": note_written}


def run_integrate(args, lab):
    kit = os.path.dirname(os.path.abspath(__file__))
    if args.integrate_cmd is not None and not args.integrate_cmd.strip():
        return "integrate: disabled (empty --integrate-cmd)"
    if args.integrate_cmd:
        cmd = shlex.split(args.integrate_cmd)
    else:
        script = os.path.join(kit, "integrate.py")
        if not os.path.isfile(script):
            return "integrate: not installed"
        repo = args.repo or os.path.dirname(kit)
        cmd = [sys.executable, script, "--repo", repo, "--target", args.target, "--lab", lab, "--json"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=args.integrate_timeout, encoding="utf-8", errors="replace")
    except Exception as e:  # noqa
        return "integrate: failed (%s)" % type(e).__name__
    return "integrate: ok" if r.returncode == 0 else "integrate: failed rc=%d" % r.returncode


def release_step(repo, lab, log):
    """Rebuild the kit wiki from the manual and deny edits to the vault raw folder. Returns a short status."""
    script = os.path.join(repo, "tools", "build_kit_wiki.py")
    if not os.path.isfile(script):
        log("release step: kit wiki builder not installed")
        return "kit wiki: builder missing"
    try:
        r = subprocess.run([sys.executable, script], cwd=repo, capture_output=True, text=True,
                           timeout=180, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        log("release step: kit wiki build failed")
        return "kit wiki: build failed"
    if r.returncode != 0:
        log("release step: kit wiki build failed: %s" % ((r.stdout or r.stderr).strip())[:200])
        return "kit wiki: build failed"
    log("release step: " + (r.stdout or "").strip()[:200])
    state = "kit wiki: rebuilt"
    if lab and lab_permissions.vault_raw_rule():
        try:
            changed, msg = lab_permissions.ensure_vault_rule(lab)
            good = changed or "already present" in msg
        except (OSError, ValueError) as e:
            msg = "vault rule failed: %s" % e
            good = False
        log("release step: " + msg)
        state += "; vault raw: protected" if good else "; vault raw: failed"
    else:
        state += "; vault raw: none"
    return state


def section_body(p, now, integ, release="", op_stall=""):
    mv = ["%s -> %s: %s" % m for m in p["moves"]]
    lines = ["- time: %s" % now,
             "- active release: %s" % (p["active"] or "none"),
             "- To do %d / Planned %d / In progress %d / Done %d" % (p["counts"]["To do"], p["counts"]["Planned"], p["counts"]["In progress"], p["counts"]["Done"]),
             "- queue (inbox+running): %s" % (", ".join(p["queue"]) or "empty"),
             "- moved: %s" % ("; ".join(mv) or "nothing"),
             "- skipped: %s" % ("; ".join(p.get("skipped", [])) or "nothing"),
             "- %s" % integ,
             "- problems: %s" % ("; ".join(p["problems"]) or "none")]
    if release:
        lines.insert(-1, "- release step: %s" % release)
    if op_stall:
        lines.insert(-1, "- opencode: %s" % op_stall)
    if p["ready"]:
        lines.append("RELEASE %s READY" % p["ready"])
    return "\n".join(lines) + "\n"


def strip_time(body):
    skip = ("- time:",) + (("- moved:",) if "- moved: nothing" in body else ())
    return "\n".join(l for l in body.split("\n") if not l.startswith(skip))


def update_status(path, body):
    text = read(path) if os.path.isfile(path) else ""
    m = re.search(r"^%s[ \t]*\n(.*?)(?=^## |\Z)" % re.escape(SECTION), text, re.M | re.S)
    new = SECTION + "\n" + body + "\n"
    if m:
        old = "\n".join(l for l in m.group(1).split("\n") if not l.startswith("- moved:"))
        if "- moved: nothing" in body and strip_time(old).strip() == strip_time(body).strip():
            return False
        text = text[:m.start()] + new + text[m.end():]
    else:
        text = text + ("" if not text or text.endswith("\n") else "\n") + ("\n" if text else "") + new
    write(path, text)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab", required=True)
    ap.add_argument("--repo")
    ap.add_argument("--target", default="release/ibrido-0")
    ap.add_argument("--integrate-cmd")
    ap.add_argument("--integrate-timeout", type=int, default=900)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    lab = os.path.abspath(args.lab)
    kit = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.abspath(args.repo) if args.repo else os.path.dirname(kit)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log = os.path.join(lab, "logs", "orchestrator.log")

    events = []

    def logline(msg):
        events.append(str(msg))

    docs = os.path.join(lab, "docs")
    for lk in LOCKS:
        path = os.path.join(docs, lk)
        if os.path.exists(path) and relay_lease and not args.dry_run and relay_lease.retire_dead_lock(path):
            logline("dead roadmap lock retired: %s" % lk)
            append_log(log, "dead roadmap lock retired (%s)" % lk, now, False)
        if os.path.exists(path):
            append_log(log, "roadmap locked (%s): nothing done" % lk, now, args.dry_run)
            print(_msg("orchestrate.roadmap_locked_nothing_done"))
            return 1
    if not args.dry_run and relay_lease and not relay_lease.enter_cycle(lab):
        append_log(log, "locked: another guardian cycle holds the lab lock, nothing done", now, False)
        print(_msg("orchestrate.locked_another_cycle_is_running"))
        return 0
    try:
        return _main_locked(args, lab, kit, repo, now, log, events, logline)
    finally:
        if relay_lease and not args.dry_run:
            relay_lease.release_cycle_lock(lab)


def _main_locked(args, lab, kit, repo, now, log, events, logline):
    now_ts = time.time()
    try:
        p = plan_run(lab, repo=repo, now_ts=now_ts, logline=logline, dry_run=args.dry_run)
    except (ValueError, OSError) as e:
        append_log(log, "roadmap unreadable (%s): nothing done" % e, now, args.dry_run)
        print(_msg("orchestrate.roadmap_unreadable") % e)
        return 1
    relay = os.path.join(lab, "relay")
    if args.dry_run:
        for s, d, f in p["moves"]:
            print(_msg("orchestrate.would_move") % (f, s, d))
        for c in p["created"]:
            print(_msg("orchestrate.would_create_worker_task_t") % (c["path"], c["worker"], c["task_id"]))
        for s in p["skipped"]:
            print("skip: %s" % s)
        print("would run integrate" if (args.integrate_cmd or (args.integrate_cmd is None and os.path.isfile(os.path.join(kit, "integrate.py")))) else "integrate: not installed")
        if p["ready"]:
            print(_msg("orchestrate.would_create_one_docs_package") % p["ready"])
            print(_msg("orchestrate.would_rebuild_kit_wiki_append"))
        else:
            print(_msg("orchestrate.would_append_a_consumption_snapshot"))
        print(section_body(p, now, "integrate: (dry run)"))
        return 0
    for s, d, f in p["moves"]:
        os.makedirs(os.path.join(relay, d), exist_ok=True)
        shutil.move(os.path.join(relay, s, f), os.path.join(relay, d, f))
    telemetry_step(lab, p["moves"], logline)
    integ = run_integrate(args, lab)
    resume = os.path.join(lab, "plan", "RESUME-opencode.md")
    resume_before = read(resume) if os.path.isfile(resume) else None
    op_stall = check_stale_heartbeat(lab, logline)
    resume_changed = (read(resume) if os.path.isfile(resume) else None) != resume_before
    # Run the release step once per release: the READY line in FEEDBACK-FROM-COD.md is the marker
    # (the guardian calls this script many times a minute; a wiki rebuild every call is a waste).
    fb0 = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
    seen = bool(p["ready"]) and ("RELEASE %s READY" % p["ready"]) in (read(fb0).split("\n") if os.path.isfile(fb0) else [])
    release_force = bool(p["ready"]) and not seen
    release = release_step(repo, lab, logline) if release_force else ""
    docs_pkg = ""
    if release_force:
        try:
            from pkg_split import docs_release_package
            rep = docs_release_package(lab, release=p["ready"])
            docs_pkg = rep.get("package", "")
            if rep.get("reason"):
                logline("docs package: %s" % rep["reason"])
        except Exception as e:
            logline("docs package failed: %s" % e)
    if docs_pkg:
        release += "; docs package: %s" % docs_pkg
    consumption_step(lab, repo, logline, label=(p["ready"] if release_force else p["active"]), force=release_force)
    body = section_body(p, now, integ, release, op_stall)
    status_changed = update_status(os.path.join(lab, "plan", "STATUS.md"), body)
    ready_written = False
    if p["ready"]:
        fb = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
        line = "RELEASE %s READY" % p["ready"]
        old = read(fb) if os.path.isfile(fb) else ""
        if line not in old.split("\n"):
            write(fb, old + ("" if not old or old.endswith("\n") else "\n") + line + "\n")
            ready_written = True
    summary = "release=%s todo=%d inprog=%d done=%d queue=%s moved=%s %s problems=%s opencode=%s | %s" % (
        p["active"] or "none", p["counts"]["To do"], p["counts"]["In progress"], p["counts"]["Done"],
        ",".join(p["queue"]) or "empty", ";".join("%s>%s:%s" % m for m in p["moves"]) or "nothing", integ,
        ";".join(p["problems"]) or "none", op_stall or "opencode poll fresh", "; ".join(events))
    if p["moves"] or p["created"] or p["note_written"] or status_changed or ready_written or release_force or resume_changed:
        append_log(log, summary, now, args.dry_run)
    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
