"""T-759: the router mode must never flip from a chosen mode (free) to the default auto because routing.json is missing, empty,
half written, locked, or because the router restarted. Runs on a fake router home (DREAM_ROUTER_HOME), never the real one.
ROUTER_PY=<path> runs the same checks on another copy of dream_router.py (used to show the tests fail before the fix)."""
import os, sys, json, tempfile, threading, time, builtins, importlib.util, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix="router-mode-flip-")
os.environ["DREAM_ROUTER_HOME"] = BASE
src = os.environ.get("ROUTER_PY") or os.path.join(HERE, "..", "user-level-hooks", "dream_router.py")
sys.path.insert(0, os.path.dirname(os.path.abspath(src)))
spec = importlib.util.spec_from_file_location("dream_router_under_test", src)
dr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dr)
dr.reconcile_claude_settings = lambda why: ""  # never touch the owner's Claude Code settings from a test
FAILS = []
_n = [0]


def check(what, ok):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def restart():
    """What a router restart does to memory: everything in RAM is gone, only the files remain."""
    dr._LAST_ROUTING.clear()
    for name in ("_LAST_MODE", "_EFFECTIVE"):
        if hasattr(dr, name):
            getattr(dr, name)[0] = None
    if hasattr(dr, "_FALLBACK_SEEN"):
        dr._FALLBACK_SEEN.clear()


def fresh(mode="free", extra=None):
    """A new fake home with a clean routing.json and a router that has never run (no memory)."""
    _n[0] += 1
    home = os.path.join(BASE, "h%d" % _n[0])
    os.makedirs(home)
    dr.HOME = home
    restart()
    cfg = {"enabled": True, "mode": mode}
    cfg.update(extra or {})
    with open(os.path.join(home, "routing.json"), "w") as f:
        json.dump(cfg, f)
    return home


def RP(home):
    return os.path.join(home, "routing.json")


def locked_open_factory(real_open):
    def locked_open(path, *a, **k):
        if os.path.basename(str(path)) == "routing.json":
            raise PermissionError(13, "locked", str(path))
        return real_open(path, *a, **k)
    return locked_open


def run_file_cases():
    for label, content in (("missing", None), ("empty (0 bytes)", ""), ("empty object {}", "{}"),
                           ("half written", '{"enabled": true, "mo'), ("wrong type (a list)", "[1,2]")):
        home = fresh()
        check("clean read first: free (%s)" % label, dr.settings()["mode"] == "free")
        if content is None:
            os.remove(RP(home))
        else:
            with open(RP(home), "w") as f:
                f.write(content)
        check("%s, router running: stays free" % label, dr.settings()["mode"] == "free")
        restart()
        check("%s, after a restart: stays free" % label, dr.settings()["mode"] == "free")


def run_locked_cases():
    fresh()
    dr.settings()
    real_open = builtins.open
    builtins.open = locked_open_factory(real_open)
    try:
        check("PermissionError on read, router running: stays free", dr.settings()["mode"] == "free")
        restart()
        check("PermissionError on read, after a restart: stays free", dr.settings()["mode"] == "free")
    finally:
        builtins.open = real_open


class Srv:
    def __enter__(self):
        self.s = dr.QuietServer(("127.0.0.1", 0), dr.Handler)
        self.port = self.s.server_address[1]
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *a):
        self.s.shutdown()
        self.s.server_close()

    def req(self, path, body=None):
        r = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), method="POST" if body is not None else "GET",
                                   data=json.dumps(body).encode() if body is not None else None,
                                   headers={"X-Router-Action": "1", "User-Agent": "test-759"})
        try:
            with urllib.request.urlopen(r, timeout=15) as resp:
                return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode() or "{}")


def run_post_cases():
    with Srv() as srv:
        home = fresh(extra={"chain": ["gemini", "groq"], "spread": False})
        srv.req("/router/state")
        real_open = builtins.open
        with open(RP(home)) as f:
            before = f.read()
        builtins.open = locked_open_factory(real_open)
        try:
            code, _ = srv.req("/router/mode", {"mode": "auto"})
        finally:
            builtins.open = real_open
        check("POST /router/mode with the file locked: refused with 503 (got %s)" % code, code == 503)
        with open(RP(home)) as f:
            check("POST /router/mode with the file locked: file untouched", f.read() == before)
        # file emptied: choosing plan must keep the other settings we knew
        srv.req("/router/state")
        open(RP(home), "w").close()
        code, j = srv.req("/router/mode", {"mode": "plan"})
        with open(RP(home)) as f:
            saved = json.load(f)
        check("POST /router/mode on an empty file: ok and mode plan", code == 200 and saved.get("mode") == "plan")
        check("POST /router/mode on an empty file: other keys kept (chain)", saved.get("chain") == ["gemini", "groq"])
        code, j = srv.req("/router/mode", {"mode": "free"})
        check("POST /router/mode free: answers free", code == 200 and j.get("mode") == "free")
        os.remove(RP(home))
        restart()
        code, j = srv.req("/router/mode")
        check("after set free, file gone, restart: GET /router/mode says free (got %s)" % j.get("mode"), j.get("mode") == "free")


def run_concurrent_case():
    with Srv() as srv:
        home = fresh(extra={"chain": ["gemini"]})
        dr.settings()
        stop = threading.Event()
        good = {"enabled": True, "mode": "free", "chain": ["gemini"]}
        text = json.dumps(good)

        def atomic_writer():  # temp-and-rename, like budget_governor
            while not stop.is_set():
                tmp = RP(home) + ".w1.tmp"
                with open(tmp, "w") as f:
                    json.dump(good, f, indent=1)
                try:
                    os.replace(tmp, RP(home))
                except OSError:
                    pass
                time.sleep(0.002)

        def plain_writer():  # not atomic: truncates, then writes in two steps
            while not stop.is_set():
                try:
                    with open(RP(home), "w") as f:
                        f.write(text[:10])
                        f.flush()
                        time.sleep(0.003)
                        f.write(text[10:])
                except OSError:
                    pass
                time.sleep(0.002)
        ts = [threading.Thread(target=atomic_writer, daemon=True), threading.Thread(target=plain_writer, daemon=True)]
        for t in ts:
            t.start()
        modes = []
        for i in range(200):
            code, j = srv.req("/router/state")
            modes.append(j["settings"]["mode"] if code == 200 else "HTTP%d" % code)
        stop.set()
        for t in ts:
            t.join(2)
        bad = [m for m in modes if m != "free" and m != "HTTP503"]
        check("200 GET /router/state during concurrent writers: always free or 503 (bad: %s)" % sorted(set(bad)), not bad)


def run_log_cases():
    if not hasattr(dr, "_mode_log"):
        check("mode-changes.jsonl instrumentation present", False)
        return
    home = fresh()
    dr.settings()
    os.remove(RP(home))
    restart()
    dr.settings()
    dr.settings()
    log = os.path.join(home, "mode-changes.jsonl")
    with open(log) as f:
        lines = [json.loads(x) for x in f]
    check("log has a start line and a fallback line", any(x["event"] == "start" for x in lines) and any(x["event"] == "fallback" for x in lines))
    check("at most one fallback line per reason per minute", sum(1 for x in lines if x["event"] == "fallback") == 1)
    with Srv() as srv:
        srv.req("/router/mode", {"mode": "plan"})
    with open(log) as f:
        lines = [json.loads(x) for x in f]
    ch = [x for x in lines if x["event"] == "change" and x["new"] == "plan"]
    check("a POST that changes the mode is logged with endpoint, user agent and action",
          bool(ch) and ch[-1]["endpoint"] == "POST /router/mode" and ch[-1]["user_agent"] == "test-759" and ch[-1]["x_router_action"] == "1")


for fn in (run_file_cases, run_locked_cases, run_post_cases, run_concurrent_case, run_log_cases):
    try:
        fn()
    except Exception as e:  # a crash is a failure of that group, the others still run
        check("%s crashed: %s: %s" % (fn.__name__, type(e).__name__, e), False)
print("FAILED: %d" % len(FAILS) if FAILS else "ok router_mode_flip")
sys.exit(1 if FAILS else 0)
