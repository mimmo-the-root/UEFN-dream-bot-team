"""tools/problems_summary.py: counts, ages and append-only mark_handled, on temp copies only."""
import datetime, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import problems_summary as ps
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
d = tempfile.mkdtemp()
try:
    P = os.path.join(d, "PROBLEMS-FROM-COD.md"); T = os.path.join(d, "PENDING-TESTS.md")
    open(P, "w", encoding="utf-8", newline="").write(
        "# PROBLEMS\n# format: x\n2026-11-19 04:20 | T-023 | conflict | tried | NONE\n\n2026-11-17 04:20 | pkg-1 | other | t | NONE [HANDLED 2026-11-18 10:00]\n2026-11-19 03:50 | session | a | b | c\n")
    open(T, "w", encoding="utf-8", newline="").write("# PENDING\n# format\n")
    now = datetime.datetime(2026, 11, 20, 4, 20)
    s = ps.summarize(d, now)
    ok(s["open"] == 2 and s["closed"] == 1, "counts: %r" % ((s["open"], s["closed"]),))
    f = s["files"]["PROBLEMS-FROM-COD.md"]
    ok(f["items"][0]["age_days"] == 1.0 and f["items"][0]["ref"] == "T-023", "age and ref parsed")
    ok(s["files"]["PENDING-TESTS.md"]["items"] == [], "header-only file has no items")
    json.dumps(s)
    before = open(P, encoding="utf-8", newline="").read()
    lid = f["items"][0]["line_id"]
    ok(ps.mark_handled(P, lid, now) is True, "mark_handled marks")
    after = open(P, encoding="utf-8", newline="").read()
    ok(len(after.split("\n")) == len(before.split("\n")) and after.startswith(before.split("T-023")[0]), "no line deleted")
    ok(after.replace(" [HANDLED 2026-11-20 04:20]", "") == before, "only a marker was appended")
    s2 = ps.summarize(d, now)
    ok(s2["open"] == 1 and s2["closed"] == 2, "counts after marking")
    ok(ps.mark_handled(P, lid, now) is False, "already handled returns False")
    ok(ps.mark_handled(P, "deadbeef", now) is False, "unknown id returns False")
    ok(ps.summarize(os.path.join(d, "none"), now)["open"] == 0, "missing files are empty")
finally:
    shutil.rmtree(d, ignore_errors=True)

# ---- T-791: normalize / groups / archive / mark_many / noise, on a fake plan folder ----
d = tempfile.mkdtemp()
try:
    P = os.path.join(d, "PROBLEMS-FROM-COD.md"); T = os.path.join(d, "PENDING-TESTS.md")
    rows = ["# PROBLEMS", "# format: x",
            "2026-12-01 10:00 | relay-keeper | lease of package none (pid 2084) was deleted | f | none",
            "2026-12-02 11:30 | relay-keeper | lease of package none (pid 77) was deleted | f | none",
            "2026-12-18 09:05 | relay-keeper | lease of package none (pid 4410) was deleted | f | none",
            "2026-12-19 09:07 | relay-keeper | lease of package none (pid 4412) was deleted | f | none [HANDLED 2026-12-19 10:00]",
            "2026-12-19 12:00 | watchdog | cod waits: 763-t-763-x after 803 | none | y",
            "2026-12-20 08:00 | watchdog | cod waits: 770-t-770-x after 805 | none | y",
            "2026-12-20 08:30 | integrate | r1/pkg-9 | other message | z",
            "no date line | x", ""]
    open(P, "w", encoding="utf-8", newline="").write("\n".join(rows))
    open(T, "w", encoding="utf-8", newline="").write("# PENDING\n2026-11-22 00:37 Rome | T-045 | cmd | proves\n")
    now = datetime.datetime(2026, 12, 20, 12, 0)
    ok(ps.normalize(rows[2]) == ps.normalize(rows[3]) == ps.normalize(rows[4]), "normalize: times, pids and dates removed")
    ok(ps.normalize(rows[6]) == ps.normalize(rows[7]), "normalize: package numbers removed")
    ok(ps.normalize(rows[6]) != ps.normalize(rows[8]), "normalize: different messages stay different")
    items = ps.load_items(P, now)
    g = ps.groups(items, days=7, now=now)
    ok(g["total"] == 5, "last 7 days, unhandled only: %r" % g["total"])
    keys = {x["ref"]: x for x in g["groups"]}
    ok(keys["relay-keeper"]["count"] == 1, "group relay-keeper (open lines only)")
    ok(g["counts_by_source"].get("watchdog") == 2 and g["counts_by_source"].get("integrate") == 1, "counts per source %r" % g["counts_by_source"])
    wd = [x for x in g["groups"] if x["ref"] == "watchdog"]
    ok(len(wd) == 1 and wd[0]["count"] == 2 and wd[0]["first"] == "2026-12-19 12:00" and wd[0]["last"] == "2026-12-20 08:00", "watchdog rows folded, first/last kept")
    gall = ps.groups(items, days=None, include_closed=True, now=now)
    rk = [x for x in gall["groups"] if x["ref"] == "relay-keeper"][0]
    ok(rk["count"] == 4 and len(rk["line_ids"]) == 4, "all lines: one relay-keeper row with 4 lines")
    # mark a whole group: marker appended, nothing deleted
    before = open(P, encoding="utf-8", newline="").read()
    n = ps.mark_many(P, wd[0]["line_ids"], now)
    after = open(P, encoding="utf-8", newline="").read()
    ok(n == 2 and len(after.split("\n")) == len(before.split("\n")) and after.count("[HANDLED") == before.count("[HANDLED") + 2, "mark_many appends a marker to each line, deletes none")
    ok(ps.groups(ps.load_items(P, now), days=7, now=now)["total"] == 3, "handled group leaves the default view")
    # archive: dry numbers, append-only, header line, idempotent
    before_lines = [l for l in open(P, encoding="utf-8", newline="").read().split("\n") if l.strip()]
    r = ps.archive(d, "2026-12-18", now=now)
    pr = r["PROBLEMS-FROM-COD.md"]
    ok(pr["before"] == 8 and pr["archived"] == 2 and pr["after"] == 6, "archive counts %r" % pr)
    ok(pr["archive"] == "archive/PROBLEMS-FROM-COD-until-2026-12-18.md", "archive path")
    live = open(P, encoding="utf-8", newline="").read()
    arc = open(os.path.join(d, "archive", "PROBLEMS-FROM-COD-until-2026-12-18.md"), encoding="utf-8", newline="").read()
    ok("# ARCHIVED" in live and "2 entries older than 2026-12-18 moved to archive/PROBLEMS-FROM-COD-until-2026-12-18.md" in live, "header line in the live file")
    ok("no date line | x" in live and "pid 2084" not in live and "pid 2084" in arc and "pid 77" in arc, "undated stays live, old moved")
    now_lines = [l for l in (live + arc).split("\n") if l.strip() and not l.startswith("#")]
    ok(sorted(now_lines) == sorted(l for l in before_lines if not l.startswith("#")), "no line lost, none duplicated")
    ok(live.index("# ARCHIVED") < live.index("2026-12-18 09:05"), "header sits before the first remaining entry")
    r2 = ps.archive(d, "2026-12-18", now=now)
    ok(r2["PROBLEMS-FROM-COD.md"]["archived"] == 0, "second run moves nothing")
    ok(len(ps.archive_items(d, now=now)) == 2, "archive_items reads the archive")
    ok(r["PENDING-TESTS.md"]["archived"] == 1 and os.path.isfile(os.path.join(d, "archive", "PENDING-TESTS-until-2026-12-18.md")), "PENDING-TESTS archived too")
    try:
        ps.archive(d, "12-2026"); ok(False, "bad date refused")
    except ValueError:
        ok(True, "bad date refused")
    nz = ps.noise(d, min_count=2, now=now)
    ok("relay-keeper" in nz and nz["relay-keeper"]["repeated"] and nz["relay-keeper"]["repeated"][0][0] == 4, "noise counts repeats across live + archive")
finally:
    shutil.rmtree(d, ignore_errors=True)
print("problems summary tests OK")
