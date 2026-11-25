#!/usr/bin/env python3
"""progress_beat.py: one row + heartbeat refresh, --wrap beats and passes the exit code; architecture_data counts a fresh progress row as activity."""
import json, os, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tool = os.path.join(ROOT, "tools", "progress_beat.py")
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import architecture_data as ad

lab = tempfile.mkdtemp()
out = os.path.join(lab, "relay", "outbox")
os.makedirs(out)
hb = os.path.join(out, "HEARTBEAT-cod.md")
open(hb, "w", encoding="utf-8", newline="\n").write("state: running 370\nlast_poll: 2000-01-01 00:00:00\ncurrent: 370\nlast_result: x\n")
log = os.path.join(lab, "logs", "progress.jsonl")


def rows():
    return [json.loads(l) for l in open(log, encoding="utf-8").read().splitlines()]


def run(*a):
    return subprocess.run([sys.executable, tool, "--lab", lab] + list(a), capture_output=True, text=True, timeout=60)


r = run("--worker", "cod", "--pkg", "370", "--note", "running test_x")
assert r.returncode == 0, r.stderr
x = rows()[-1]
assert x["event"] == "progress" and x["worker"] == "cod" and x["pkg"] == "370" and x["note"] == "running test_x" and x["ts"] > 0, x
h = open(hb, encoding="utf-8").read()
assert "state: running 370" in h and "current: 370" in h and "last_result: x" in h, h
assert "2000-01-01" not in h and "last_poll:" in h, h
# heartbeat file missing: created with only last_poll, no crash
r = run("--worker", "opencode", "--pkg", "1", "--note", "n")
assert r.returncode == 0 and os.path.exists(os.path.join(out, "HEARTBEAT-opencode.md"))
# --wrap: fake 7 s command, beat every 2 s, exit code passes through
n0 = len(rows())
t = time.time()
r = run("--worker", "cod", "--pkg", "370", "--every", "2", "--wrap", "--", sys.executable, "-c", "import time,sys; time.sleep(7); sys.exit(3)")
assert r.returncode == 3, r.returncode
assert len(rows()) - n0 >= 2, len(rows()) - n0
assert time.time() - t >= 7
assert run("--worker", "cod", "--wrap", "--", sys.executable, "-c", "pass").returncode == 0

# architecture_data: a progress row keeps the worker active (payload), an old one does not
now = int(time.time())
assert ad.progress_last(lab, "cod", now) >= now - 60
assert ad.progress_last(lab, "cod", now + 700) == 0
lab2 = tempfile.mkdtemp()
for sub in ("logs", "relay/inbox", "relay/running", "relay/done", "relay/outbox", "docs"):
    os.makedirs(os.path.join(lab2, sub))
assert not ad.payload(lab2, now=now)["nodes"]["cod"].get("active")
open(os.path.join(lab2, "logs", "progress.jsonl"), "w", newline="\n").write(json.dumps({"event": "progress", "worker": "cod", "ts": now - 120}) + "\n")
pl = ad.payload(lab2, now=now)["nodes"]
assert pl["cod"]["active"] and not pl["opencode"].get("active"), pl["cod"]
open(os.path.join(lab2, "logs", "progress.jsonl"), "w", newline="\n").write(json.dumps({"event": "progress", "worker": "cod", "ts": now - 700}) + "\n")
assert not ad.payload(lab2, now=now)["nodes"]["cod"].get("active")
print("OK test_progress_beat")
