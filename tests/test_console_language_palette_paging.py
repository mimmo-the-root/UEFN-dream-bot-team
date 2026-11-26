"""pkg-452: language, palette and paging size visibly drive the Console and Skills pages."""
import importlib.util, json, os, re, sys, tempfile, threading, http.server, socketserver, urllib.request, urllib.error

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, os.path.join(root, "tools"))
tmp = tempfile.mkdtemp(prefix="pkg452_")
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
os.makedirs(os.path.join(tmp, "Claude", "hooks"), exist_ok=True)
spec = importlib.util.spec_from_file_location("console_server_pkg452", os.path.join(hooks, "agent-console-server.py"))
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
            return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read() or b"{}", e.headers


def call_json(method, path, body=None, headers=None):
    c, b, _h = call(method, path, body, headers)
    try:
        return c, json.loads(b.decode("utf-8"))
    except Exception:
        return c, {"_raw": b.decode("utf-8", "replace")}


OK = {"X-Router-Action": "1"}
try:
    source = {}
    for name in ("agent-console.html", "agent-console-skills.html"):
        with open(os.path.join(hooks, name), encoding="utf-8") as f:
            source[name] = f.read()

    console = source["agent-console.html"]
    skills = source["agent-console-skills.html"]
    check("both pages have the language script", all('id="kit-console-language"' in x and '"Stats":"Statistiche"' in x for x in (console, skills)))
    check("both pages have the palette look", all('id="kit-console-palette-look"' in x and "color-scheme:light" in x for x in (console, skills)))
    check("skills page uses one runtime page size", "var PGSIZE=" in skills and "parseInt(_KCS.page_size,10)" in skills)
    check("skills page has no hardcoded list page size", not re.search(r"(?:pg|GPAGE)\*5|/5\)", skills))

    c, d = call_json("POST", "/config", {"key": "console.language", "value": "it"}, OK)
    check("set language", c == 200 and d.get("value") == "it")
    c, d = call_json("POST", "/config", {"key": "console.palette", "value": "light"}, OK)
    check("set palette", c == 200 and d.get("value") == "light")
    c, d = call_json("POST", "/config", {"key": "console.page_size", "value": 50}, OK)
    check("set page size", c == 200 and d.get("value") == 50)

    c, b, h = call("GET", "/agent-console.html")
    html = b.decode("utf-8", "replace")
    check("console reflects language and palette", c == 200 and 'data-console-language="it"' in html and 'data-console-palette="light"' in html and "color-scheme:light" in html)
    check("console still sends no-store", "no-store" in h.get("Cache-Control", "").lower())
    check("build banner still present", 'data-console-build="%s"' % srv.BUILD_ID in html and srv.BUILD_ID in html)

    c, b, h = call("GET", "/agent-console-skills.html")
    skills_html = b.decode("utf-8", "replace")
    check("skills reflects page size and palette", c == 200 and 'data-console-page-size="50"' in skills_html and 'data-console-palette="light"' in skills_html and "color-scheme:light" in skills_html)
    check("skills still sends no-store", "no-store" in h.get("Cache-Control", "").lower())
    check("skills build banner still present", srv.BUILD_ID in skills_html)
finally:
    httpd.shutdown()
sys.exit(1 if fails else 0)
