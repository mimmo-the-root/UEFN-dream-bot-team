#!/usr/bin/env python3
"""T-796: the automatic pipeline works with Cod (claude), OpenCode, both or none. Fake executables on a temp PATH, temp labs only.
No real worker is started: start_run is replaced by a recorder and the watchdog runs with dry_run or a fake Popen."""
import json
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t796-no-global-kit-settings.json")
import model_health as mh  # noqa: E402
import model_route  # noqa: E402
import watchdog  # noqa: E402
import worker_resolve as wr  # noqa: E402

NOW = time.time()
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def fake_path(*names):
    """A temp folder holding fake executables; returns it as a PATH value."""
    d = tempfile.mkdtemp(prefix="t796-bin-")
    for n in names:
        p = os.path.join(d, n + (".cmd" if os.name == "nt" else ""))
        with open(p, "w", newline="\n") as f:
            f.write("@echo off\r\n" if os.name == "nt" else "#!/bin/sh\n")
        os.chmod(p, 0o755)
    return d


def mklab(setting=None):
    proj = tempfile.mkdtemp(prefix="t796-proj-")
    lab = os.path.join(proj, "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan", "config"):
        os.makedirs(os.path.join(lab, d))
    if setting:
        with open(os.path.join(lab, "config", "kit-settings.json"), "w") as f:
            json.dump({"pipeline": {"worker": setting}}, f)
    return lab


def pkg(lab, name, worker):
    with open(os.path.join(lab, "relay", "inbox", name), "w", newline="\n") as f:
        f.write("id: x\ntitle: t\nrisk: low\nworker: %s\ndo: fake job\n---\n" % worker)


def health(lab):
    s = {}
    mh.record_result(s, "groq", "g-fast", {"ok": True}, NOW)
    p = os.path.join(lab, "logs", "fake-health.json")
    with open(p, "w", newline="\n") as f:
        json.dump(s, f)
    return p


lab0 = mklab()
CLAUDE, OPENCODE, BOTH, NONE = fake_path("claude"), fake_path("opencode"), fake_path("claude", "opencode"), fake_path()

# 1. resolution: only claude, only opencode, both, none (an explicit PATH searches only that PATH)
r = wr.resolve(lab0, path=CLAUDE, setting_value="auto")
check("only claude: cod ready, opencode not installed", r["workers"]["cod"]["ready"] and r["workers"]["opencode"]["why"] == "not installed" and not r["none"])
r = wr.resolve(lab0, path=OPENCODE, setting_value="auto")
check("only opencode: opencode ready, cod not installed", r["workers"]["opencode"]["ready"] and r["workers"]["cod"]["why"] == "not installed" and not r["none"])
r = wr.resolve(lab0, path=BOTH, setting_value="auto")
check("both: both ready", r["workers"]["cod"]["ready"] and r["workers"]["opencode"]["ready"])
r = wr.resolve(lab0, path=NONE, setting_value="auto")
check("none: nothing ready and the none flag is set", r["none"] and not r["workers"]["cod"]["ready"] and not r["workers"]["opencode"]["ready"])

# 2. the setting override
r = wr.resolve(lab0, path=BOTH, setting_value="cod")
check("pipeline.worker=cod switches opencode off", r["workers"]["cod"]["ready"] and not r["workers"]["opencode"]["ready"] and "pipeline.worker=cod" in r["workers"]["opencode"]["why"])
r = wr.resolve(lab0, path=BOTH, setting_value="opencode")
check("pipeline.worker=opencode switches cod off", r["workers"]["opencode"]["ready"] and not r["workers"]["cod"]["ready"])
check("an unknown value counts as auto", wr.resolve(lab0, path=BOTH, setting_value="banana")["setting"] == "auto")
check("setting is read from kit-settings.json of the project", wr.setting(mklab("opencode")) == "opencode" and wr.setting(mklab()) == "auto")

# 3. the command is built from the executable found; with only claude no opencode word appears
r = wr.resolve(lab0, path=CLAUDE, setting_value="auto")
cmd = wr.cod_cmd(r)
check("cod command starts with the found executable", cmd.lower().startswith(r["workers"]["cod"]["exe"].lower()) and " -p " in cmd, cmd)
check("cod command has no opencode word", "opencode" not in cmd.lower(), cmd)
check("opencode command is built from its own executable", wr.oc_cmd(wr.resolve(lab0, path=OPENCODE, setting_value="auto")).split(" run ")[0].lower().endswith("opencode.cmd" if os.name == "nt" else "opencode"))

# 4. the command that start_run really builds: contains the project as cwd and no opencode word; the model is pinned as dream:<provider>/<model>
seen = {}


class FakeProc:
    pid = 4242


def fake_popen(argv, **kw):
    seen["argv"], seen["cwd"] = list(argv), kw.get("cwd")
    return FakeProc()


real_popen = watchdog.subprocess.Popen
watchdog.subprocess.Popen = fake_popen
try:
    lab = mklab()
    pkg(lab, "010-job.md", "cod")
    watchdog.start_run(wr.cod_cmd(r), os.path.join(lab, "relay", "inbox", "010-job.md"), os.path.dirname(lab), model="groq/g-fast")
finally:
    watchdog.subprocess.Popen = real_popen
check("start_run: cwd is the project that holds the lab", os.path.abspath(seen.get("cwd", "")) == os.path.abspath(os.path.dirname(lab)))
check("start_run: argv has no opencode word", seen.get("argv") and not any("opencode" in a.lower() for a in seen["argv"]), str(seen.get("argv")))
check("start_run: free model is pinned for the router", "dream:groq/g-fast" in (seen.get("argv") or []), str(seen.get("argv")))

# 5. messages, said once per worker
lab = mklab()
pkg(lab, "020-oc.md", "opencode")
pkg(lab, "021-oc.md", "opencode")
res = wr.resolve(lab, path=CLAUDE, setting_value="auto")
lines = wr.lines(lab, res)
check("message: opencode not installed, 2 packages affected", lines["opencode"] == "opencode: not installed, 2 packages affected", str(lines))
check("message: cod ready", lines["cod"] == "cod: ready")
first = wr.report(lab, res, now=NOW)
second = wr.report(lab, res, now=NOW + 300)
log = open(os.path.join(lab, "logs", "watchdog.log"), encoding="utf-8").read()
check("said once: first report writes both lines, second none", len(first) == 2 and second == [] and log.count("opencode: not installed") == 1, log)
check("status file for the console exists", json.load(open(os.path.join(lab, "logs", "workers-status.json")))["lines"]["cod"] == "cod: ready")
none_res = wr.resolve(lab, path=NONE, setting_value="auto")
check("none: the plain sentence", wr.lines(lab, none_res)["none"] == "No worker program found: install Claude Code or set pipeline.worker")

# 6. model_route: a missing program is not "no free route configured"
lab = mklab()
hp = health(lab)
open(os.path.join(lab, "logs", "router-mode.txt"), "w").write("free\n")
route = model_route.current_route(lab, "cod", None, now=NOW, health_path=hp, free_cmd="claude-t796-missing -p {do} {model}", run_cmd="claude-t796-missing -p {do}")
check("route reason names the missing program", route["reason"] == "worker program not found: claude-t796-missing" or "no free route" not in route["reason"], route["reason"])
check("route reason is not the old vague text", "no free route configured" not in route["reason"], route["reason"])
check("route says which program is missing", route.get("worker_missing") == "claude-t796-missing", str(route.get("worker_missing")))

# 7. a package that names the missing worker does not block the queue (dry run, only claude on PATH)
lab = mklab()
pkg(lab, "030-oc.md", "opencode")
pkg(lab, "031-cod.md", "cod")
hp = health(lab)
real_find = wr.find_exe
wr.find_exe = lambda w, path=None: real_find(w, CLAUDE)
try:
    action, cod = watchdog.run(lab, dry_run=True, now=NOW, health_path=hp, assign_path=os.path.join(lab, "logs", "a.json"))
finally:
    wr.find_exe = real_find
check("queue goes on: the cod package would start, the opencode one is not touched", "would start 031-cod" in action and "030-oc" not in action, action)
check("no opencode spawn when opencode is missing (no wake failure text)", "wake failed" not in action and "WinError" not in action, action)
check("the opencode package stays in inbox", os.path.isfile(os.path.join(lab, "relay", "inbox", "030-oc.md")))

# 8. nothing installed: held with the clear reason, not a crash and not a start
lab = mklab()
pkg(lab, "040-cod.md", "cod")
hp = health(lab)
wr.find_exe = lambda w, path=None: ""


class NoPath:   # the real PATH of the test machine may hold claude: model_route must see an empty one
    which = staticmethod(lambda *a, **k: None)


real_shutil = model_route.shutil
model_route.shutil = NoPath
try:
    action, cod = watchdog.run(lab, dry_run=True, now=NOW, health_path=hp, assign_path=os.path.join(lab, "logs", "a.json"))
finally:
    wr.find_exe = real_find
    model_route.shutil = real_shutil
check("none installed: nothing starts, reason says the program is missing", "would start" not in action and ("not found" in action or "not installed" in action), action)

# 8a. no worker installed at all (a GitHub runner): held, reason "not installed", the plain sentence, decision log says it
lab = mklab()
pkg(lab, "045-cod.md", "cod")
hp = health(lab)
wr.find_exe = lambda w, path=None: ""
model_route.shutil = NoPath
try:
    action, cod = watchdog.run(lab, dry_run=True, now=NOW, health_path=hp, assign_path=os.path.join(lab, "logs", "a.json"))
    real_report = wr.report(lab, wr.resolve(lab), now=NOW)
finally:
    wr.find_exe = real_find
    model_route.shutil = real_shutil
check("no worker: the package is held, nothing starts", "would hold 045-cod" in action and "would start" not in action, action)
check("no worker: the reason says not installed", "not installed" in action, action)
check("no worker: the plain sentence is written once", any(t == "No worker program found: install Claude Code or set pipeline.worker" for t in real_report), str(real_report))
status = json.load(open(os.path.join(lab, "logs", "workers-status.json")))
check("no worker: the status file for the console says none", status["none"] is True and status["lines"]["none"].startswith("No worker program found"), str(status))

# 8b0. only OpenCode installed: the cod package is held, the opencode package is woken (the queue goes on)
lab = mklab()
pkg(lab, "046-cod.md", "cod")
pkg(lab, "047-oc.md", "opencode")
hp = health(lab)
OC_ONLY = fake_path("opencode")
wr.find_exe = lambda w, path=None: real_find(w, OC_ONLY) if w == "opencode" else ""
model_route.shutil = NoPath
try:
    action, cod = watchdog.run(lab, dry_run=True, now=NOW, health_path=hp, assign_path=os.path.join(lab, "logs", "a.json"))
finally:
    wr.find_exe = real_find
    model_route.shutil = real_shutil
check("only opencode: the cod package is held with the reason", "would hold 046-cod" in action and "not installed" in action, action)
check("only opencode: its own package is woken, the queue goes on", "would wake opencode" in action, action)

# 8b. a claim writes one NIGHT-LOG line
lab = mklab()
watchdog.night_log(lab, NOW, "796-x.md", "claimed")
nl = open(os.path.join(lab, "plan", "NIGHT-LOG-%s.md" % time.strftime("%Y-%m-%d", time.localtime(NOW))), encoding="utf-8").read()
check("claim writes a NIGHT-LOG line", " | pkg-796 | claim | ok | claimed" in nl, nl)

# 9. the console pipeline box says it too
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("acs796", os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)
lab = mklab()
pkg(lab, "050-oc.md", "opencode")
wr.report(lab, wr.resolve(lab, path=CLAUDE, setting_value="auto"), now=NOW)
box = {"state": "green", "reason": "The automatic pipeline is running well."}
srv._add_workers(box, lab)
check("console box: opencode not installed, cod ready, still green", box["state"] == "green" and "opencode: not installed, 1 packages affected" in box["reason"] and "cod: ready" in box["reason"], box["reason"])
wr.report(lab, wr.resolve(lab, path=NONE, setting_value="auto"), now=NOW + 400)
box = {"state": "green", "reason": "x"}
srv._add_workers(box, lab)
check("console box: no worker at all says what to do", box["state"] == "yellow" and box["reason"] == "No worker program found: install Claude Code or set pipeline.worker", box["reason"])

shutil.rmtree(CLAUDE, ignore_errors=True)
print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
