#!/usr/bin/env python3
"""Tests for the Cod activity hook: ok tool, denied tool, failure, garbage input, cap."""
import json, os, subprocess, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
hook = os.path.join(root, "project-template", "Claude", "hooks", "cod_activity.py")
lab = tempfile.mkdtemp()
os.makedirs(os.path.join(lab, "relay", "running"))
open(os.path.join(lab, "relay", "running", "247-t-089.md"), "w").write("x")
log = os.path.join(lab, "logs", "cod-activity.jsonl")
env = dict(os.environ, UEFN_LAB=lab, UEFN_COD_SAY="0")
for k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID", "UEFN_RUN_TOKEN", "CLAUDE_SESSION_ID", "UEFN_WORKER", "COD_WORKER"):
    env.pop(k, None)


def run(stdin, e=env):
    r = subprocess.run([sys.executable, hook], input=stdin, capture_output=True, text=True, env=e, timeout=30)
    assert r.returncode == 0, r.returncode
    assert r.stdout == "", "hook printed to stdout: %r" % r.stdout
    return r


def rows():
    return [json.loads(l) for l in open(log, encoding="utf-8").read().splitlines()]


run(json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_response": {"stdout": "hi"}}),
    dict(env, UEFN_PACKAGE_ID="247-t-089"))
r = rows()[-1]
assert r["event"] == "PostToolUse" and r["tool"] == "Bash" and r["ok"] and not r["blocked"] and r["pkg"] == "247-t-089", r
run(json.dumps({"hook_event_name": "PermissionDenied", "tool_name": "Bash", "reason": "x" * 500}))
r = rows()[-1]
assert r["blocked"] and not r["ok"] and len(r["reason"]) == 200, r
run(json.dumps({"hook_event_name": "PostToolUseFailure", "tool_name": "Edit", "error": "Permission to use Edit has been denied by the classifier"}))
r = rows()[-1]
assert r["blocked"] and not r["ok"] and r["reason"], r
run(json.dumps({"hook_event_name": "PostToolUseFailure", "tool_name": "Bash", "error": "exit 1"}))
r = rows()[-1]
assert not r["ok"] and not r["blocked"], r
run(json.dumps({"hook_event_name": "Stop"}), dict(env, UEFN_PACKAGE_ID="pkg-9"))
assert rows()[-1]["pkg"] == "pkg-9"
n = len(rows())
for g in ("", "not json {{", "[1,2]", "null", "\x00\xff"):
    run(g)
assert len(rows()) == n, "garbage input must not write"
# cap: preload 1999 lines then add 5 events
with open(log, "w", encoding="utf-8") as f:
    for i in range(1999):
        f.write(json.dumps({"event": "old", "i": i}) + "\n")
for i in range(5):
    run(json.dumps({"hook_event_name": "Notification", "message": "m%d" % i}))
rs = rows()
assert len(rs) == 2000, len(rs)
assert rs[-1]["event"] == "Notification" and rs[0].get("i") == 4, rs[0]
print("test_cod_activity: ok")

# screen line (owner 2026-11-25): START when a package starts or after 10 quiet minutes, STOP on Stop/SubagentStop; UEFN_COD_SAY=0 silences it
say = dict(env, UEFN_PACKAGE_ID="356-t-156", UEFN_RUN_TOKEN="tok356", CLAUDE_SESSION_ID="s356", UEFN_WORKER="cod"); say.pop("UEFN_COD_SAY")
lab2 = tempfile.mkdtemp(); os.makedirs(os.path.join(lab2, "relay", "running"))
open(os.path.join(lab2, "relay", "running", "356-t-156.md"), "w").write("x")
say["UEFN_LAB"] = lab2
def say_run(payload):
    r = subprocess.run([sys.executable, hook], input=json.dumps(payload), capture_output=True, text=True, env=say, timeout=30)
    assert r.returncode == 0
    return json.loads(r.stdout)["systemMessage"] if r.stdout.strip() else ""
m = say_run({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_response": {"stdout": "x"}})
assert m.startswith("[") and "START 356-t-156" in m and m[3] == ":" and m[6] == ":", m
assert say_run({"hook_event_name": "PostToolUse", "tool_name": "Read", "tool_response": {"stdout": "x"}}) == "", "second tool call of the same package must stay silent"
m = say_run({"hook_event_name": "Stop"})
assert "STOP 356-t-156" in m and "idle or finished" in m, m
assert say_run({"hook_event_name": "SubagentStop"}).endswith("(sub-agent done)")
assert subprocess.run([sys.executable, hook], input=json.dumps({"hook_event_name": "Stop"}), capture_output=True, text=True, env=dict(say, UEFN_COD_SAY="0")).stdout == ""
print("ok screen line")

# B-007: the package id comes only from the run env; the newest file in running/ is never used
import importlib.util
_spec = importlib.util.spec_from_file_location("cod_activity", hook)
_ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ca)
_lab = tempfile.mkdtemp(); _run = os.path.join(_lab, "relay", "running"); os.makedirs(_run)
open(os.path.join(_run, "356-t-156.md"), "w").write("worker: cod\n")
open(os.path.join(_run, "364-t-219.md"), "w").write("worker: opencode\n")
_old = {k: os.environ.pop(k, None) for k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID")}
assert _ca.package_id(_lab) == "", _ca.package_id(_lab)
os.environ["UEFN_PACKAGE_ID"] = "356-t-156"
assert _ca.package_id(_lab) == "356-t-156", _ca.package_id(_lab)
for k, v in _old.items():
    if v is None:
        os.environ.pop(k, None)
    else:
        os.environ[k] = v
print("ok package id needs the run env")

# a failed tool call keeps the first 200 characters of its error as the reason (it was empty: nobody could tell why Cod's runs ended early)
r = _ca.build_row({"hook_event_name": "PostToolUseFailure", "tool_name": "Read", "error": "File not found: C:\\x\\y.md"}, tempfile.mkdtemp())
assert r["ok"] is False and "File not found" in r["reason"] and r["blocked"] is False, r
print("ok failure reason is logged")
