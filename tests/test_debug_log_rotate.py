#!/usr/bin/env python3
"""Tests for tools/debug_log_rotate.py and the debug.max_lines setting (temp dirs only)."""
import gzip, json, os, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kit_config as kc  # noqa: E402
import debug_log_rotate as dr  # noqa: E402

fails = []


def check(c, m):
    if not c:
        fails.append(m)


with tempfile.TemporaryDirectory() as d:
    check(kc.get("debug.max_lines", d) == 2000, "default max_lines 2000")
    kc.set("debug.max_lines", 5, d)
    check(kc.get("debug.max_lines", d) == 5, "setting is saved")
    lg = os.path.join(d, "Claude", "logs", "task-status.log")
    os.makedirs(os.path.dirname(lg), exist_ok=True)
    with open(lg, "w", newline="\n") as f:
        f.write("".join("line %d\n" % i for i in range(12)))
    pl = os.path.join(d, "Claude", "plan", "PENDING-TESTS.md")
    os.makedirs(os.path.dirname(pl))
    with open(pl, "w", newline="\n") as f:
        f.write("# Pending\nheader\n\n" + "".join("row %d\n" % i for i in range(8)))
    res = dr.rotate(d, today="2026-01-02")
    check(len(res) == 2, "two files rotated: %s" % res)
    got = open(lg).read().split("\n")[:-1]
    check(got == ["line %d" % i for i in range(7, 12)], "log keeps last 5 lines")
    arc = open(os.path.join(d, "Claude", "logs", "archive", "task-status.log-2026-01-02.txt")).read()
    check("7 older lines" in arc and "line 0" in arc and "line 6" in arc, "archive summary and lines")
    pt = open(pl).read().split("\n")
    check(pt[:3] == ["# Pending", "header", ""] and pt[3:8] == ["row %d" % i for i in range(3, 8)], "md header kept")
    check(dr.rotate(d, today="2026-01-02") == [], "second run is a no-op")
    kc.set("debug.max_lines", 0, d)
    check(kc.load(d)[0]["debug"]["max_lines"] == 2000 and kc.validate(kc.load(d)[0]) == [], "bad value falls back")

# --- daily rotation (T-844)
def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def get(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def gz(p):
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return f.read()


with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    lg = os.path.join(lab, "logs")
    ar = os.path.join(lg, "archive")
    check(kc.get("logs.keep_days", d) == 7, "default keep_days 7")
    put(os.path.join(lg, "a.log"), "2026-01-08 10:00 old\n  trace\n2026-01-09 11:00 y\n2026-01-10 00:01 today\n")
    put(os.path.join(lg, "plain.log"), "no date 1\nno date 2\n")
    data = ["token-ledger.json", "model-health.json", "recipes-history.json", "mcp-attempts.jsonl",
            "model-sweep.jsonl", "score-history.jsonl", "task-status.log", "config-changes.log"]
    for n in data:
        put(os.path.join(lg, n), '{"ts":"2026-01-01T00:00:00Z"}\n')
    put(os.path.join(ar, "a.log-2026-01-02.gz"), "expired")
    put(os.path.join(ar, "a.log-2026-01-03.gz.keepme"), "not ours")
    put(os.path.join(ar, "task-status.log-2026-01-01.txt"), "expired line-cap archive")
    res = dr.daily(lab, today="2026-01-10", extra=[])
    check(get(os.path.join(lg, "a.log")) == "2026-01-10 00:01 today\n", "today's lines stay")
    check(gz(os.path.join(ar, "a.log-2026-01-09.gz")) == "2026-01-09 11:00 y\n", "yesterday compressed")
    check(gz(os.path.join(ar, "a.log-2026-01-08.gz")) == "2026-01-08 10:00 old\n  trace\n", "undated line follows its day")
    check(get(os.path.join(lg, "plain.log")) == "" and gz(os.path.join(ar, "plain.log-2026-01-09.gz")) == "no date 1\nno date 2\n",
          "a log with no dates is yesterday's")
    for n in data:
        check(get(os.path.join(lg, n)) == '{"ts":"2026-01-01T00:00:00Z"}\n', "data file untouched: " + n)
    check(not os.path.exists(os.path.join(ar, "a.log-2026-01-02.gz")), "older than keep_days deleted")
    check(not os.path.exists(os.path.join(ar, "task-status.log-2026-01-01.txt")), "old line-cap archive deleted")
    check(os.path.exists(os.path.join(ar, "a.log-2026-01-03.gz.keepme")), "other files kept")
    check(res["skipped"] == [] and dr.done_today(lab, "2026-01-10"), "day marked done")
    put(os.path.join(lg, "a.log"), "2026-01-09 late\n2026-01-10 x\n")
    dr.daily(lab, today="2026-01-10", extra=[], if_missed=True)
    check(get(os.path.join(lg, "a.log")) == "2026-01-09 late\n2026-01-10 x\n", "if_missed does nothing when done")
    dr.daily(lab, today="2026-01-11", extra=[], if_missed=True)
    check(gz(os.path.join(ar, "a.log-2026-01-09.gz")) == "2026-01-09 11:00 y\n2026-01-09 late\n", "a day's archive is appended to")

with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    fp = os.path.join(lab, "logs", "b.log")
    put(fp, "2026-01-09 y\n")
    real, tries = os.replace, []

    def locked(src, dst):
        if os.path.basename(dst) == "b.log":
            tries.append(1)
            raise PermissionError("in use")
        return real(src, dst)

    other = os.path.join(lab, "logs", "nodate.log")
    put(other, "first\n")
    os.replace = locked
    try:
        res = dr.daily(lab, today="2026-01-10", extra=[], wait=0)
    finally:
        os.replace = real
    check(len(tries) == 3 and res["skipped"] == [fp], "locked file retried then skipped: %s" % res)
    check(get(fp) == "2026-01-09 y\n" and not os.path.exists(os.path.join(lab, "logs", "archive", "b.log-2026-01-09.gz")),
          "locked file left whole, no archive")
    check(not dr.done_today(lab, "2026-01-10"), "day not done while a file was skipped")
    put(other, "written after the rotation\n")
    res = dr.daily(lab, today="2026-01-10", extra=[], if_missed=True)
    check(get(other) == "written after the rotation\n", "a retry leaves the files already done today")
    check(res["skipped"] == [] and get(fp) == "", "retried at the next run")

with tempfile.TemporaryDirectory() as d:
    import pipeline_guardian as pg
    import pm_routine as pm
    lab = os.path.join(d, "Claude")
    ol = os.path.join(lab, "logs", "orchestrator.log")
    put(ol, "2026-01-09 10:00 start pkg-1\n2026-01-10 10:00 start pkg-1\n")
    before = pm.start_counts(["pkg-1"], ol, None)
    dr.daily(lab, today="2026-01-10", extra=[])
    check(before == pm.start_counts(["pkg-1"], ol, None) == {"pkg-1": 2}, "start counts same after rotation")
    cmd = pg.resolve_component("log_rotate", lab)[1]
    check("log_rotate" in pg.DEFAULT_COMPONENTS and cmd[-3:] == ["--lab", lab, "--if-missed"], "guardian component: %s" % cmd)

# --- review findings on T-844: the numbers are identical before and after a trim
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import importlib.util, shutil, subprocess  # noqa: E402
import log_archive as la  # noqa: E402
import architecture_data as ad  # noqa: E402
import console_state as cs  # noqa: E402
import recipes_status as rs  # noqa: E402
import run_log  # noqa: E402
import editor_changes as ec  # noqa: E402
import task_gate_auto as tg  # noqa: E402
import time  # noqa: E402
import consumption_snapshot as snap  # noqa: E402

spec = importlib.util.spec_from_file_location("console_server", os.path.join(HOOKS, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)


def rows(*days, **more):
    return "".join(json.dumps(dict(ts=d + "T10:00:00Z", **more)) + "\n" for d in days)


DAYS = ("2026-01-08", "2026-01-09", "2026-01-10")

# finding 1: the console's /log and /mcp
with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    lg = os.path.join(lab, "logs")
    files = [os.path.join(lg, n) for n in ("agent-console.jsonl", "agent-console-mcp.jsonl")]
    for fp in files:
        put(fp, "\ufeff" + rows(*DAYS, event="start", agent="coder"))
    before = [srv._read_jsonl(fp) for fp in files]
    saved, tg.LOG = tg.LOG, files[0]
    gate_before = tg.events()
    dr.daily(lab, today="2026-01-10", extra=[])
    check(get(files[0]).count("\n") == 1, "agent-console live file trimmed")
    check([srv._read_jsonl(fp) for fp in files] == before, "console /log and /mcp identical after a trim")
    check(tg.events() == gate_before, "task gate reads the same events")
    dr.daily(lab, today="2026-02-20", extra=[])
    check([srv._read_jsonl(fp) for fp in files] == before, "jsonl archives never expire")
    check([ad._jsonl(files[0], 800), ad._jsonl(files[0], 2)] == [before[0], before[0][-2:]], "architecture tail")
    tg.LOG = saved
    ps = shutil.which("powershell")
    if ps:
        src = get(os.path.join(HOOKS, "agent-console-server.ps1"))
        fn = src[src.index("    function Get-LogLines {"):src.index("    function Get-IslandCode {")]
        script = os.path.join(d, "t.ps1")
        put(script, "param($p)\n" + fn + "\n@(Get-LogLines $p).Count\n")
        out = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, files[0]],
                             capture_output=True, text=True, timeout=60)
        check(out.stdout.strip() == "3", "PowerShell console reads archive + live: %r %r" % (out.stdout, out.stderr[:300]))

# finding 2: the five logs that were not rotated (two of them date their rows with epoch seconds)
with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    lg = os.path.join(lab, "logs")
    epoch = [time.mktime((2026, 1, n, 12, 0, 0, 0, 0, -1)) for n in (8, 9, 10)]
    put(os.path.join(lg, "touch-log.jsonl"), rows(*DAYS, who="Cod"))
    put(os.path.join(lg, "skill-reads.jsonl"), rows(*DAYS, skill="s"))
    put(os.path.join(lg, "mcp-preflight-ledger.jsonl"), "".join('{"day":"%s","tool":"t"}\n' % x for x in DAYS))
    put(os.path.join(lg, "mcp-slots.jsonl"), "".join(json.dumps({"time": e, "tool": "t"}) + "\n" for e in epoch))
    put(os.path.join(lg, "phase-times.jsonl"),
        "".join(json.dumps({"ts": e, "ev": "start", "phase": "p%d" % i, "tokens": 0}) + "\n" for i, e in enumerate(epoch)))
    names = ("touch-log", "skill-reads", "mcp-preflight-ledger", "mcp-slots", "phase-times")
    paths = [os.path.join(lg, n + ".jsonl") for n in names]
    before = [la.lines(p) for p in paths]
    touch, phases = cs._jsonl(paths[0], 2000), run_log.rows(d)
    dr.daily(lab, today="2026-01-10", extra=[])
    check([get(p).count("\n") for p in paths] == [1] * 5, "five logs trimmed, today stays: %s" % [get(p).count("\n") for p in paths])
    check([la.lines(p) for p in paths] == before, "five logs: same lines after a trim")
    check(cs._jsonl(paths[0], 2000) == touch and run_log.rows(d) == phases, "touch log and phase report identical")

# finding 3: the totals files are bounded and their counts stay
with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    lg = os.path.join(lab, "logs")
    ar = os.path.join(lg, "archive")
    led, calls = os.path.join(lg, "explore-ledger.jsonl"), os.path.join(lg, "router-calls.jsonl")
    put(led, "".join(json.dumps({"d": x, "toolset": "S", "tool": "set_" + x, "r": "ok", "src": "work"}) + "\n" for x in DAYS))
    put(calls, rows(*DAYS, model="m1"))
    # left by the first version: a copy of rows the live file still holds
    os.makedirs(ar)
    with gzip.open(os.path.join(ar, "router-calls.jsonl-2026-01-09.gz"), "wt", encoding="utf-8", newline="\n") as f:
        f.write(rows("2026-01-09", model="m1"))
    put(os.path.join(ar, "router-calls.jsonl-summary.json"), "{}")

    check(len(la.lines(calls)) == 3, "an old copy is not counted before the next rotation: %s" % la.lines(calls))
    writes_before = ec.load(d)
    before = (rs.evidence_from_ledger(led), rs.ledger_ok_tools(led), snap.explore_stats(led))
    ledger_before = cs._jsonl(led, 20000)
    mtime = os.path.getmtime(led)
    dr.daily(lab, today="2026-01-10", extra=[])
    check(get(led).count("\n") == 1 and get(calls).count("\n") == 1, "totals files are trimmed")
    check((rs.evidence_from_ledger(led), rs.ledger_ok_tools(led), snap.explore_stats(led)) == before, "ledger counts identical")
    check(cs._jsonl(led, 20000) == ledger_before and ec.load(d) == writes_before, "console ledger rows identical")
    check(len(la.lines(calls)) == 3, "router calls: no row lost or counted twice: %s" % la.lines(calls))
    check(os.path.isfile(os.path.join(ar, "router-calls.jsonl-2026-01-09.gz.copy")), "the old copy is kept aside")
    check(abs(os.path.getmtime(led) - mtime) < 2, "last write time kept")
    dr.daily(lab, today="2026-01-11", extra=[])
    check(get(led) == "" and (rs.evidence_from_ledger(led), rs.ledger_ok_tools(led), snap.explore_stats(led)) == before,
          "an empty live file still counts the archived days")

# second review: the other readers
import progress_probe as pp  # noqa: E402
import pm_routine as pmr  # noqa: E402
import problems_summary as psum  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    lab = os.path.join(d, "Claude")
    lg = os.path.join(lab, "logs")
    put(os.path.join(lg, "self-clean.log"), "2026-01-08 10:00 | self-clean: 3 files | x\n")
    put(os.path.join(lg, "pipeline-guardian.log"),
        "2026-01-08 10:00 guardian v1 (pid 7, x)\n2026-01-08 10:01 cycle 1 | watchdog | ok\n2026-01-09 boom\n")
    act = os.path.join(lg, "cod-activity.jsonl")
    put(act, "".join(json.dumps({"ts": time.mktime((2026, 1, n, 12, 0, 0, 0, 0, -1)), "pkg": "p"}) + "\n" for n in (8, 9, 10)))
    put(os.path.join(lg, "progress.jsonl"), rows(*DAYS, worker="cod"))
    put(os.path.join(lg, "explore-ledger.jsonl"), json.dumps({"d": DAYS[0], "toolset": "S", "tool": "t", "r": "ok"}) + "\n")

    def seen():
        return (srv._last_self_clean(lab), srv._pipeline_steps_since_start(lab, 7), pmr.idle_report(act, 120),
                pp.fingerprint(lab, d), pp._errors(lab), la.lines(os.path.join(lg, "explore-ledger.jsonl")),
                psum.log_archive.tail(os.path.join(lg, "pipeline-guardian.log"), 40))

    before = seen()
    check(before[0] and before[1], "fixture is read before the trim: %s" % (before[:2],))
    dr.daily(lab, today="2026-01-10", extra=[])
    check(get(act).count("\n") == 2, "cod activity keeps yesterday in the live file")
    check(seen() == before, "the other readers see the same after a trim: %s" % [i for i, (a, b) in enumerate(zip(before, seen())) if a != b])

if fails:
    print("FAIL:\n" + "\n".join(fails))
    sys.exit(1)
print("OK test_debug_log_rotate")
