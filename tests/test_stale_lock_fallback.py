#!/usr/bin/env python3
"""Stale-lock fallback: an unremovable stale lock must be renamed, not block the writer."""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TS_SRC = os.path.join(ROOT, "project-template", "Claude", "hooks", "task_status.py")
Q_SRC = os.path.join(ROOT, "tools", "mcp_queue.py")
ROW = "| T-900 | Test row | To do | accept | P1 | P0-R2 | feature | test |"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_project(tmp):
    docs = os.path.join(tmp, "Claude", "docs")
    logs = os.path.join(tmp, "Claude", "logs")
    os.makedirs(docs)
    os.makedirs(logs)
    road = os.path.join(docs, "ROADMAP.md")
    with open(road, "w", encoding="utf-8", newline="\n") as f:
        f.write("| ID | Feature | Status |\n|---|---|---|\n" + ROW + "\n")
    lock = road + ".lock"
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        f.write("stale")
    old = time.time() - 100
    os.utime(lock, (old, old))
    return road, lock, logs, old


def deny(path, lock):
    return os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(lock))


def run_task_status(mode, batch=None):
    tmp = tempfile.mkdtemp(prefix="pkg457-task-status-")
    road, lock, logs, _old = make_project(tmp)
    TS = load("task_status_fallback", TS_SRC)
    TS.ROAD = road
    TS.LOG = os.path.join(logs, "task-status.log")
    lint = []
    TS._run_lint = lambda: (lint.append(1), (True, "docs format OK"))[1]
    orig_remove, orig_sleep = os.remove, TS.time.sleep

    def refuse_remove(path, *a, **k):
        if deny(path, lock):
            raise PermissionError(13, "Permission denied", path)
        return orig_remove(path, *a, **k)

    os.remove = refuse_remove
    TS.time.sleep = lambda _: None
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rc = TS.main(["--batch", batch] if mode == "batch" else ["T-900", "In progress", "step", "--pct", "30"])
    finally:
        os.remove = orig_remove
        TS.time.sleep = orig_sleep
    text = open(road, encoding="utf-8").read()
    log = open(TS.LOG, encoding="utf-8").read() if os.path.exists(TS.LOG) else ""
    renamed = [n for n in os.listdir(os.path.dirname(road)) if n.startswith("ROADMAP.md.lock.stale-")]
    assert rc == 0, (rc, out.getvalue())
    assert "In progress - 30% - step" in text, text
    assert len(renamed) == 1, renamed
    assert renamed[0].startswith("ROADMAP.md.lock.stale-"), renamed
    assert "stale lock could not be removed; renamed to" in log, log
    assert len([line for line in log.splitlines() if "renamed to" in line]) == 1, log
    assert "stale lock could not be removed" in out.getvalue(), out.getvalue()
    assert lint == [1], lint
    return renamed[0], out.getvalue()


def test_task_status_batch_renames_unremovable_stale_lock():
    tmp = tempfile.mkdtemp(prefix="pkg457-batch-")
    batch = os.path.join(tmp, "batch.txt")
    with open(batch, "w", encoding="utf-8", newline="\n") as f:
        f.write("T-900|In progress|step|30|0\n")
    _renamed, out = run_task_status("batch", batch)
    assert "Applied 1/1 updates" in out, out


def test_task_status_single_renames_unremovable_stale_lock():
    run_task_status("single")


def test_executor_lock_renames_unremovable_stale_lock():
    Q = load("mcp_queue_fallback", Q_SRC)
    tmp = tempfile.mkdtemp(prefix="pkg457-queue-")
    lock = os.path.join(tmp, "executor.lock")
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        f.write("stale")
    old = time.time() - 100
    os.utime(lock, (old, old))
    orig_unlink, orig_sleep = os.unlink, Q.time.sleep

    def refuse_unlink(path, *a, **k):
        if deny(path, lock):
            raise PermissionError(13, "Permission denied", path)
        return orig_unlink(path, *a, **k)

    os.unlink = refuse_unlink
    Q.time.sleep = lambda _: None
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            with Q.executor_lock(tmp, timeout=1) as acquired:
                assert acquired == lock, acquired
                assert os.path.exists(lock)
                fresh = os.path.getmtime(lock)
    finally:
        os.unlink = orig_unlink
        Q.time.sleep = orig_sleep
    renamed = [n for n in os.listdir(tmp) if n.startswith("executor.lock.stale-")]
    assert len(renamed) == 1, renamed
    assert fresh > old, (fresh, old)
    assert "executor lock could not be removed; renamed to" in out.getvalue(), out.getvalue()


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print("ok   %s" % name)
        except Exception as e:
            failed.append(name)
            print("FAIL %s: %s" % (name, e))
    if failed:
        print("\nFAILED: %s" % ", ".join(failed))
        return 1
    print("\nPASS stale_lock_fallback: %d/%d cases" % (len(tests), len(tests)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
