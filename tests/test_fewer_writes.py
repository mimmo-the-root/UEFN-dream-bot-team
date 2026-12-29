#!/usr/bin/env python3
"""T-1049: kit files of a project are not rewritten all the time. Temp folders only; writes are counted, before is one per event."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import verse_map  # noqa: E402

fails = []
EVENTS = 8


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def stamp(path):
    return os.stat(path).st_mtime_ns if os.path.isfile(path) else 0


def old(path, secs=120):
    t = time.time() - secs
    os.utime(path, (t, t))


def count(path, action):
    """How many of EVENTS runs changed the file."""
    n = 0
    for i in range(EVENTS):
        before = stamp(path)
        action(i)
        time.sleep(0.02)
        n += stamp(path) != before
    return n


def run(cmd, payload, env):
    subprocess.run(cmd, input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=90)


def lines(path):
    return len(open(path, encoding="utf-8-sig").read().split("\n")) - 1 if os.path.isfile(path) else 0


home = tempfile.mkdtemp(prefix="t1049-home-")
project = tempfile.mkdtemp(prefix="t1049-proj-")
lab = os.path.join(project, "Claude")
os.makedirs(os.path.join(lab, "logs"))
env = dict(os.environ, USERPROFILE=home, HOME=home, CLAUDE_PROJECT_DIR=project, UEFN_LAB=lab, UEFN_COD_SAY="0")
env.pop("KIT_BATCH_SECONDS", None)

# activity log
activity = os.path.join(lab, "logs", "cod-activity.jsonl")
hook = [sys.executable, os.path.join(HOOKS, "cod_activity.py")]
ok_event = {"hook_event_name": "PostToolUse", "tool_name": "Read", "tool_response": {"stdout": "x"}}
n = count(activity, lambda i: run(hook, ok_event, env))
check("activity log: one write for %d tool calls in a minute" % EVENTS, n == 1, n)
run(hook, {"hook_event_name": "Stop"}, env)
check("activity log: the end of the turn writes every waiting row", lines(activity) == EVENTS + 1, lines(activity))

if os.name == "nt":
    ps = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
    transcript = os.path.join(home, "t.jsonl")

    def add_usage():
        with open(transcript, "a", encoding="utf-8") as f:
            f.write(json.dumps({"message": {"usage": {"input_tokens": 10, "output_tokens": 1}}}) + "\n")

    tokens = os.path.join(lab, "logs", "agent-console-tokens.json")
    session = os.path.join(lab, "logs", "agent-console-session.json")

    def call(i):
        add_usage()
        run(ps + [os.path.join(HOOKS, "agent-console-tokens.ps1")], {"transcript_path": transcript}, env)

    seen = []
    n = count(tokens, lambda i: (call(i), seen.append(stamp(session))))
    check("token counter: one write for %d tool calls in a minute" % EVENTS, n == 1, n)
    check("session file: written once, not at every call", len(set(seen)) == 1, len(set(seen)))
    run(ps + [os.path.join(HOOKS, "agent-console-session-stop.ps1")], {"transcript_path": transcript}, env)
    total = json.load(open(tokens, encoding="utf-8-sig"))["input"]
    check("end of the turn: the counter has every call and the session is idle",
          total == 10 * EVENTS and json.load(open(session, encoding="utf-8-sig"))["active"] is False, total)
    call(0)
    check("the next call says active again at once", json.load(open(session, encoding="utf-8-sig"))["active"] is True)

    mcp = os.path.join(lab, "logs", "agent-console-mcp.jsonl")
    mcp_event = {"hook_event_name": "PostToolUse", "tool_name": "mcp__unreal-mcp__list_toolsets", "tool_input": {}}
    n = count(mcp, lambda i: run(ps + [os.path.join(HOOKS, "agent-console-mcp.ps1")], mcp_event, env))
    check("editor call log: one write for %d calls in a minute" % EVENTS, n == 1, n)
    run(ps + [os.path.join(HOOKS, "agent-console-session-stop.ps1")], {}, env)
    check("editor call log: the end of the turn writes every waiting row", lines(mcp) == EVENTS, lines(mcp))

# Verse map: nothing is written again while the code does not change
with open(os.path.join(project, "a.verse"), "w", encoding="utf-8") as f:
    f.write("thing := class:\n    Go():void =\n        false\n")
out = os.path.join(lab, "docs", "map")
os.makedirs(out)
verse_map.cmd_build(project, out)
files = [os.path.join(out, f) for f in ("INDEX.md", "WIRING.md", "symbols.tsv", "meta.json")]
for f in files:
    old(f)
before = [stamp(f) for f in files]
verse_map.cmd_build(project, out)
check("Verse map: untouched when the code is the same", [stamp(f) for f in files] == before)
with open(os.path.join(project, "a.verse"), "a", encoding="utf-8") as f:
    f.write("other := class:\n    X:int = 1\n")
verse_map.cmd_build(project, out)
check("Verse map: rebuilt when the code changes", stamp(files[0]) != before[0])

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
