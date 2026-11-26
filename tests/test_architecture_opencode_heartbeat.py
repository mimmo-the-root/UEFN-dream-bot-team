"""T-253: the Architecture OpenCode node reads the real heartbeat file (working / idle / stale minutes)."""
import os, re, sys, tempfile, time
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import architecture_data as a
bad = []
now = int(time.time())
stamp = lambda t=now: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
REAL = os.environ.get("UEFN_REAL_OPENCODE_HEARTBEAT") or os.path.join(
    "C:\\UEFN_Progetti", "root_ai_lab", "Content", "Claude", "relay", "outbox", "HEARTBEAT-opencode.md")
FIELDS = ("state:", "mcp:", "last_poll:", "current:", "last_result:", "active:", "planned_start:", "next_poll_in:")
REAL_STATE = "state: running 450, 451, 452, 453"
REAL_FORMAT = "\n".join((REAL_STATE, "mcp: not needed", "last_poll: " + stamp(),
                         "current: 450, 451, 452, 453", "last_result: starting 450-453 on r1/pkg-NNN worktrees from a2cfb22",
                         "active: 450-t-252 (T2), 451-t-253 (T1)", "planned_start: 450, 451, 452, 453", "next_poll_in: 30")) + "\n"
try:
    real_text = open(REAL, encoding="utf-8-sig").read()
    source = "real heartbeat file"
    real_text = re.sub(r"(?m)^last_poll:.*$", "last_poll: " + stamp(), real_text)
except OSError:
    real_text = REAL_FORMAT
    source = "captured heartbeat format"

if not hasattr(a, "opencode_heartbeat"):
    print("FAIL Architecture OpenCode heartbeat: parser missing")
    sys.exit(1)


def lab(text=None, age=0):
    d = tempfile.mkdtemp()
    for sub in ("relay/outbox", "logs", "docs", "plan/telemetry"):
        os.makedirs(os.path.join(d, *sub.split("/")))
    if text is not None:
        p = os.path.join(d, "relay", "outbox", "HEARTBEAT-opencode.md")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.utime(p, (now - age, now - age))
    return d


def check(ok, msg):
    if not ok:
        bad.append(msg)


for key in FIELDS:
    check(key in real_text, "real heartbeat field missing: " + key)
d = lab(real_text)
h = a.opencode_heartbeat(d, now)
n = a.payload(d, now=now)["nodes"]["opencode"]
want_working = "running" in real_text.splitlines()[0] or "working" in real_text.splitlines()[0]
check(h.get("state") in ("running", "working", "idle"), "real state not parsed: %r" % h)
check(str(h.get("badge")).startswith("working" if want_working else "idle"), "real badge: %r (source %s)" % (h.get("badge"), source))
check(str(n.get("badge")).startswith("working" if want_working else "idle"), "real node badge: %r" % n.get("badge"))
check(bool(n.get("active")) == want_working, "real node active: %r" % n.get("active"))

d = lab(REAL_FORMAT)   # the exact real state value, independent of the live file
h = a.opencode_heartbeat(d, now)
check(h.get("ids") == "450, 451, 452, 453" and str(h.get("badge")).startswith("working 450, 451, 452, 453"), "real state with ids: %r" % h)
check(a.payload(d, now=now)["nodes"]["opencode"].get("active") is True, "real state with ids must light the node")

d = lab("state: working\nlast_poll: %s\ncurrent: 451\nmcp: not needed\n" % stamp())
h = a.opencode_heartbeat(d, now)
check(h.get("state") == "working" and h.get("ids") == "451" and h.get("badge") == "working 451", "fake working: %r" % h)
check(a.payload(d, now=now)["nodes"]["opencode"].get("active") is True, "fake working must light the node")

d = lab("state: idle\nlast_poll: %s\ncurrent: none\n" % stamp())
h = a.opencode_heartbeat(d, now)
check(h.get("badge") == "idle", "fake idle: %r" % h)
check(a.payload(d, now=now)["nodes"]["opencode"].get("active") is False, "fake idle must not light the node")

d = lab("state: running 999\nlast_poll: %s\ncurrent: 999\n" % stamp(now - 25 * 60), age=25 * 60)
h = a.opencode_heartbeat(d, now)
check(h.get("badge") == "stale 25 min", "fake stale: %r" % h)
check(a.payload(d, now=now)["nodes"]["opencode"].get("active") is False, "fake stale must not light the node")

d = lab()
check(a.opencode_heartbeat(d, now) == {}, "no heartbeat: %r" % a.opencode_heartbeat(d, now))
check(a.payload(d, now=now)["nodes"]["opencode"].get("badge", "") == "", "no heartbeat must leave the badge empty")

print(("PASS " if not bad else "FAIL ") + "Architecture reads the OpenCode heartbeat (" + source + ")" + ("" if not bad else ": " + "; ".join(bad)))
sys.exit(1 if bad else 0)
