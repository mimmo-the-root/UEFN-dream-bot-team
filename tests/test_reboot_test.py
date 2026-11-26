#!/usr/bin/env python3
"""Tests for tools/reboot_test.py (pkg-456 / T-258). Fake folders only."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "reboot_test.py"


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], cwd=str(ROOT), capture_output=True,
                       text=True, timeout=60, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def make_lab(name, *, guardians=1, inbox=1, later=0, branch="release/stable-1.124.60", clean=True,
             lock_age=None, budget=True):
    lab = Path(tempfile.mkdtemp(prefix="rt-" + name))
    for d in ("relay/inbox", "relay/running", "relay/later", "relay/outbox", "logs", "plan", "docs"):
        (lab / d).mkdir(parents=True, exist_ok=True)
    procs = []
    for i in range(guardians):
        pid = 100 + i * 10
        procs.append({"pid": pid, "ppid": 1, "created": 1_800_000_000 - i, "cmd": 'py -3 tools/pipeline_guardian.py supervise --lab "%s"' % lab})
        procs.append({"pid": pid + 1, "ppid": pid, "created": 1_800_000_000 - i, "cmd": 'py -3 tools/pipeline_guardian.py supervise --lab "%s"' % lab})
    write_json(lab / "logs" / "reboot-test-procs.json", procs)
    write_json(lab / "logs" / "reboot-test-git.json", {"branch": branch, "clean": clean})
    write_json(lab / "relay" / "outbox" / "budget.json", {"weekly_used_pct": 42.5} if budget else {"weekly_used_pct": "oops"})
    for i in range(inbox):
        write_text(lab / "relay" / "inbox" / ("%03d-a.md" % i), "id: pkg-a\n")
    for i in range(later):
        write_text(lab / "relay" / "later" / ("%03d-l.md" % i), "id: pkg-l\n")
    write_text(lab / "docs" / "ROADMAP.md", "| ID | Feature | Status | Acceptance | Priority | Release |\n|---|---|---|---|---|---|\n| T-1 | a | Done | x | high | P0-R1 |\n| T-2 | b | Done | x | high | P0-R1 |\n")
    write_text(lab / "plan" / "STATUS.md", "cod: idle (last activity 8 min ago)\ninbox: %d\n" % inbox)
    write_text(lab / "logs" / "orchestrator.log", "2026-11-26 10:00:00 | refill: created 300-a worker=cod T-300\n2026-11-26 10:01:00 | integrate: ok\n")
    if lock_age is not None:
        lock = lab / "logs" / "pipeline-guardian.lock"
        write_text(lock, "1800000000")
        import os
        import time
        old = time.time() - lock_age * 60
        os.utime(lock, (old, old))
    return lab


def base_samples(done=(3, 4), idle=8, ready=1, red_rows=None, refills=1, integrations=1):
    out = []
    for i, n in enumerate(done):
        out.append({"ts": 1_800_000_000 + i * 60, "idle_minutes": idle, "ready": ready, "done_count": n,
                    "red_rows": red_rows or [], "refills": ["refill: created 300-a"] if refills else [],
                    "integrations": ["integrate: ok"] if integrations else []})
    return out


def watch_lab(name, samples):
    lab = make_lab(name)
    sf = lab / "logs" / "reboot-test-samples.json"
    write_json(sf, samples)
    return lab, sf


def check_result(code, out, label, expected):
    assert code == 0, "%s: rc=%s %s" % (label, code, out)
    assert expected in out, "%s: missing %r in %s" % (label, expected, out)


def test_plan_stop_list():
    lab = make_lab("plan-stop")
    code, out = run("--lab", lab, "--plan")
    check_result(code, out, "plan stop list", "STOP LIST")
    for token in ("console", "guardian", "watchdog", "orchestrate", "Cod runs", "OpenCode runs", "stale pids"):
        assert token in out, "plan stop list missing %s" % token
    print("  PASS plan: exact stop list printed")


def test_plan_start_commands():
    lab = make_lab("plan-start")
    kit = Path(tempfile.mkdtemp(prefix="rt-kit-"))
    write_text(lab / "start-router.cmd", '@echo off\nstart "Dream Router guardian" /min cmd /c py -3 fake_router.py supervise\n')
    write_text(lab / "hooks" / "ensure-pipeline.ps1", 'Start-Sleep -Milliseconds 500\nStart-Process -FilePath py -ArgumentList @("-3","fake_guard.py","supervise")\n')
    write_text(kit / "project-template" / "Claude" / "hooks" / "console-restart.cmd",
               'powershell -NoProfile -Command "Start-Process $exe -ArgumentList (\'fake_console.py\'); Start-Sleep -Milliseconds 700; Start-Process powershell"\n')
    code, out = run("--lab", lab, "--kit", kit, "--plan")
    check_result(code, out, "plan start commands", "CLEAN START COMMANDS")
    for token in ("fake_router.py supervise", "fake_guard.py", "fake_console.py"):
        assert token in out, "plan start commands missing %s" % token
    assert "Start-Sleep" not in out, "plan printed a wait, not a start command"
    print("  PASS plan: start commands read from fake scripts")


def test_check_guardian():
    lab = make_lab("guardian-ok", guardians=1)
    code, out = run("--lab", lab, "--check")
    check_result(code, out, "guardian ok", "guardian: PASS (1 instance)")
    bad = make_lab("guardian-bad", guardians=2)
    code, out = run("--lab", bad, "--check")
    assert code == 0 and "guardian: FAIL" in out and "RESULT FAIL" in out, out
    print("  PASS check: one guardian required")


def test_check_queues():
    lab = make_lab("queues-ok", inbox=1, later=0)
    code, out = run("--lab", lab, "--check")
    check_result(code, out, "queues ok", "queues: PASS")
    bad = make_lab("queues-bad", inbox=0, later=2)
    code, out = run("--lab", bad, "--check")
    assert code == 0 and "queues: FAIL" in out, out
    print("  PASS check: empty queues fail when later is parked")


def test_check_release():
    lab = make_lab("release-ok")
    code, out = run("--lab", lab, "--check")
    check_result(code, out, "release ok", "release: PASS")
    bad = make_lab("release-bad", branch="r1/pkg-456", clean=False)
    code, out = run("--lab", bad, "--check")
    assert code == 0 and "release: FAIL" in out, out
    print("  PASS check: live tree must be a clean release branch")


def test_check_lock():
    lab = make_lab("lock-ok", lock_age=None)
    code, out = run("--lab", lab, "--check")
    check_result(code, out, "lock ok", "lock: PASS")
    bad = make_lab("lock-bad", lock_age=45)
    code, out = run("--lab", bad, "--check")
    assert code == 0 and "lock: FAIL" in out, out
    print("  PASS check: stale guardian lock detected")


def test_check_lock_pid():
    live = make_lab("lock-pid-live", lock_age=None)
    write_json(live / "logs" / "pipeline-guardian.lock", {"pid": os.getpid(), "time": "2026-11-26T13:00:00"})
    code, out = run("--lab", live, "--check")
    check_result(code, out, "lock live pid", "lock: PASS")
    dead = make_lab("lock-pid-dead", lock_age=None)
    write_json(dead / "logs" / "pipeline-guardian.lock", {"pid": 0, "time": "2026-11-26T13:00:00"})
    code, out = run("--lab", dead, "--check")
    assert code == 0 and "lock: FAIL" in out, out
    print("  PASS check: lock pid must be alive")


def test_check_budget():
    lab = make_lab("budget-ok")
    code, out = run("--lab", lab, "--check")
    check_result(code, out, "budget ok", "budget: PASS")
    bad = make_lab("budget-bad", budget=False)
    code, out = run("--lab", bad, "--check")
    assert code == 0 and "budget: FAIL" in out, out
    print("  PASS check: budget.json must be readable")


def watch_assert(name, samples, expected_result, expected_row, report_ok=True):
    lab, sf = watch_lab(name, samples)
    code, out = run("--lab", lab, "--watch", 2, "--samples", sf, "--date", "2026-11-26", "--interval", 0, "--now", 1_800_000_000)
    assert code == 0, "%s rc=%s %s" % (name, code, out)
    assert expected_row in out, "%s missing %r in %s" % (name, expected_row, out)
    assert expected_result in out, "%s missing %r in %s" % (name, expected_result, out)
    report = lab / "plan" / "REBOOT-TEST-2026-11-26.md"
    assert report.is_file(), "%s no report" % name
    text = report.read_text(encoding="utf-8")
    for heading in ("Worker idle with ready work > 10 min", "Red rows without a reason", "Done count over time",
                    "Refills", "Integrations", "PASS/FAIL criteria"):
        assert heading in text, "%s report missing %s" % (name, heading)
    if not report_ok:
        raise AssertionError(name)
    return text


def test_watch_idle():
    watch_assert("watch-idle", base_samples(idle=11, ready=2), "RESULT FAIL 4/5", "idle: FAIL")
    watch_assert("watch-idle-ok", base_samples(), "RESULT PASS 5/5", "idle: PASS")
    print("  PASS watch: idle worker with ready work > 10 min")


def test_watch_red_rows():
    samples = base_samples(red_rows=[{"text": "| T-9 | BLOCKED |", "reason": ""}])
    text = watch_assert("watch-red", samples, "RESULT FAIL 4/5", "red rows: FAIL")
    assert "| T-9 | BLOCKED |" in text
    print("  PASS watch: red row without a reason")


def test_watch_done_count():
    watch_assert("watch-done", base_samples(done=(4, 3)), "RESULT FAIL 4/5", "done count: FAIL")
    watch_assert("watch-done-ok", base_samples(), "RESULT PASS 5/5", "done count: PASS")
    print("  PASS watch: Done count over time")


def test_watch_refills():
    watch_assert("watch-refill", base_samples(refills=0), "RESULT FAIL 4/5", "refills: FAIL")
    watch_assert("watch-refill-ok", base_samples(), "RESULT PASS 5/5", "refills: PASS")
    print("  PASS watch: refills")


def test_watch_integrations():
    watch_assert("watch-integ", base_samples(integrations=0), "RESULT FAIL 4/5", "integrations: FAIL")
    watch_assert("watch-integ-ok", base_samples(), "RESULT PASS 5/5", "integrations: PASS")
    print("  PASS watch: integrations")


if __name__ == "__main__":
    names = sorted(n for n in globals() if n.startswith("test_"))
    for name in names:
        try:
            globals()[name]()
        except Exception as e:
            print("FAIL  %s: %s" % (name, e))
            sys.exit(1)
    print("%d/%d tests passed" % (len(names), len(names)))
