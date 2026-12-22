#!/usr/bin/env python3
"""T-842: a manual lock is never reclaimed; the console may remove it, a dead owner's lock, or (confirmed) a hung one, never a
healthy one; status shows lock and lab. Temp labs only."""
import importlib.util
import json
import os
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)
sys.path.insert(0, os.path.join(root, "tools"))
import pipeline_guardian as pg  # noqa: E402

spec = importlib.util.spec_from_file_location("srv", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def lab_with(lock=None, age=0):
    lab = tempfile.mkdtemp(prefix="manual_lock_")
    os.makedirs(os.path.join(lab, "logs"))
    if lock is not None:
        with open(pg.lock_path(lab), "w", encoding="utf-8", newline="\n") as f:
            json.dump(lock, f)
        t = time.time() - age
        os.utime(pg.lock_path(lab), (t, t))
    return lab


def log(lab):
    return pg.read_text(pg.log_path(lab))


DEAD = 999999999

lab = lab_with()
code, res = srv.pipeline_control("lock", lab=lab)
check("lock writes a manual lock", code == 200 and pg.read_lock(lab).get("manual") is True and pg.read_lock(lab).get("by") == "console", res)
os.utime(pg.lock_path(lab), (time.time() - 90000, time.time() - 90000))
check("an old manual lock is 'manual', not stale", pg.lock_state(lab, 5)[0] == "manual")
check("a guardian never takes it", pg.acquire_lock(lab) is False and pg.read_lock(lab).get("manual") is True)
st = srv.pipeline_status(lab)
check("status shows the lock and the lab", st["lock"]["present"] and st["lock"]["manual"] and st["lock"]["age_s"] >= 89000 and st["lab"] == lab, st["lock"])
code, res = srv.pipeline_control("unlock", lab=lab)
check("unlock removes a manual lock and logs it", code == 200 and not os.path.exists(pg.lock_path(lab)) and "lock removed by console (manual lock)" in log(lab), res)
check("lock and unlock are logged", "lock set by hand (by console)" in log(lab))

lab = lab_with({"pid": DEAD}, age=10)
code, res = srv.pipeline_control("unlock", lab=lab)
check("dead owner: removed", code == 200 and not os.path.exists(pg.lock_path(lab)), res)

lab = lab_with({"pid": os.getpid()}, age=60)
code, res = srv.pipeline_control("unlock", lab=lab, confirm=True)
check("healthy guardian: refused even with confirm", code == 409 and os.path.exists(pg.lock_path(lab)), res)

lab = lab_with({"pid": os.getpid()}, age=3600)
code, res = srv.pipeline_control("unlock", lab=lab)
check("hung guardian: asks first, says the process is not stopped", code == 409 and res.get("need_confirm") and "does not stop" in res["error"] and os.path.exists(pg.lock_path(lab)), res)
code, res = srv.pipeline_control("unlock", lab=lab, confirm=True)
check("hung guardian confirmed: removed, not killed", code == 200 and not os.path.exists(pg.lock_path(lab)) and "process not killed" in log(lab), res)

lab = lab_with({"pid": os.getpid()}, age=10)
srv.pipeline_control("lock", lab=lab)
check("lock over a running pipeline: it still shows as running", srv.pipeline_status(lab)["guardian"]["alive"] is True)
pg.release_lock(lab)
check("its exit does not remove the manual lock", pg.read_lock(lab).get("manual") is True)
srv.pipeline_control("unlock", lab=lab)
check("unlock gives the running pipeline its lock back", pg.read_lock(lab).get("pid") == os.getpid() and not pg.read_lock(lab).get("manual"))

page = pg.read_text(os.path.join(hooks, "agent-console-docs.html"))
check("page has an accessible Lock switch", 'id="pipeLock" class="pipe-switch" role="switch" aria-checked="false"' in page and "need_confirm" in page)

if fails:
    print("\nFAILED: %d" % len(fails))
    sys.exit(1)
print("\nall ok")
