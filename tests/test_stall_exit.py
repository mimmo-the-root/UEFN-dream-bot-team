#!/usr/bin/env python3
"""T-191 acceptance: the pipeline guardian requeues stalled packages and keeps cycling (T-856), using temp labs only."""
import json
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)
os.environ["UEFN_KIT_NO_CONSOLE"] = "1"
import pipeline_guardian as pg  # noqa: E402

STEP = '''import sys
if sys.argv[1] == "bad":
    sys.exit(1)
'''


def ok(condition, message):
    if not condition:
        raise AssertionError(message)


def make_lab(base, name, fail=False):
    root = os.path.join(base, name)
    lab = os.path.join(root, "Claude")
    for folder in ("config", "relay/inbox", "relay/running", "relay/done", "relay/outbox", "logs", "plan"):
        os.makedirs(os.path.join(lab, folder), exist_ok=True)
    os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(root, "global-settings.json")
    step = os.path.join(root, "step.py")
    with open(step, "w", encoding="utf-8", newline="\n") as f:
        f.write(STEP)
    components = [{"name": "one", "cmd": [sys.executable, step, "one"]}]
    if fail:
        components.append({"name": "bad", "cmd": [sys.executable, step, "bad"]})
    settings = os.path.join(lab, "config", "kit-settings.json")
    with open(settings, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"pipeline": {"enabled": True, "interval_min": 5, "components": components}}, f)
    return lab


def package(lab, name, minutes=None):
    path = os.path.join(lab, "relay", "running", name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-350\ntitle: stall fixture\nworker: cod\ndo: fixture\nrisk: low\n")
    if minutes is not None:
        moment = time.time() - minutes * 60
        os.utime(path, (moment, moment))
    return path


def note(path):
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip().lower().startswith("stall_note:")]
    except OSError:
        return ""
    return lines[0][len("stall_note:"):].strip() if lines else ""


def guardian_log(lab):
    return pg.read_text(pg.log_path(lab))


old_global = os.environ.get("KIT_GLOBAL_SETTINGS")
base = tempfile.mkdtemp(prefix="t191-stall-")
try:
    lab = make_lab(base, "stale")
    package(lab, "350-stale.md", 61)
    outcome = pg.supervise(lab, sleep=lambda seconds: None, max_cycles=3)
    ok(outcome == "rounds", "a stall ended the guardian: %s" % outcome)
    source = os.path.join(lab, "relay", "running", "350-stale.md")
    requeued = os.path.join(lab, "relay", "inbox", "350-stale.md")
    ok(not os.path.exists(source) and os.path.isfile(requeued), "stale package was not moved back to inbox")
    stale_note = note(requeued)
    ok("61 min" in stale_note, "requeue note misses the elapsed time: %s" % stale_note)
    ok("STALL" in guardian_log(lab), "stall was not reported in the guardian log")
    print("STALL 61min: 350-stale.md running -> inbox; note=%s" % stale_note)

    lab = make_lab(base, "repeat", fail=True)
    package(lab, "350-repeat.md")
    outcome = pg.supervise(lab, sleep=lambda seconds: None, max_cycles=3)
    log = guardian_log(lab)
    ok(outcome == "rounds", "a repeated failure ended the guardian: %s" % outcome)
    ok("same failure in 2 cycles" in log, "repeated failure reason missing: %s" % log)
    ok("cycle 3 | bad" in log, "guardian stopped working after two identical failures")
    repeat_note = note(os.path.join(lab, "relay", "inbox", "350-repeat.md"))
    ok("same failure in 2 cycles" in repeat_note, "repeat note missing: %s" % repeat_note)
    print("STALL repeat: 350-repeat.md requeued after 2 cycles; note=%s" % repeat_note)

    lab = make_lab(base, "flat")
    package(lab, "350-flat.md")
    outcome = pg.supervise(lab, sleep=lambda seconds: None, max_cycles=5)
    ok(outcome == "rounds", "a flat metric ended the guardian: %s" % outcome)
    ok("progress metric flat for 3 cycles" in guardian_log(lab), "flat metric reason missing")
    ok(note(os.path.join(lab, "relay", "inbox", "350-flat.md")), "flat metric package was not noted")
    print("STALL flat: 350-flat.md noted after 3 flat cycles")

    # T-856: queued work and no progress for a long time: never exit, wait longer each time, capped
    lab = make_lab(base, "forever")
    package(lab, "350-forever.md", 61)
    pauses = []
    outcome = pg.supervise(lab, sleep=pauses.append, max_cycles=20)
    ok(outcome == "rounds" and len(pauses) == 19, "guardian ended early: %s after %d pauses" % (outcome, len(pauses)))
    ok(pauses[0] == 600 and max(pauses) == pg.STALL_PAUSE_MAX_S, "pause does not grow to the cap: %s" % pauses)
    ok(os.path.isfile(os.path.join(lab, "relay", "inbox", "350-forever.md")), "queued package lost")
    print("STALL forever: 20 cycles, pauses %s..%s s" % (pauses[0], max(pauses)))
finally:
    if old_global is None:
        os.environ.pop("KIT_GLOBAL_SETTINGS", None)
    else:
        os.environ["KIT_GLOBAL_SETTINGS"] = old_global
    shutil.rmtree(base, ignore_errors=True)

print("test_stall_exit: ok")
