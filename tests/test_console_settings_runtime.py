"""T-100: console.* and skills.* settings visibly affect console HTML and skill list payload."""
import importlib.util, json, os, sys, tempfile, threading, http.server, socketserver, urllib.request, urllib.error

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, os.path.join(root, "tools"))
tmp = tempfile.mkdtemp(prefix="t100_")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
os.makedirs(os.path.join(tmp, "Claude", "hooks"), exist_ok=True)
spec = importlib.util.spec_from_file_location("console_server_t100", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved_argv = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(srv)
sys.argv = saved_argv
srv.PROJECT_DIR = tmp

class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

httpd = S(("127.0.0.1", 0), srv.Handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d" % port
fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def call(method, path, body=None, headers=None):
    h = {"Content-Type": "application/json"}
    h.update(headers or {})
    req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(), method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read() or b"{}"


def call_json(method, path, body=None, headers=None):
    c, b = call(method, path, body, headers)
    try:
        return c, json.loads(b.decode("utf-8"))
    except Exception:
        return c, {"_raw": b.decode("utf-8", "replace")}


OK = {"X-Router-Action": "1"}
try:
    c, b = call("GET", "/agent-console.html")
    html = b.decode("utf-8", "replace")
    check("html serves", c == 200)
    check("default language attr", 'data-console-language="en"' in html)
    check("default palette attr", 'data-console-palette="dark"' in html)
    check("default page size attr", 'data-console-page-size="20"' in html)
    check("settings payload injected", "window.__KIT_CONSOLE_SETTINGS=" in html)

    c, d = call_json("POST", "/config", {"key": "console.language", "value": "it"}, OK)
    check("set language", c == 200 and d.get("value") == "it")
    c, d = call_json("POST", "/config", {"key": "console.palette", "value": "light"}, OK)
    check("set palette", c == 200 and d.get("value") == "light")
    c, d = call_json("POST", "/config", {"key": "console.page_size", "value": 50}, OK)
    check("set page_size", c == 200 and d.get("value") == 50)

    c, b = call("GET", "/agent-console.html")
    html = b.decode("utf-8", "replace")
    check("language reflected", 'data-console-language="it"' in html)
    check("palette reflected", 'data-console-palette="light"' in html)
    check("page size reflected", 'data-console-page-size="50"' in html)
    check("light palette css injected", "kit-console-palette" in html)

    c, d = call_json("GET", "/console-settings")
    check("console-settings endpoint", c == 200 and d["console"]["language"] == "it" and d["console"]["page_size"] == 50)

    fake = {
        "genres": [{"slug": "tycoon", "name": "Tycoon"}, {"slug": "obby", "name": "Obby"}],
        "totals": {"patterns": 2}, "brain": {"on": True, "pages": 3, "pending": 1},
    }
    real_summary = srv.skills_lib.summary if srv.skills_lib else None
    real_proj = srv.skills_lib.project_name if srv.skills_lib else None
    try:
        if srv.skills_lib:
            srv.skills_lib.summary = lambda: json.loads(json.dumps(fake))
            srv.skills_lib.project_name = lambda _p: "proj"
        c, d = call_json("POST", "/config", {"key": "skills.enabled", "value": ["tycoon"]}, OK)
        check("set skills.enabled", c == 200)
        c, d = call_json("POST", "/config", {"key": "skills.learn_mode", "value": "every-change"}, OK)
        check("set skills.learn_mode", c == 200)
        c, d = call_json("POST", "/config", {"key": "skills.second_brain", "value": False}, OK)
        check("set skills.second_brain", c == 200)
        c, d = call_json("GET", "/skills-data")
        check("skills-data filtered", c == 200 and [g["slug"] for g in d.get("genres", [])] == ["tycoon"])
        check("skills-data filter count", d.get("genres_filtered_out") == 1)
        check("skills-data learn_mode", d.get("skills_settings", {}).get("learn_mode") == "every-change")
        check("skills-data brain off", d.get("brain", {}).get("disabled_by_setting") is True)
        check("skills-data console settings", d.get("console_settings", {}).get("page_size") == 50)
    finally:
        if srv.skills_lib and real_summary:
            srv.skills_lib.summary = real_summary
            srv.skills_lib.project_name = real_proj

    p = os.path.join(hooks, "agent-console-skills.html")
    s = open(p, encoding="utf-8").read()
    check("skills page reads runtime page_size", "__KIT_CONSOLE_SETTINGS" in s and "page_size" in s)
    check("skills page shows learn mode/brain", "learn_mode" in s and "second brain" in s)
finally:
    httpd.shutdown()
sys.exit(1 if fails else 0)
