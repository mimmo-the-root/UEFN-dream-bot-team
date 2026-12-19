#!/usr/bin/env python3
"""worker_resolve.py - which worker programs this machine really has (T-796).

The automatic pipeline has two workers: Cod (Claude Code, headless `claude -p`) and OpenCode. Neither is required.
`pipeline.worker` in config/kit-settings.json: "auto" (default) uses what is installed, "cod" or "opencode" forces one.
The command is built here from the executable that was found, never from a hand-written path.

  resolve(lab, path=None, setting=None) -> {"setting", "workers": {"cod": {...}, "opencode": {...}}, "none": bool}
  cod_cmd(res) / oc_cmd(res)             -> command template for watchdog.start_run ({do}, {loop}, {model})
  report(lab, res, now)                  -> writes logs/workers-status.json, and ONE watchdog.log line per worker state change
  python tools/worker_resolve.py LAB     -> prints the resolution (read-only)
"""
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

EXE = {"cod": "claude", "opencode": "opencode"}
VALUES = ("auto", "cod", "opencode")
NONE_MESSAGE = "No worker program found: install Claude Code or set pipeline.worker"


def project_of(lab):
    return os.path.dirname(os.path.abspath(lab))


def setting(lab):
    """pipeline.worker from kit-settings.json; anything unknown counts as auto."""
    try:
        import kit_config
        v = str(kit_config.get("pipeline.worker", project_of(lab), "auto") or "auto").strip().lower()
    except Exception:
        v = "auto"
    return v if v in VALUES else "auto"


def _candidates(worker):
    home = os.path.expanduser("~")
    ext = ".exe" if os.name == "nt" else ""
    if worker == "cod":
        yield os.environ.get("CLAUDE_CODE_EXECPATH", "")
        yield os.path.join(home, ".local", "bin", "claude" + ext)
    else:
        yield os.path.join(home, ".opencode", "bin", "opencode" + ext)
        yield os.path.join(home, ".local", "bin", "opencode" + ext)


def find_exe(worker, path=None):
    """Full path of the worker program, or "". path=None: the PATH of this process plus the usual install folders.
    An explicit path (tests) searches only that PATH."""
    found = shutil.which(EXE[worker], path=path)
    if found:
        return found
    if path is not None:
        return ""
    for c in _candidates(worker):
        if c and os.path.isfile(c):
            return c
    return ""


def resolve(lab, path=None, setting_value=None):
    mode = setting_value if setting_value in VALUES else setting(lab)
    workers = {}
    for w in ("cod", "opencode"):
        exe = find_exe(w, path)
        if mode in ("cod", "opencode") and mode != w:
            workers[w] = {"ready": False, "exe": exe, "why": "switched off by pipeline.worker=%s" % mode}
        elif not exe:
            workers[w] = {"ready": False, "exe": "", "why": "not installed"}
        else:
            workers[w] = {"ready": True, "exe": exe, "why": "ready"}
    return {"setting": mode, "workers": workers, "none": not any(v["ready"] for v in workers.values())}


def _q(exe):
    return '"%s"' % exe if " " in exe else exe


def cod_cmd(res, paid=False):
    """Headless Claude Code. {model} becomes --model dream:<provider>/<model> (the router pin) when the route picked a free model.
    Router env (ANTHROPIC_BASE_URL) comes from the user's own Claude Code settings, the same as the interactive Cod."""
    w = res["workers"]["cod"]
    if not w["ready"]:
        return "" if w["why"] != "not installed" else "%s -p {do}{loop} {model}" % EXE["cod"]   # bare name: the route reports the missing program
    exe = w["exe"]
    return "%s -p {do}{loop} --permission-mode acceptEdits {model}" % _q(exe)


def oc_cmd(res, free=False):
    exe = res["workers"]["opencode"]["exe"] or EXE["opencode"]
    return ("%s run {do}{loop} {model}" if free else "%s run {do}") % _q(exe)


def _header_worker(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if ln.strip() == "---":
                    break
                if ln.lower().startswith("worker:"):
                    return ln.split(":", 1)[1].strip().lower() or "cod"
    except OSError:
        pass
    return "cod"


def packages_of(lab, worker):
    """Packages waiting in inbox/ or running/ that name this worker (no worker: line = cod)."""
    n = 0
    for sub in ("inbox", "running"):
        d = os.path.join(lab, "relay", sub)
        try:
            names = [x for x in os.listdir(d) if x.lower().endswith(".md")]
        except OSError:
            continue
        n += sum(1 for x in names if _header_worker(os.path.join(d, x)) == worker)
    return n


def lines(lab, res):
    """One plain sentence per worker, plus the 'none' sentence when nothing is usable."""
    out = {}
    for w, v in res["workers"].items():
        if v["ready"]:
            out[w] = "%s: ready" % w
        else:
            out[w] = "%s: %s, %d packages affected" % (w, v["why"], packages_of(lab, w))
    if res["none"]:
        out["none"] = NONE_MESSAGE
    return out


def report(lab, res, now=None):
    """Write logs/workers-status.json (the console reads it) and ONE line in logs/watchdog.log per worker whose state changed."""
    now = time.time() if now is None else now
    texts = lines(lab, res)
    path = os.path.join(lab, "logs", "workers-status.json")
    try:
        with open(path, encoding="utf-8") as f:
            before = json.load(f)
    except (OSError, ValueError):
        before = {}
    seen = before.get("lines") if isinstance(before.get("lines"), dict) else {}
    # compare the state, not the package count: the line is said once per change, not every cycle
    def key(t):
        return t.split(", ")[0]
    fresh = [t for k, t in texts.items() if key(seen.get(k, "")) != key(t)]
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"setting": res["setting"], "none": res["none"], "lines": texts, "at": int(now)}, f, indent=1)
            f.write("\n")
        if fresh:
            stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(now))
            with open(os.path.join(lab, "logs", "watchdog.log"), "a", encoding="utf-8", newline="\n") as f:
                for t in fresh:
                    f.write("%s | workers (pipeline.worker=%s) | %s\n" % (stamp, res["setting"], t))
    except OSError:
        pass
    return fresh


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    lab = argv[0] if argv else os.path.join(os.getcwd(), "Claude")
    res = resolve(lab)
    print(json.dumps({"setting": res["setting"], "none": res["none"],
                      "workers": {k: {"ready": v["ready"], "why": v["why"]} for k, v in res["workers"].items()},
                      "cod_cmd": cod_cmd(res)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
