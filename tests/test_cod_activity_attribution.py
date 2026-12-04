#!/usr/bin/env python3
"""B-007: activity rows and lease renewal belong to the exact run that wrote them."""
import json
import os
import subprocess
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "tools"))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import watchdog as W
import relay_lease as rl

HOOK = os.path.join(root, "project-template", "Claude", "hooks", "cod_activity.py")
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = tempfile.mkdtemp(prefix="attrib_")
    for part in ("inbox", "running", "outbox", "lease"):
        os.makedirs(os.path.join(lab, "relay", part))
    os.makedirs(os.path.join(lab, "logs"))
    return lab


def package(lab, name):
    path = os.path.join(lab, "relay", "running", name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-x\nworker: cod\ndo: x\n")
    return path


def row(lab):
    path = os.path.join(lab, "logs", "cod-activity.jsonl")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_hook(lab, pkg, token, session, event="PostToolUse", worker="cod"):
    env = dict(os.environ, UEFN_LAB=lab, UEFN_COD_SAY="0", UEFN_PACKAGE_ID=pkg, COD_PACKAGE_ID=pkg,
               UEFN_RUN_TOKEN=token, CLAUDE_SESSION_ID=session, UEFN_WORKER=worker)
    for key in ("COD_WORKER", "CLAUDE_PACKAGE_ID"):
        env.pop(key, None)
    payload = {"hook_event_name": event, "tool_name": "Bash", "tool_response": {}}
    r = subprocess.run([sys.executable, HOOK], input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=30)
    check("hook exit code", r.returncode == 0, str(r.returncode))


lab = mklab()
pkg = package(lab, "360-a.md")
probe = os.path.join(lab, "probe.py")
seen = os.path.join(lab, "seen.json")
with open(probe, "w", encoding="utf-8", newline="\n") as f:
    f.write("import json, os, sys\n")
    f.write("keys = ('UEFN_PACKAGE_ID', 'COD_PACKAGE_ID', 'UEFN_RUN_TOKEN', 'CLAUDE_SESSION_ID', 'UEFN_WORKER')\n")
    f.write("open(sys.argv[1], 'w', encoding='utf-8').write(json.dumps({k: os.environ.get(k, '') for k in keys}))\n")
# T-698: since T-616 the CALLER (watchdog.run) claims the lease first (pid 0) and hands the run env to start_run(env=...);
# start_run no longer invents a token itself (it used to, B-007, and exposed last_token/last_session). Same order here.
lease0 = rl.claim(lab, "360-a.md", "cod", pid=0)
child_env = os.environ.copy()
child_env["UEFN_RUN_TOKEN"] = lease0["token"]
for _k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID"):
    child_env[_k] = lease0["pkg"]
child_env["UEFN_WORKER"] = "cod"
W.start_run('%s "%s" "%s"' % (sys.executable.replace("\\", "/"), probe.replace("\\", "/"), seen.replace("\\", "/")), pkg, lab, env=child_env)
for _ in range(100):
    if os.path.isfile(seen):
        break
    time.sleep(0.05)
check("start_run: child received the run env", os.path.isfile(seen))
if os.path.isfile(seen):
    got = json.load(open(seen, encoding="utf-8"))
    check("start_run: package id", got["UEFN_PACKAGE_ID"] == "360-a" and got["COD_PACKAGE_ID"] == "360-a", str(got))
    check("start_run: token matches the lease", got["UEFN_RUN_TOKEN"] == rl.read_lease(lab, "360-a.md")["token"] != "", str(got))
    # T-698: the Cod caller sets no CLAUDE_SESSION_ID (only the OpenCode wake does); the hook matches Cod rows by token alone
    # (see "row: matching lease renewed" below), so the old "session matches the lease" check is replaced by that token-only renewal.
    check("start_run: the child's token alone renews its lease", (run_hook(lab, "360-a", got["UEFN_RUN_TOKEN"], "") or True)
          and rl.read_lease(lab, "360-a.md")["cursor"]["calls"] == 1, str(rl.read_lease(lab, "360-a.md")))
    check("start_run: worker is cod", got["UEFN_WORKER"] == "cod", str(got))

lab = mklab()
package(lab, "361-a.md")
package(lab, "362-b.md")
a = rl.claim(lab, "361-a.md", "cod", pid=10, now=1000.0, session="s-a", token="tok-a")
b = rl.claim(lab, "362-b.md", "cod", pid=11, now=1000.0, session="s-b", token="tok-b")
run_hook(lab, "361-a", "tok-a", "s-a")
last = row(lab)[-1]
check("row: package, worker, session and token", last["pkg"] == "361-a" and last["worker"] == "cod" and last["session"] == "s-a" and last["token"] == "tok-a", str(last))
check("row: matching lease renewed", rl.read_lease(lab, "361-a.md")["cursor"]["calls"] == 1)
check("row: other lease untouched", rl.read_lease(lab, "362-b.md")["cursor"]["calls"] == 0)
run_hook(lab, "361-a", "wrong-token", "chat-session")
check("row: another session cannot renew", rl.read_lease(lab, "361-a.md")["cursor"]["calls"] == 1)
run_hook(lab, "362-b", "tok-b", "s-b")
check("row: second package renews its own lease", rl.read_lease(lab, "362-b.md")["cursor"]["calls"] == 1)
run_hook(lab, "361-a", "", "")
check("row: a tokenless hook does not renew", rl.read_lease(lab, "361-a.md")["cursor"]["calls"] == 1)
run_hook(lab, "361-a", "tok-a", "s-a", event="Stop")
check("row: Stop is not progress", rl.read_lease(lab, "361-a.md")["cursor"]["calls"] == 1)

print("test_cod_activity_attribution: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
