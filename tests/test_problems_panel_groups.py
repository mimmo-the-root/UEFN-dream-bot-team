#!/usr/bin/env python3
"""T-791: the Problems panel has one source (console_problems_panel.js) injected by the server into every page, its
texts are catalog keys, GET /problems?view=groups folds repeated lines, most events first, one page at a time, and no manual action."""
import contextlib, datetime, urllib.error, glob, http.server, importlib.util, json, os, re, socketserver, sys, tempfile, threading, urllib.request

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

js = open(os.path.join(hooks, "console_problems_panel.js"), encoding="utf-8").read()

# 1. every text of the panel is a key of the English catalog (and the Italian one has the same keys)
keys = set(re.findall(r'"(console\.problems\.[a-z_]+)":', js))
for lang in ("en", "it"):
    cat = json.load(open(os.path.join(root, "i18n", lang, "console.json"), encoding="utf-8"))
    miss = sorted(k for k in keys if k not in cat)
    ok(len(keys) >= 12 and not miss, "i18n/%s/console.json has all %d console.problems.* keys %s" % (lang, len(keys), miss))
used = set(re.findall(r'tr\("(console\.problems\.[a-z_]+)"', js))
ok(used <= keys, "every key the code uses is defined: %s" % sorted(used - keys))
for gone in ("problems/handled", "console.problems.mark", "data-prb-archive"):
    ok(gone not in js, "panel no longer has %s" % gone)
for needle in ("view=groups", "data-prb-page", "console.problems.prev", "console.problems.next", "max-width:520px", "data-problems-tab", "flex-wrap:wrap"):
    ok(needle in js, "panel has %s" % needle)
ok(js.count("{") == js.count("}") and js.count("(") == js.count(")") and js.count("[") == js.count("]"), "brackets balance in the panel file")

# 2. server: injection + endpoints
tmp = tempfile.mkdtemp()
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
spec = importlib.util.spec_from_file_location("problems_groups_console", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved = sys.argv; sys.argv = ["x", "0"]
try:
    spec.loader.exec_module(srv)
finally:
    sys.argv = saved
real_panel = srv.PROBLEMS_PANEL_JS
srv.ROOT = os.path.join(tmp, "Claude", "hooks"); srv.PROJECT_DIR = tmp
plan = os.path.join(tmp, "Claude", "plan"); os.makedirs(plan)
today = datetime.datetime.now()
def stamp(days, minute=0):
    return (today - datetime.timedelta(days=days)).strftime("%Y-%m-%d") + " 10:%02d" % minute
lines = ["# PROBLEMS", "# format",
         "%s | relay-keeper | lease of package none (pid 11) was deleted | f | none" % stamp(30),
         "%s | relay-keeper | lease of package none (pid 22) was deleted | f | none" % stamp(1, 5),
         "%s | relay-keeper | lease of package none (pid 33) was deleted | f | none" % stamp(0, 7),
         "%s | watchdog | cod waits after 803 | none | y" % stamp(0, 8)]
open(os.path.join(plan, "PROBLEMS-FROM-COD.md"), "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")

class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
httpd = S(("127.0.0.1", 0), srv.Handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d" % httpd.server_address[1]
def call(path, body=None):
    h = {"Content-Type": "application/json", "X-Router-Action": "1", "Origin": base}
    with urllib.request.urlopen(urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(), headers=h), timeout=60) as r:
        return r.status, r.read()
try:
    st, raw = call("/problems?view=groups&days=7"); d = json.loads(raw)
    ok(d["total"] == 1 and len(d["groups"]) == 1, "last 7 days: 1 open row (%r)" % ((d["total"], len(d["groups"])),))
    ok("items" in json.loads(call("/problems")[1]), "plain GET /problems keeps items")
    ok([g["ref"] for g in d["groups"]] == ["watchdog"] and d["rows"] == 1, "self-solved lease lines are not listed")
    with open(os.path.join(plan, "PROBLEMS-FROM-COD.md"), "a", encoding="utf-8", newline="") as f:
        f.write("".join("%s | src%d | problem of source %s | f | none\n" % (stamp(0, i), i, "abcde"[i]) for i in range(5)))
        f.write("".join("%s | busy | the same thing again | f | none\n" % stamp(0, i) for i in range(3)))
    d = json.loads(call("/problems?view=groups&page_size=3")[1])
    ok(d["rows"] == 7 and d["pages"] == 3 and len(d["groups"]) == 3 and d["total"] == 9, "one page plus the totals (%r)" % ((d["rows"], d["pages"], d["total"]),))
    ok(d["groups"][0]["ref"] == "busy" and d["groups"][0]["count"] == 3, "sorted by number of events before paging")
    last = json.loads(call("/problems?view=groups&page_size=3&page=9")[1])
    ok(last["page"] == 3 and len(last["groups"]) == 1, "page clamped to the last one")
    try:
        call("/problems/handled", {"line_id": "x"}); ok(False, "handled path removed")
    except urllib.error.HTTPError as e:
        ok(e.code == 404, "POST /problems/handled is gone (%s)" % e.code)
    old = "%s | integrate | r1/pkg-9 | tests failed (tip abcdef123) | f | none\n" % stamp(20)
    with open(os.path.join(plan, "PROBLEMS-FROM-COD.md"), "a", encoding="utf-8", newline="") as f:
        f.write(old + "%s | late | twenty days old | f | none\n" % stamp(20))
    refs = [g["ref"] for g in json.loads(call("/problems?view=groups&page_size=50")[1])["groups"]]
    ok("integrate" in refs and "late" not in refs, "older than the retention: only what still needs action is listed (%r)" % refs)
    os.makedirs(os.path.join(tmp, ".claude"), exist_ok=True)
    sys.path.insert(0, hooks); import kit_config as kc; srv._kit_config_mod = lambda: kc
    kc.set("console.problems_retention_days", 30, tmp)
    refs = [g["ref"] for g in json.loads(call("/problems?view=groups&page_size=50")[1])["groups"]]
    ok("late" in refs, "the page follows the retention setting")

    # one source: the served pages carry the file content, whatever older copy the page file has
    pages = sorted(glob.glob(os.path.join(hooks, "agent-console*.html")))
    ok(len(pages) == 9, "nine pages")
    for p in pages:
        body = srv._inject_problems_panel(open(p, "rb").read())
        ok(b"view=groups" in body and body.count(b"<!-- problems-panel:begin -->") == 1 and body.count(b"<!-- problems-panel:end -->") == 1, "%s: served with the shared panel" % os.path.basename(p))
    src = open(os.path.join(hooks, "agent-console-server.py"), encoding="utf-8").read()
    ok("_inject_console_settings(_inject_problems_panel(body))" in src.split("def _serve_html_file")[1], "_serve_html_file (every page route) injects the shared panel")
    srv.PROBLEMS_PANEL_JS = os.path.join(tmp, "missing.js")
    ok(srv._inject_problems_panel(b"<p>x</p>") == b"<p>x</p>", "missing panel file: page unchanged")
finally:
    httpd.shutdown(); httpd.server_close()
print("problems panel groups tests OK")
