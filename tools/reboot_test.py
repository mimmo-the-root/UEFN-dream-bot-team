#!/usr/bin/env python3
"""Read-only reboot test of the automatic cycle: plan, clean-state check and minute sampling."""
import argparse
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STOP_LINES = [
    "console: agent-console-server.py and agent-console-server.ps1 (report only, never stop)",
    "guardian: pipeline_guardian.py supervise (report only, never stop)",
    "watchdog: tools/watchdog.py cycles (report only, never stop)",
    "orchestrate: tools/orchestrate.py cycles (report only, never stop)",
    "Cod runs: relay/running packages with worker: cod (report only, never requeue)",
    "OpenCode runs: relay/running packages with worker: opencode and its wake lease (report only, never requeue)",
    "stale pids: relay lease pids whose process is gone (report only, never kill)",
]

START_FILES = (
    ("router", "start-router.cmd"),
    ("pipeline", "hooks/ensure-pipeline.ps1"),
    ("console", "hooks/console-restart.cmd"),
)

PS = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'pipeline_guardian' } | ForEach-Object { "
      "[pscustomobject]@{pid=[int]$_.ProcessId; ppid=[int]$_.ParentProcessId; "
      "created=[double]($_.CreationDate.ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds; cmd=$_.CommandLine} } "
      "| ConvertTo-Json -Compress")


def read_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def norm(p):
    return os.path.normcase(os.path.normpath(str(p).replace("/", os.sep).replace("\\", os.sep))).strip('"')


def pid_alive(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        if os.name == "nt":
            import ctypes
            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return False
            code = ctypes.c_ulong(0)
            got = ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
            ctypes.windll.kernel32.CloseHandle(handle)
            return bool(got) and code.value == 259
        os.kill(pid, 0)
        return True
    except Exception:
        return False


def list_files(path):
    try:
        return sorted(n for n in os.listdir(path) if not n.startswith(".") and os.path.isfile(os.path.join(path, n)))
    except OSError:
        return []


def default_kit(lab):
    p = ROOT
    while p and p != os.path.dirname(p):
        if os.path.isdir(os.path.join(p, ".git")):
            return p
        p = os.path.dirname(p)
    p = os.path.abspath(lab)
    return os.path.dirname(p) if os.path.basename(p).lower() == "claude" else p


def live_processes():
    try:
        if os.name == "nt":
            r = subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True, timeout=60)
            data = json.loads(r.stdout.strip() or "[]")
            return [data] if isinstance(data, dict) else data
        r = subprocess.run(["ps", "-eo", "pid=,ppid=,etimes=,args="], capture_output=True, text=True, timeout=30)
        now, rows = time.time(), []
        for line in r.stdout.splitlines():
            parts = line.split(None, 3)
            if len(parts) == 4 and "pipeline_guardian" in parts[3]:
                rows.append({"pid": int(parts[0]), "ppid": int(parts[1]), "created": now - int(parts[2]), "cmd": parts[3]})
        return rows
    except Exception:
        return []


def live_git(kit):
    try:
        branch = subprocess.run(["git", "-C", kit, "branch", "--show-current"], capture_output=True, text=True, timeout=30).stdout.strip()
        dirty = subprocess.run(["git", "-C", kit, "status", "--porcelain"], capture_output=True, text=True, timeout=30).stdout.strip()
        return {"branch": branch, "clean": not dirty}
    except Exception:
        return {"branch": "", "clean": False}


def guardian_instances(procs, lab):
    lab_low = norm(lab).replace(os.sep, "\\").lower()
    mine = []
    for p in procs or []:
        cmd = str(p.get("cmd") or "")
        low = cmd.replace("/", "\\").lower()
        if "pipeline_guardian.py" not in low or "supervise" not in low:
            continue
        if "guardian_watch" in low or "reboot_test" in low:
            continue
        if "--lab" in low and lab_low not in low:
            continue
        mine.append(p)
    pids = {int(p.get("pid") or 0) for p in mine}
    return [p for p in mine if int(p.get("ppid") or 0) not in pids]


def clean_state(lab, kit=None, now=None):
    now = time.time() if now is None else now
    kit = kit or default_kit(lab)
    rows = []

    procs = read_json(os.path.join(lab, "logs", "reboot-test-procs.json"))
    if procs is None:
        procs = live_processes()
    instances = guardian_instances(procs, lab)
    rows.append(("guardian", len(instances) == 1, "%d instance%s" % (len(instances), "" if len(instances) == 1 else "s")))

    inbox = list_files(os.path.join(lab, "relay", "inbox"))
    running = list_files(os.path.join(lab, "relay", "running"))
    later = list_files(os.path.join(lab, "relay", "later"))
    queue_ok = bool(inbox or running) or not later
    rows.append(("queues", queue_ok, "inbox %d, running %d, later %d" % (len(inbox), len(running), len(later))))

    git = read_json(os.path.join(lab, "logs", "reboot-test-git.json"))
    if git is None:
        git = live_git(kit)
    branch = str(git.get("branch") or "")
    release_ok = branch.startswith("release/") and bool(git.get("clean"))
    rows.append(("release", release_ok, "branch %s, clean %s" % (branch or "none", bool(git.get("clean")))))

    lock = os.path.join(lab, "logs", "pipeline-guardian.lock")
    if os.path.isfile(lock):
        age = (now - os.path.getmtime(lock)) / 60.0
        data = read_json(lock, {})
        if isinstance(data, dict):
            pid = data.get("pid")
            alive = pid_alive(pid)
            lock_ok = alive and -1 <= age <= 15
            lock_note = "lock pid %s (%s), age %d min" % (pid, "live" if alive else "dead", int(max(age, 0)))
        else:
            lock_ok = 0 <= age <= 15
            lock_note = "plain lock age %d min" % int(max(age, 0))
    else:
        lock_ok, lock_note = True, "no lock"
    rows.append(("lock", lock_ok, lock_note))

    budget_path = os.path.join(lab, "relay", "outbox", "budget.json")
    budget = read_json(budget_path, {})
    pct = budget.get("weekly_used_pct") if isinstance(budget, dict) else None
    budget_ok = isinstance(pct, (int, float)) and not isinstance(pct, bool) and 0 <= pct <= 100
    rows.append(("budget", budget_ok, "weekly_used_pct=%s" % pct))
    return rows


def print_check(rows):
    for name, ok, note in rows:
        print("%s: %s (%s)" % (name, "PASS" if ok else "FAIL", note))
    passed = sum(1 for _, ok, _ in rows if ok)
    print("RESULT %s %d/%d" % ("PASS" if passed == len(rows) else "FAIL", passed, len(rows)))


def plan(lab, kit=None):
    kit = kit or default_kit(lab)
    print("STOP LIST (report only, no action)")
    for line in STOP_LINES:
        print("- " + line)
    print("CLEAN START COMMANDS (from kit start script, report only)")
    found = False
    for label, rel in START_FILES:
        path = os.path.join(lab, rel) if label != "console" else os.path.join(kit, "project-template", "Claude", "hooks", os.path.basename(rel))
        for raw in read_text(path).splitlines():
            line = raw.strip()
            if not line or line.startswith("rem "):
                continue
            if re.match(r"^start\s", line, re.I):
                print("- " + line)
                found = True
            elif "Start-Process" in line:
                for part in re.findall(r"Start-Process\s+[^;\n]+", line):
                    print("- " + part.strip().rstrip("}").strip())
                    found = True
    if not found:
        print("- none found")
    print("RESULT PLAN 2 sections")


def count_done(lab):
    n = 0
    for line in read_text(os.path.join(lab, "docs", "ROADMAP.md")).splitlines():
        if line.startswith("| T-"):
            cells = [c.strip() for c in line.split("|")]
            if "Done" in cells:
                n += 1
    return n


def log_lines(lab, token):
    return [ln.strip() for ln in read_text(os.path.join(lab, "logs", "orchestrator.log")).splitlines() if token in ln][-20:]


def row_has_reason(row):
    if isinstance(row, dict):
        if row.get("reason"):
            return True
        line = str(row.get("text") or "")
    else:
        line = str(row)
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return any(c and c.lower() not in ("-", "none", "n/a") for c in cells[2:])


def status_red_rows(lab):
    rows = []
    for line in read_text(os.path.join(lab, "plan", "STATUS.md")).splitlines():
        low = line.lower()
        if any(m in low for m in ("blocked", "failed", "fail ", "[red]", "🔴")):
            rows.append({"text": line.strip(), "reason": line.strip() if row_has_reason(line) else ""})
    return rows


def collect_sample(lab, now):
    state = read_json(os.path.join(lab, "logs", "watchdog-state.json"), {})
    idle = float(state.get("idle_minutes") or 0)
    if str(state.get("last_cod") or "") == "idle" and state.get("last_run"):
        idle += min(max((now - float(state["last_run"])) / 60.0, 0.0), 10)
    status = read_text(os.path.join(lab, "plan", "STATUS.md"))
    m = re.search(r"^inbox:\s*(\d+)", status, re.M)
    ready = int(m.group(1)) if m else len(list_files(os.path.join(lab, "relay", "inbox")))
    return {"ts": now, "idle_minutes": idle, "ready": ready, "done_count": count_done(lab),
            "red_rows": status_red_rows(lab), "refills": log_lines(lab, "refill:"),
            "integrations": log_lines(lab, "integrate:")}


def watch_verdict(samples):
    bad_idle = [s for s in samples if float(s.get("idle_minutes") or 0) > 10 and int(s.get("ready") or 0) > 0]
    bad_red = [(s.get("ts"), row) for s in samples for row in s.get("red_rows") or [] if not row_has_reason(row)]
    counts = [int(s.get("done_count") or 0) for s in samples]
    done_ok = bool(counts) and counts[-1] > 0 and all(b >= a for a, b in zip(counts, counts[1:]))
    refills = [x for s in samples for x in (s.get("refills") or [])]
    integrations = [x for s in samples for x in (s.get("integrations") or []) if "failed" not in str(x).lower()]
    rows = [
        ("idle", not bad_idle, "max idle %s min with ready %s" % (
            max([int(float(s.get("idle_minutes") or 0)) for s in samples] or [0]),
            max([int(s.get("ready") or 0) for s in samples] or [0]))),
        ("red rows", not bad_red, "%d unexplained" % len(bad_red)),
        ("done count", done_ok, "%s" % " -> ".join(str(c) for c in counts)),
        ("refills", bool(refills), "%d" % len(refills)),
        ("integrations", bool(integrations), "%d ok" % len(integrations)),
    ]
    return rows, bad_idle, bad_red, refills, integrations


def report_text(day, samples, verdict, source):
    rows, bad_idle, bad_red, refills, integrations = verdict
    passed = sum(1 for _, ok, _ in rows if ok)
    counts = [int(s.get("done_count") or 0) for s in samples]
    origin = "Fixture data supplied with --samples, not a live run." if source == "fixture" else "Read-only files in the lab."
    out = ["# Reboot test %s" % day, "", "Samples: %d. %s No process was stopped, moved or deleted." % (len(samples), origin), "",
           "## Worker idle with ready work > 10 min", ""]
    for s in bad_idle:
        out.append("- ts %s: idle %s min with %s ready" % (s.get("ts"), s.get("idle_minutes"), s.get("ready")))
    if not bad_idle:
        out.append("- none")
    out += ["", "## Red rows without a reason", ""]
    for ts, row in bad_red:
        out.append("- ts %s: %s" % (ts, row.get("text") if isinstance(row, dict) else row))
    if not bad_red:
        out.append("- none")
    out += ["", "## Done count over time", "", "- " + (" -> ".join(str(c) for c in counts) or "none"), "",
            "## Refills", ""]
    out += ["- " + str(x) for x in refills] or ["- none"]
    out += ["", "## Integrations", ""]
    out += ["- " + str(x) for x in integrations] or ["- none"]
    out += ["", "## PASS/FAIL criteria", ""]
    for name, ok, note in rows:
        out.append("- %s: %s (%s)" % ("PASS" if ok else "FAIL", name, note))
    out += ["", "RESULT %s %d/%d" % ("PASS" if passed == len(rows) else "FAIL", passed, len(rows))]
    return "\n".join(out) + "\n"


def watch(lab, minutes, samples=None, interval=60, now=None, day=None, sleep=None, source="live"):
    now = time.time() if now is None else now
    sleep = time.sleep if sleep is None else sleep
    if samples is None:
        samples = [collect_sample(lab, now)]
        for _ in range(1, max(1, minutes)):
            sleep(interval)
            now += interval
            samples.append(collect_sample(lab, now))
    else:
        samples = [s if isinstance(s, dict) else collect_sample(lab, now) for s in samples]
    day = day or time.strftime("%Y-%m-%d", time.localtime(now))
    verdict = watch_verdict(samples)
    path = os.path.join(lab, "plan", "REBOOT-TEST-%s.md" % day)
    write_text(path, report_text(day, samples, verdict, source))
    print("REPORT %s" % path)
    for name, ok, note in verdict[0]:
        print("%s: %s (%s)" % (name, "PASS" if ok else "FAIL", note))
    passed = sum(1 for _, ok, _ in verdict[0] if ok)
    print("RESULT %s %d/%d" % ("PASS" if passed == len(verdict[0]) else "FAIL", passed, len(verdict[0])))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only reboot test of the automatic cycle")
    ap.add_argument("--lab", default=os.path.join(os.getcwd(), "Claude"))
    ap.add_argument("--kit", default=None)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--watch", type=int, metavar="MINUTES")
    ap.add_argument("--samples", help="JSON list of fake minute samples for --watch")
    ap.add_argument("--interval", type=float, default=60)
    ap.add_argument("--now", type=float, default=None)
    ap.add_argument("--date", default=None)
    a = ap.parse_args(argv)
    lab = os.path.abspath(a.lab)
    kit = os.path.abspath(a.kit) if a.kit else default_kit(lab)
    if a.plan:
        plan(lab, kit)
    elif a.check:
        print_check(clean_state(lab, kit, a.now))
    else:
        samples = read_json(a.samples, []) if a.samples else None
        watch(lab, a.watch, samples=samples, interval=a.interval, now=a.now, day=a.date,
              source="fixture" if a.samples else "live")
    return 0


if __name__ == "__main__":
    sys.exit(main())
