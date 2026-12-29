"""T-1044 and T-1046 (review findings): saved keys do not pile up check threads, and the log caches have a size limit."""
import gzip, importlib.util, json, os, sys, tempfile, threading, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp(prefix="t1044-")
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import dream_router as dr, log_archive  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

gate, runs = threading.Event(), []
def slow():
    runs.append(1)
    gate.wait(10)
    return ["run %d" % len(runs)]
dr._check_all = slow
before = threading.active_count()
for _ in range(20):
    dr.check_in_background()
time.sleep(0.3)
ok(threading.active_count() - before <= 1 and len(runs) == 1, "twenty saved keys start one background check, not twenty threads")
gate.set()
for _ in range(100):
    time.sleep(0.05)
    if threading.active_count() <= before:
        break
ok(len(runs) == 2 and dr.STATE["last_check"] == ["run 2"], "a key saved during a check is checked by one more run")
dr.check_in_background()
time.sleep(0.3)
ok(len(runs) == 3, "a later key starts a new check")

spec = importlib.util.spec_from_file_location("acs", os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"))
acs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acs)
d = tempfile.mkdtemp(prefix="t1046-")
p = os.path.join(d, "agent-console.jsonl")
def add(a, b):
    with open(p, "ab") as f:
        f.write("".join(json.dumps({"n": i}) + "\n" for i in range(a, b)).encode())
add(0, acs.JSONL_KEEP + 500)
rows = acs._read_jsonl(p)
ok(len(rows) == acs.JSONL_KEEP and rows[-1]["n"] == acs.JSONL_KEEP + 499, "the first read keeps the newest rows only")
add(acs.JSONL_KEEP + 500, acs.JSONL_KEEP + 700)
rows = acs._read_jsonl(p)
ok(len(rows) == acs.JSONL_KEEP == len(acs._JSONL_CACHE[p]["entries"]) and rows[-1]["n"] == acs.JSONL_KEEP + 699, "new rows push the oldest out")
ok(acs.JSONL_KEEP >= 50000, "the limit is far above what a page shows")

os.makedirs(os.path.join(d, "archive"))
log_archive.CACHE_LINES = 30
names = []
for day in range(1, 6):
    ap = os.path.join(d, "archive", "x.jsonl-2026-01-0%d.gz" % day)
    with gzip.open(ap, "wb") as f:
        f.write(b"row\n" * 12)
    names.append(ap)
ok(len(log_archive.lines(os.path.join(d, "x.jsonl"))) == 60, "every archived line is still read")
ok(sum(len(v[1]) for v in log_archive._CACHE.values()) <= 30, "the archive cache keeps at most the limit of lines")
big = os.path.join(d, "archive", "x.jsonl-2026-01-06.gz")
with gzip.open(big, "wb") as f:
    f.write(b"row\n" * 40)
ok(len(log_archive._archived(big)) == 40 and big not in log_archive._CACHE, "a day bigger than the limit is read but not kept")

# T-1042 (review finding): two polls at once must not add the same new rows twice
q = os.path.join(d, "mcp.jsonl")
def put(a, b):
    with open(q, "ab") as f:
        f.write("".join(json.dumps({"n": i}) + "\n" for i in range(a, b)).encode())
put(0, 10)
acs._read_jsonl(q)
put(10, 20)
real_parse = acs._parse_jsonl
def slow_parse(lines):
    time.sleep(0.2)   # both polls would be inside the update together
    return real_parse(lines)
acs._parse_jsonl = slow_parse
polls = [threading.Thread(target=acs._read_jsonl, args=(q,)) for _ in range(4)]
[t.start() for t in polls]; [t.join() for t in polls]
acs._parse_jsonl = real_parse
ok([r["n"] for r in acs._read_jsonl(q)] == list(range(20)), "four polls at once: every row once")
print("ALL PASS")
