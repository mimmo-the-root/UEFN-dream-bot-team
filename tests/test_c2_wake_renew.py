"""C2/T-287: OpenCode wake freshness comes from the lease cursor, not the heartbeat file."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import relay_lease as rl
import watchdog as W

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


def load_cod_activity():
    spec = importlib.util.spec_from_file_location("cod_activity_c2", os.path.join(HOOKS, "cod_activity.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "relay/lease", "logs", "plan/telemetry"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, worker="opencode", parallel="yes"):
    path = os.path.join(lab, "relay", folder, name)
    with open(path, "w", newline="\n") as f:
        f.write("id: %s\nworker: %s\ntitle: t\ndo: do the thing\nrisk: low\napproved: yes\nparallel: %s\n" % (
            os.path.splitext(name)[0], worker, parallel))
    return path


def heartbeat(lab, age_min=0):
    path = os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")
    with open(path, "w", newline="\n") as f:
        f.write("state: working\nlast_poll: fresh or old\n")
    old = time.time() - age_min * 60
    os.utime(path, (old, old))


def runner(directory):
    script = os.path.join(directory, "frozen_runner.py")
    brief = os.path.join(directory, "brief.txt")
    with open(script, "w", newline="\n") as f:
        f.write("import sys, time\nopen(%r, 'w', encoding='utf-8').write(' '.join(sys.argv[1:]))\n"
                "print('frozen output line', flush=True)\ntime.sleep(60)\n" % brief)
    return '"%s" "%s" {do}' % (sys.executable.replace("\\", "/"), script.replace("\\", "/")), brief


def wait_for_text(path, text, seconds=30):
    """The runner is a new process: on a busy Windows PC it can take seconds to start and write."""
    end = time.time() + seconds
    while time.time() < end:
        try:
            with open(path, encoding="utf-8") as f:
                if text in f.read():
                    return True
        except OSError:
            pass
        time.sleep(0.1)
    return False


def stop(pid):
    if pid and W.pid_is_alive(pid):
        W.kill_owned_pid(pid)


def test_activity_renews_wake_for_opencode_only():
    CA = load_cod_activity()
    lab = mklab()
    now = time.time()
    pkg(lab, "running", "501-c2.md", worker="opencode")
    rl.claim(lab, "oc-wake", "opencode", pid=os.getpid(), now=now)
    old = {k: os.environ.pop(k, None) for k in ("UEFN_PACKAGE_ID", "UEFN_WORKER", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID")}
    try:
        os.environ["UEFN_PACKAGE_ID"] = "501-c2"
        os.environ["UEFN_WORKER"] = "opencode"
        row = CA.build_row({"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_response": {}}, lab, now=now)
        check("activity row carries worker", row.get("worker") == "opencode", str(row))
        CA.renew_leases(lab, row)
        lease = rl.read_lease(lab, "oc-wake")
        check("opencode activity moves the wake cursor", lease.get("cursor", {}).get("calls") == 1, str(lease))
        os.environ["UEFN_WORKER"] = "cod"
        row = CA.build_row({"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_response": {}}, lab, now=now)
        CA.renew_leases(lab, row)
        lease = rl.read_lease(lab, "oc-wake")
        check("cod activity does not move the wake cursor", lease.get("cursor", {}).get("calls") == 1, str(lease))
        check("cod activity row says cod", row.get("worker") == "cod", str(row))
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_cursor_freshness_ignores_heartbeat():
    lab = mklab()
    now = time.time()
    heartbeat(lab, age_min=45)
    rl.claim(lab, "oc-wake", "opencode", pid=os.getpid(), now=now)
    check("fresh cursor is fresh", rl.oc_wake_fresh(lab, now)[0] is True, str(rl.oc_wake_fresh(lab, now)))
    check("frozen cursor is frozen even with a fresh heartbeat",
          rl.oc_wake_fresh(lab, now + 25 * 60)[0] is False, str(rl.oc_wake_fresh(lab, now + 25 * 60)))


def test_moving_cursor_survives_25_minutes():
    lab = mklab()
    now = time.time()
    cmd, _ = runner(os.path.dirname(lab))
    pkg(lab, "inbox", "502-next.md")
    heartbeat(lab, age_min=45)
    st = {}
    first = W.wake_opencode(lab, now, st, cmd, 0, False)
    pid = W.oc_registry(lab, st).get("pid")
    check("first wake started", bool(pid) and "woke opencode" in first, first)
    reg = W.oc_registry(lab, st)
    reg["cursor"]["moved_at"] = now + 25 * 60 - 30
    W.save_oc_registry(lab, st, reg)
    st["oc_last_start"] = now - 25 * 60
    time.sleep(0.2)
    again = W.wake_opencode(lab, now + 25 * 60, st, cmd, 0, False)
    check("moving cursor survives 25 min with a stale heartbeat", again == "", again)
    check("same pid kept", W.oc_registry(lab, st).get("pid") == pid, str(W.oc_registry(lab, st)))
    stop(pid)


def test_frozen_cursor_replaces_once_despite_fresh_heartbeat():
    lab = mklab()
    now = time.time()
    cmd, brief = runner(os.path.dirname(lab))
    pkg(lab, "inbox", "503-next.md")
    pkg(lab, "running", "503-frozen.md")
    old_proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    old = old_proc.pid
    rl.claim(lab, "503-frozen.md", "opencode", pid=old, now=now - 25 * 60)
    rl.claim(lab, "oc-wake", "opencode", pid=old, now=now - 25 * 60)
    log_path = os.path.join(lab, "logs", "opencode-run.log")
    with open(log_path, "w", newline="\n") as f:
        f.write("frozen output line\n")
    reg = rl.read_lease(lab, "oc-wake")
    reg["log"] = log_path
    rl._write_json(rl.lease_path(lab, "oc-wake"), reg)
    heartbeat(lab, age_min=0)
    st = {}
    time.sleep(0.2)
    second = W.wake_opencode(lab, now, st, cmd, 0, False)
    new = W.oc_registry(lab, st).get("pid")
    check("frozen cursor replaces once even with a fresh heartbeat",
          new != old and "replaced frozen wake" in second, second)
    check("frozen run got the brief", wait_for_text(brief, "frozen output line"))
    stop(old)
    stop(new)


test_activity_renews_wake_for_opencode_only()
test_cursor_freshness_ignores_heartbeat()
test_moving_cursor_survives_25_minutes()
test_frozen_cursor_replaces_once_despite_fresh_heartbeat()
print(("PASS " if not fails else "FAIL ") + "C2 wake lease renewal" + ("" if not fails else ": " + "; ".join(fails)))
sys.exit(1 if fails else 0)
