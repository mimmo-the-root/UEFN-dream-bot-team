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
    calls = '{"ts":"2026-01-09T10:00:00Z","model":"m1"}\n{"ts":"2026-01-10T00:00:05Z","model":"m2"}\n'
    put(os.path.join(lg, "router-calls.jsonl"), calls)
    put(os.path.join(lg, "explore-ledger.jsonl"), '{"d":"2026-01-09","tool":"T"}\n')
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
    check(get(os.path.join(lg, "router-calls.jsonl")) == calls, "totals file is not trimmed")
    check(gz(os.path.join(ar, "router-calls.jsonl-2026-01-09.gz")) == calls.split("\n")[0] + "\n", "totals day copy")
    summ = json.loads(get(os.path.join(ar, "router-calls.jsonl-summary.json")))
    check(summ["2026-01-09"] == {"rows": 1, "by": {"m1": 1}}, "daily summary: %s" % summ)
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

if fails:
    print("FAIL:\n" + "\n".join(fails))
    sys.exit(1)
print("OK test_debug_log_rotate")
