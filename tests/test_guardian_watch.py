"""tools/guardian_watch.py: the newest guardian of the lab survives, older ones (and launcher children) go, a lone guardian is left alone."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import guardian_watch as gw
try:
    import machine_paths
except Exception:
    machine_paths = None

ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
try:
    LAB = machine_paths.get_project().get("claude") if machine_paths else None
    KIT = machine_paths.get_kit_dir() if machine_paths else None
except Exception:
    LAB = None
    KIT = None
if not LAB or not KIT:
    print("ok guardian_watch (skipped: project/kit not found on this machine)")
    raise SystemExit(0)
G = r'python %s\hooks\pipeline_guardian.py supervise --lab "%s"' % (KIT, LAB)
NOW = 1_800_000_000


def proc(pid, ppid, age_min, cmd=G):
    return {"pid": pid, "ppid": ppid, "created": NOW - age_min * 60, "cmd": cmd}


killed = []
kill = lambda p: (killed.append(p) or True)

# one guardian started through the py launcher (parent + child) = ONE instance, nothing killed
procs = [proc(10, 1, 30, "py -3 " + G), proc(11, 10, 30), proc(99, 11, 0, "python tools/guardian_watch.py --lab x")]
r = gw.run(LAB, True, procs, 11, kill, NOW)
ok(r["count"] == 1 and r["action"] == "ok" and not killed, "launcher + child count as one guardian: %s" % r["count"])

# five guardians, the watch runs under the newest: the four older ones are killed
procs = [proc(1, 999, 1100), proc(2, 999, 1000), proc(3, 999, 600), proc(4, 999, 300), proc(5, 999, 10), proc(50, 5, 0, "python guardian_watch.py")]
r = gw.run(LAB, True, procs, 50, kill, NOW)
ok(r["count"] == 5 and r["mine"] == 5 and sorted(killed) == [1, 2, 3, 4] and r["action"] == "killed-old", "newest survives, four older killed: %s" % r)

# the watch runs under the OLDEST: it never kills the newer one (no mutual kill)
killed.clear()
procs = [proc(1, 999, 100), proc(2, 999, 5), proc(60, 1, 0, "python guardian_watch.py")]
r = gw.run(LAB, True, procs, 60, kill, NOW)
ok(not killed and "oldest" in r["action"], "oldest guardian leaves the newer one alone: %s" % r["action"])

# dry run and a guardian of another lab
procs = [proc(1, 999, 100), proc(2, 999, 5), proc(3, 999, 1, G.replace(LAB, r"D:\other\Claude")), proc(70, 2, 0, "python guardian_watch.py")]
r = gw.run(LAB, False, procs, 70, kill, NOW)
ok(r["action"] == "would-kill" and r["killed"] == [1] and not killed and r["count"] == 2, "dry run reports, other lab is not touched: %s" % r)

# run by hand, outside any guardian: report only
r = gw.run(LAB, True, [proc(1, 999, 100), proc(2, 999, 5)], 12345, kill, NOW)
ok(r["action"].startswith("report-only") and not killed, "no guardian above: report only")
print("ALL PASS")

# pid_alive on Windows: a handle that opens is not enough, the process must still be running (exit code 259 = STILL_ACTIVE)
import pipeline_guardian as pg
ok(pg.still_active(259) is True, "exit code 259 = still running")
ok(pg.still_active(0) is False and pg.still_active(1) is False, "a finished process (exit code 0/1) is not alive")
print("ALL PASS 2")

# real run: the watch process itself is NOT in the process list (its command line has no "pipeline_guardian"), its parent is
killed.clear()
procs = [proc(1, 999, 100), proc(2, 999, 5)]
r = gw.run(LAB, True, procs, 777, kill, NOW, ppid=2)
ok(r["mine"] == 2 and killed == [1] and r["action"] == "killed-old", "watch absent from the list: found through its parent pid: %s" % r["action"])
print("ALL PASS 3")

# killing an old guardian must never take its children down (an integrate run in the middle of a git merge was killed that way)
ok("/T" not in gw.kill_cmd(123) and "/F" in gw.kill_cmd(123), "taskkill has no /T tree flag: %s" % gw.kill_cmd(123))
killed.clear()
procs = [proc(1, 999, 100), proc(11, 1, 100), proc(2, 999, 5)]
r = gw.run(LAB, True, procs, 777, kill, NOW, ppid=2)
ok(killed == [1, 11] and r["killed"] == [1], "old guardian: launcher and its own child killed one by one: %s" % killed)
print("ALL PASS 4")
