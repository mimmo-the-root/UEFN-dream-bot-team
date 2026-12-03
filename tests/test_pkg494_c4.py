#!/usr/bin/env python3
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import pipeline_guardian as pg

fails = []
originals = {n: getattr(pg, n) for n in ("lock_path", "read_lock", "pid_alive", "config", "run_cycle", "check_stall", "relay_lease", "disk_version", "newer_version", "log_path")}

with tempfile.TemporaryDirectory() as lab:
    os.makedirs(os.path.join(lab, "logs"), exist_ok=True)
    dead_lock = os.path.join(lab, "logs", "guardian.lock")
    with open(dead_lock, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"pid": 99999999, "time": "2026-11-27T00:00:00"}, f)
        f.write("\n")
    pg.lock_path = lambda _lab: dead_lock
    pg.read_lock = lambda _lab: {"pid": 99999999}
    pg.pid_alive = lambda _pid: False
    if pg.acquire_lock(lab):
        fails.append("guardian reclaimed another process's lock instead of failing closed")
    os.remove(dead_lock)

    log = os.path.join(lab, "logs", "pipeline-guardian.log")
    pg.config = lambda _lab: (True, 1, [])
    pg.run_cycle = lambda *_a, **_k: []
    pg.check_stall = lambda *_a, **_k: None
    pg.relay_lease = None
    pg.disk_version = lambda: "0"
    pg.newer_version = lambda _v: False
    pg.log_path = lambda _lab: log
    pg.supervise(lab, sleep=lambda _s: None, max_cycles=1, clock=lambda: 1000.0)
    lines = open(log, encoding="utf-8").read().splitlines() if os.path.isfile(log) else []
    if sum(1 for ln in lines if "watchdog: guardian cycle ran" in ln) != 1:
        fails.append("one guardian cycle did not write exactly one watchdog line")

for n, v in originals.items():
    setattr(pg, n, v)

if fails:
    print("FAIL test_pkg494_c4")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg-494 C4: exclusive fail-closed guardian lock and one watchdog line")
