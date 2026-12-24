#!/usr/bin/env python3
"""pkg-389 / T-213: the watchdog asks the budget governor before it starts a paid run. Temp projects only; the real lab is never touched."""
import json, os, subprocess, sys, tempfile, time
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
wd = os.path.join(root, "tools", "watchdog.py")
ENV = dict(os.environ, KIT_GLOBAL_SETTINGS=os.path.join(tempfile.gettempdir(), "t213-no-global-kit-settings.json"))
PY = sys.executable.replace("\\", "/")


def mklab():
    lab = os.path.join(tempfile.mkdtemp(prefix="t213-"), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        os.makedirs(os.path.join(lab, d))
    open(os.path.join(lab, "relay", "inbox", "301-a.md"), "w").write("id: x\ntitle: t\ndo: job one\nrisk: low\n")
    return lab


def router_home(lab):
    return os.path.join(os.path.dirname(lab), "router")


def put(lab, name, data):
    if name == "budget.json":   # T-857: measured usage, as the router saves it
        path = os.path.join(router_home(lab), "plan-state.json")
        data = {"state": "available", "windows": [{"pct": data["weekly_used_pct"], "resets_at": None}],
                "source": "plan answer", "updated_at": time.time()}
    else:
        path = os.path.join(lab, "relay", "outbox", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f)


def run(lab, paid, free=None, extra=()):
    a = [sys.executable, wd, "--lab", lab, "--run-cmd", paid, "--oc-cmd", ""]
    if free is not None:
        a += ["--free-cmd", free]
    r = subprocess.run(a + list(extra), capture_output=True, text=True, timeout=30, env=dict(ENV, DREAM_ROUTER_HOME=router_home(lab)))
    assert r.returncode == 0, r.stderr
    return r.stdout


def waitfor(p, n=60):
    for _ in range(n):
        if os.path.exists(p):
            return True
        time.sleep(0.1)
    return False


def log(lab):
    return open(os.path.join(lab, "logs", "watchdog.log")).read()


def fake(marker, tag, out="ok"):
    return '%s -c "import sys;open(sys.argv[1],\'w\').write(sys.argv[2]);print(sys.argv[3])" %s %s "%s"' % (PY, marker.replace("\\", "/"), tag, out)


# 1. pct 10 -> paid start, unchanged
lab = mklab(); mp = os.path.join(lab, "paid.txt"); mf = os.path.join(lab, "free.txt")
put(lab, "budget.json", {"weekly_used_pct": 10})
run(lab, fake(mp, "PAID"), fake(mf, "FREE"))
assert waitfor(mp) and open(mp).read() == "PAID" and not os.path.exists(mf), "pct 10 must start the paid run"
assert "started 301-a" in log(lab) and "provider=" in log(lab), log(lab)

# 2. pct 98 -> free start with the reason in the log
lab = mklab(); mp = os.path.join(lab, "paid.txt"); mf = os.path.join(lab, "free.txt")
put(lab, "budget.json", {"weekly_used_pct": 98})
run(lab, fake(mp, "PAID"), fake(mf, "FREE"))
assert waitfor(mf) and open(mf).read() == "FREE", "pct 98 must start the free run"
time.sleep(0.3)
assert not os.path.exists(mp), "paid run must not start at 98%"
lg = log(lab)
assert "block_pct" in lg and "free" in lg and "used_pct=98" in lg and "weekly" not in lg, lg

# 3. no free route configured at 98% -> held, package stays in inbox
lab = mklab(); mp = os.path.join(lab, "paid.txt")
put(lab, "budget.json", {"weekly_used_pct": 98})
run(lab, fake(mp, "PAID"), "")
time.sleep(0.4)
assert not os.path.exists(mp) and os.path.exists(os.path.join(lab, "relay", "inbox", "301-a.md")), "must hold"
assert "held" in log(lab) and "block_pct" in log(lab), log(lab)

# 3b. T-804: explicit --run-cmd/--free-cmd and NO worker program on PATH: the held reason stays the budget one, never "cod: not installed"
lab = mklab(); mp = os.path.join(lab, "paid.txt")
put(lab, "budget.json", {"weekly_used_pct": 98})
bare = os.path.join(tempfile.mkdtemp(prefix="t804-bare-"), "empty")
os.makedirs(bare)
env_bare = dict(ENV, DREAM_ROUTER_HOME=router_home(lab), PATH=bare, USERPROFILE=bare, HOME=bare)   # no claude, no opencode: not on PATH, not in the home install folders
env_bare.pop("CLAUDE_CODE_EXECPATH", None)
r = subprocess.run([sys.executable, wd, "--lab", lab, "--run-cmd", fake(mp, "PAID"), "--free-cmd", "", "--oc-cmd", ""],
                   capture_output=True, text=True, timeout=30, env=env_bare)
assert r.returncode == 0, r.stderr
time.sleep(0.4)
assert not os.path.exists(mp) and os.path.exists(os.path.join(lab, "relay", "inbox", "301-a.md")), "must hold"
assert "held" in log(lab) and "block_pct" in log(lab), "the real budget reason must show: " + log(lab)
held_lines = [l for l in log(lab).splitlines() if "| held 301-a" in l]
assert held_lines and all("not installed" not in l and "cod:" not in l.split("|")[2] for l in held_lines), "the held line must give the budget reason: " + log(lab)

# 4. limit hit, resets_at in the future -> held; after resets_at -> started once
lab = mklab(); mp = os.path.join(lab, "paid.txt")
put(lab, "LIMIT.json", {"state": "hit", "kind": "limit", "hit_at": time.time(), "resets_at": time.time() + 3600})
run(lab, fake(mp, "PAID"), "")
time.sleep(0.4)
assert not os.path.exists(mp) and "held" in log(lab) and "limit" in log(lab), log(lab)
put(lab, "LIMIT.json", {"state": "hit", "kind": "limit", "hit_at": time.time() - 7200, "resets_at": time.time() - 5})
run(lab, fake(mp, "PAID"), "")
assert waitfor(mp) and open(mp).read() == "PAID", "must restart after the reset"
assert log(lab).count("started 301-a") == 1, log(lab)

# 5. a Cod run whose output holds a limit message -> LIMIT.json written (temp lab only)
lab = mklab(); mp = os.path.join(lab, "paid.txt")
run(lab, fake(mp, "PAID", "Claude usage limit reached. Your limit will reset at 9pm"))
assert waitfor(mp); time.sleep(1.0)
run(lab, fake(mp, "PAID"))  # next cycle scans the run log
lp = os.path.join(lab, "relay", "outbox", "LIMIT.json")
assert os.path.isfile(lp), "LIMIT.json not written; log: " + log(lab)
d = json.load(open(lp))
assert d["state"] == "hit" and d["kind"] == "limit" and d["hit_at"] and d["resets_at"] > time.time(), d
# and the next start is held by it
os.remove(mp) if os.path.exists(mp) else None
open(os.path.join(lab, "relay", "inbox", "302-b.md"), "w").write("id: y\ntitle: t\ndo: two\nrisk: low\n")
for f in os.listdir(os.path.join(lab, "relay", "running")):
    os.remove(os.path.join(lab, "relay", "running", f))
st = os.path.join(lab, "logs", "watchdog-state.json")
s = json.load(open(st)); s["last_start"] = 0; json.dump(s, open(st, "w"))
run(lab, fake(mp, "PAID"), "")
time.sleep(0.4)
assert not os.path.exists(mp), "run must be held after a limit message"
print("test_watchdog_governor: all ok")
