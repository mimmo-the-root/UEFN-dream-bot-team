#!/usr/bin/env python3
"""T-852: solved problem lines go away by themselves, old ones are pruned, and the watchdog only reports a real stall."""
import datetime, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import problems_summary as ps
import watchdog
import lessons

ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
now = datetime.datetime(2026, 12, 22, 12, 0)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


tmp = tempfile.mkdtemp()
try:
    lab = os.path.join(tmp, "Claude")
    relay = os.path.join(lab, "relay")
    for sub in ("inbox", "running", "done", "abandoned", "outbox"):
        os.makedirs(os.path.join(relay, sub))
    pkg = lambda sub, name, after="": put(os.path.join(relay, sub, name + ".md"), "id: x\nworker: cod\n" + ("after: %s\n" % after if after else ""))

    # ---- (3) the watchdog and waiting packages ----
    pkg("inbox", "763-t-763-x", "865")
    pkg("inbox", "865-t-846-y")
    ok(not ps.stuck_forever(lab, "cod"), "waiting for a package that can start is the normal order")
    pkg("running", "797-gate")
    os.remove(os.path.join(relay, "inbox", "865-t-846-y.md"))
    ok(not ps.stuck_forever(lab, "cod"), "something is running: no report")
    os.remove(os.path.join(relay, "running", "797-gate.md"))
    ok(ps.stuck_forever(lab, "cod"), "nothing running and the awaited package does not exist: stuck")
    put(os.path.join(relay, "STOP-cod"), "")
    ok(not ps.stuck_forever(lab, "cod"), "a STOP file is a wanted pause")
    os.remove(os.path.join(relay, "STOP-cod"))
    prob = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
    put(prob, "# PROBLEMS\n")
    pkg("running", "797-gate")
    watchdog.note_no_start(lab, now.timestamp(), {}, "cod", "763: after 865")
    ok(read(prob) == "# PROBLEMS\n", "watchdog writes nothing while a package runs")
    os.remove(os.path.join(relay, "running", "797-gate.md"))
    watchdog.note_no_start(lab, now.timestamp(), {}, "cod", "763: after 865")
    ok("relay_plan starts nothing: 763: after 865" in read(prob), "watchdog reports a real stall")

    # ---- (2) self-cleaning ----
    pkg("abandoned", "515-t-315-parked")
    pkg("done", "876-t-857-done")
    parked = "relay-keeper | package %s was returned 3 times with no progress and is parked in relay/abandoned/ | see | owner: decide"
    lines = ["# PROBLEMS", "# format",
             "2026-11-30 18:58 | " + parked % "515-t-315-parked",
             "2026-12-22 10:00 | " + parked % "516-t-316-gone",
             "2026-12-22 10:00 | relay-keeper | lease of package 794-x (pid 0) had no package file in running/ and was deleted (guardian start) | f | owner: none",
             "2026-12-22 10:00 | relay-keeper | lease of package none (pid 2084) had no package file in running/ and was deleted | f | owner: none",
             "2026-12-22 10:00 | pkg-876 | move needs approval | tried | owner",
             "2026-12-22 10:00 | T-857 | row blocked | tried | owner",
             "2026-12-22 10:00 | session | missing Claude/relay/done/876-t-857-done.md | tried | NONE",
             "2026-12-22 10:00 | session | something nobody can check | tried | NONE",
             "2026-12-01 10:00 | session | something nobody can check, long ago | tried | NONE",
             "2026-12-22 10:00 | session | handled by hand | t | NONE [HANDLED 2026-12-22 11:00]",
             "2026-12-22 10:00 | watchdog | cod has packages in inbox but relay_plan starts nothing: 763: after 865 | none | x", ""]
    put(prob, "\r\n".join(lines))
    removed = ps.clean(os.path.join(lab, "plan"), now=now)
    left = read(prob)
    ok(removed == 8, "8 lines removed: %r\n%s" % (removed, left))
    ok("515-t-315-parked" in left and "516-t-316-gone" not in left, "a parked package stays only while it is there, however old")
    ok("nobody can check | tried" in left and "long ago" not in left, "a line that cannot be checked is pruned after the retention")
    ok("relay_plan starts nothing" in left, "a stall that is still true stays")
    ok(left.startswith("# PROBLEMS\r\n# format\r\n") and left.endswith("\r\n"), "comments and line endings kept")
    ok(ps.clean(os.path.join(lab, "plan"), now=now) == 0, "second run removes nothing")
    pkg("inbox", "865-t-846-y")
    os.remove(os.path.join(relay, "abandoned", "515-t-315-parked.md"))
    ps.clean_lab(lab, now=now.timestamp())
    left = read(prob)
    ok("515-t-315" not in left and "relay_plan starts nothing" not in left, "solved later: gone on the next cycle")

    result = os.path.join(relay, "outbox", "876-t-857-done.result.md")
    put(result, "done")
    stamp = datetime.datetime(2026, 12, 22, 11, 0).timestamp()
    os.utime(result, (stamp, stamp))
    ok(ps.check("2026-12-22 10:00 | pkg-876 | blocked | t | n", lab, now=now) == ("package", False), "reported before the result: solved")
    ok(ps.check("2026-12-22 11:30 | pkg-876 | broke again | t | n", lab, now=now) == ("package", None), "reported after the result: still listed")

    # ---- a writer that appends while the cleaner works loses nothing ----
    race = os.path.join(tmp, "race")
    live = os.path.join(race, "PROBLEMS-FROM-COD.md")
    gone = "2026-12-22 10:00 | relay-keeper | lease of package none (pid 1) was deleted | f | none\n"
    stays = "2026-12-22 10:00 | session | keep me | t | NONE\n"
    late = "2026-12-22 11:00 | session | written meanwhile | t | NONE\n"
    put(live, gone + stays)
    real_rename = os.rename

    def rename_then_write(a, b):
        real_rename(a, b)
        with open(a, "a", encoding="utf-8", newline="") as f:
            f.write(late)
    ps.os.rename = rename_then_write
    try:
        ok(ps.clean(race, lab=lab, now=now) == 1, "cleaned during a write")
    finally:
        ps.os.rename = real_rename
    ok(sorted(read(live).splitlines()) == sorted([stays.strip(), late.strip()]), "the line written meanwhile is kept")
    put(live, gone + stays)
    if os.name == "nt":
        with open(live, "a", encoding="utf-8"):
            ok(ps.clean(race, lab=lab, now=now) == 0 and read(live) == gone + stays, "file open by a writer: left for the next cycle")
    put(live + ".cleaning-1000-1", late)
    ps.clean(race, lab=lab, now=now)
    ok(late.strip() in read(live) and os.listdir(race) == ["PROBLEMS-FROM-COD.md"], "an interrupted cleaning gives its lines back")

    # ---- integrate failure: true while the branch is at that tip and not merged ----
    repo = os.path.join(tmp, "repo")
    os.makedirs(repo)
    git = lambda *a: subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "core.hooksPath=none"] + list(a),
                                    capture_output=True, text=True, check=True).stdout.strip()
    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "base")
    main = git("rev-parse", "--abbrev-ref", "HEAD")
    git("checkout", "-q", "-b", "r1/pkg-9")
    git("commit", "-q", "--allow-empty", "-m", "work")
    tip = git("rev-parse", "--short=9", "HEAD")
    git("checkout", "-q", main)
    line = "2026-12-22 10:00 | integrate | r1/pkg-9 | tests failed (tip %s)" % tip
    ok(ps.check(line, lab, repo, now) == ("integrate", True), "branch not merged: still true")
    git("merge", "-q", "--no-ff", "-m", "m", "r1/pkg-9")
    ok(ps.check(line, lab, repo, now) == ("integrate", False), "merged (suite green): solved")
    ok(ps.check(line.replace("r1/pkg-9", "r1/none"), lab, repo, now) == ("integrate", False), "branch gone: solved")

    # ---- lessons still sees new rows after the file shrank ----
    vault = os.path.join(tmp, "vault")
    put(prob, "2026-12-22 10:00 | a | first | fix | x\n2026-12-22 10:01 | b | second | fix | x\n")
    ok(lessons.from_problems(lab, vault) == 2, "two lessons")
    put(prob, "2026-12-22 10:01 | b | second | fix | x\n2026-12-22 10:02 | c | third | fix | x\n")
    ok(lessons.from_problems(lab, vault) == 1, "after a removal only the new row is added")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("problems self-clean tests OK")
