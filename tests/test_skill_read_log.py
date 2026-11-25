"""Skill read log: a Read of SKILL.md is recorded once, other files are ignored, the track is visible to the Architecture page."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import skill_read_log as S

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


payload = {"hook_event_name": "PostToolUse", "tool_name": "Read",
           "tool_input": {"file_path": "/skills/genre/party-mini-games/SKILL.md"}}
with tempfile.TemporaryDirectory() as d:
    claude = os.path.join(d, "Claude")
    os.makedirs(os.path.join(claude, "relay", "running"))
    open(os.path.join(claude, "relay", "running", "324-t-160-skill-read-log.md"), "w").close()
    for k in ("CLAUDE_TRACK", "CLAUDE_PACKAGE_ID", "DREAM_PACKAGE_ID"):
        os.environ.pop(k, None)
    r = S.row_from_payload(payload, claude)
    check("a SKILL.md read records the skill folder and the running command track",
          r and r["event"] == "skill_read" and r["skill"] == "party-mini-games" and r["track"] == "cmd-324")
    check("the log line carries no full path and no secret", all("skills/genre" not in str(v) for v in r.values()))
    os.environ["CLAUDE_TRACK"] = "task-T-160"
    r2 = S.row_from_payload(payload, claude)
    check("an explicit track wins over the relay folder", r2 and r2["track"] == "task-T-160")
    os.environ.pop("CLAUDE_TRACK", None)
    check("other files are ignored", S.row_from_payload({"tool_input": {"file_path": "C:/x/README.md"}}, claude) is None)
    check("failed reads are ignored", S.row_from_payload(dict(payload, hook_event_name="PostToolUseFailure"), claude) is None)
    check("junk payloads do not raise", S.row_from_payload({}, claude) is None)

    script = os.path.join(HOOKS, "skill_read_log.py")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=d, CLAUDE_TRACK="cmd-324")
    p1 = subprocess.run([sys.executable, script], input=json.dumps(payload), text=True, capture_output=True, env=env)
    log = os.path.join(claude, "logs", "skill-reads.jsonl")
    rows = [json.loads(ln) for ln in open(log, encoding="utf-8") if ln.strip()] if os.path.exists(log) else []
    check("the real hook writes one valid line to the project log",
          p1.returncode == 0 and len(rows) == 1 and set(rows[0]) == {"ts", "event", "skill", "track"} and rows[0]["skill"] == "party-mini-games")
    p2 = subprocess.run([sys.executable, script], input=json.dumps({"tool_input": {"file_path": "C:/x/README.md"}}),
                        text=True, capture_output=True, env=env)
    rows2 = [json.loads(ln) for ln in open(log, encoding="utf-8") if ln.strip()]
    check("a normal file adds no line", p2.returncode == 0 and len(rows2) == 1)

st = json.load(open(os.path.join(ROOT, "project-template", ".claude", "settings.json"), encoding="utf-8-sig"))
wired = any(e.get("matcher") == "Read" and any("skill_read_log.py" in h.get("command", "") for h in e.get("hooks", []))
            for e in (st.get("hooks", {}).get("PostToolUse") or []))
check("the PostToolUse Read hook is wired in the template settings", wired)
print("ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
