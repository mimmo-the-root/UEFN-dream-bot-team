import json, os, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import kit_doctor

ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))


def proc(pid, ppid, started, cmd):
    return {"pid": pid, "ppid": ppid, "started": started, "cmd": cmd}


G1 = "python tools\\pipeline_guardian.py supervise --lab /lab"
G2 = "py -3 tools\\pipeline_guardian.py supervise --lab /lab"
CONSOLE = "python agent-console-server.py --port 8765"
WATCHDOG = "python tools\\watchdog.py --lab /lab"

with tempfile.TemporaryDirectory() as d:
    project = os.path.join(d, "proj")
    os.makedirs(os.path.join(project, "Claude", "docs"))
    fake = os.path.join(d, "processes.json")
    rows = [proc(10, 1, "2026-11-26 09:00:00", G1), proc(11, 10, "2026-11-26 09:00:00", G2),
            proc(20, 2, "2026-11-26 09:05:00", G1), proc(30, 3, "2026-11-26 09:06:00", CONSOLE),
            proc(40, 4, "2026-11-26 09:07:00", WATCHDOG), proc(50, 5, "2026-11-26 09:08:00", "python other.py")]
    with open(fake, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f)
    os.environ["UEFN_KIT_DOCTOR_PROCESSES"] = fake

    found = kit_doctor.supervisor_processes()
    ok(len(found) == 5 and all("started" in p for p in found), "fake process list keeps guardian, console and watchdog only")
    s, text = kit_doctor.supervisor_check(project)
    ok(s == "PROBLEM" and "2 guardian" in text, "two guardian roots are flagged: %s %s" % (s, text))
    ok(all(x in text for x in ("09:00:00", "09:05:00", G1, CONSOLE, WATCHDOG)), "command lines and start times are listed")
    ok("guardian_watch" in text and "taskkill" not in text, "the owner command is printed, nothing is killed")
    ok(sorted(p["pid"] for p in kit_doctor.guardian_roots(found)) == [10, 20], "launcher child is not a second guardian")

    with open(fake, "w", encoding="utf-8", newline="\n") as f:
        json.dump([rows[0], rows[3], rows[4]], f)
    s, text = kit_doctor.supervisor_check(project)
    ok(s == "OK" and "1 guardian" in text, "one guardian is fine: %s %s" % (s, text))

    wt = os.path.join(project, ".git", "worktrees")
    stale = os.path.join(wt, "integrate-stale")
    live = os.path.join(wt, "integrate-live")
    os.makedirs(stale)
    os.makedirs(live)
    with open(os.path.join(stale, "gitdir"), "w", encoding="utf-8", newline="\n") as f:
        f.write(os.path.join(d, "gone", ".git"))
    os.makedirs(os.path.join(d, "live"))
    with open(os.path.join(d, "live", ".git"), "w", encoding="utf-8", newline="\n") as f:
        f.write("gitdir: ../../.git/worktrees/integrate-live\n")
    with open(os.path.join(live, "gitdir"), "w", encoding="utf-8", newline="\n") as f:
        f.write(os.path.join(d, "live", ".git"))
    os.makedirs(os.path.join(wt, "feature-x"))
    s, text = kit_doctor.temp_worktree_check(project)
    ok(s == "PROBLEM" and "integrate-stale" in text, "missing temp worktree is listed: %s %s" % (s, text))
    ok("integrate-live" not in text and "feature-x" not in text, "active and normal worktrees are not leftovers")
    ok("git worktree prune" in text and os.path.isdir(stale), "prune command is printed, nothing is deleted")

    s, text = kit_doctor.temp_worktree_check(os.path.join(d, "other"))
    ok(s == "OK" and "git worktree list" in text, "no leftovers is a pass with a review command")

    home = os.path.expanduser("~")
    mail = "owner" + "@" + "example" + ".invalid"
    with open(fake, "w", encoding="utf-8", newline="\n") as f:
        json.dump([proc(60, 6, "2026-11-26 09:09:00", "python " + os.path.join(home, "hooks", "watchdog.py") + " --user " + mail)], f)
    s, text = kit_doctor.supervisor_check(project)
    ok("***anonymized***" in text and home not in text and mail not in text, "personal paths and emails are anonymized")

    with open(fake, "w", encoding="utf-8", newline="\n") as f:
        json.dump([rows[0], rows[2], rows[3], rows[4]], f)
    env = dict(os.environ, UEFN_HOME=os.path.join(d, "home"), UEFN_KIT_TEMPLATE=os.path.join(d, "none"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "project-template", "Claude", "hooks", "kit_doctor.py"), "--project", project],
                       capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace", env=env)
    ok("Supervisory processes" in r.stdout and "Temp worktrees" in r.stdout, "kit-doctor prints both checks")

print("PASS kit doctor supervisor checks with fake data")


# ---- T-795: guardian launcher check
import tempfile as _tf
_p = _tf.mkdtemp(prefix="gl_")
os.makedirs(os.path.join(_p, "Claude", "plan"))
_ok, _t = kit_doctor.guardian_launcher_check(_p)
assert _ok == "OK" and "no hand-written" in _t, (_ok, _t)
open(os.path.join(_p, "Claude", "plan", "START-KIT-GUARDIAN-LOOP.cmd"), "w").write('@echo off\npy -3 "Z:\\no_such_dir_795\\tools\\pipeline_guardian.py" supervise --lab "Z:\\no_such_dir_795\\Claude"\n')
_ok, _t = kit_doctor.guardian_launcher_check(_p)
assert _ok == "PROBLEM" and "START-KIT-GUARDIAN-LOOP.cmd" in _t and "Delete" in _t, (_ok, _t)
print("ok    guardian launcher check (T-795)")
