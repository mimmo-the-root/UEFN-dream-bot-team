"""pkg-302 / T-236: OpenCode wake supervision, worker-owned cursor and watchdog telemetry."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import architecture_data as A
import relay_lease as rl
import relay_plan as RP
import watchdog as W

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


def mklab():
    lab = os.path.join(tempfile.mkdtemp(), "Claude")
    for d in ("relay/inbox", "relay/running", "relay/outbox", "relay/done", "relay/lease", "logs", "plan/telemetry"):
        os.makedirs(os.path.join(lab, d))
    return lab


def pkg(lab, folder, name, worker="opencode", parallel="no"):
    with open(os.path.join(lab, "relay", folder, name), "w", newline="\n") as f:
        f.write("id: %s\nworker: %s\ntitle: t\ndo: do the thing\nrisk: low\napproved: yes\nparallel: %s\n" % (
            os.path.splitext(name)[0], worker, parallel))


def where(lab, name):
    return [d for d in ("inbox", "running", "done", "abandoned") if os.path.isfile(os.path.join(lab, "relay", d, name))]


def runner(directory):
    script = os.path.join(directory, "frozen_runner.py")
    brief = os.path.join(directory, "brief.txt")
    with open(script, "w", newline="\n") as f:
        f.write("import sys, time\nopen(%r, 'w', encoding='utf-8').write(' '.join(sys.argv[1:]))\n"
                "print('frozen output line', flush=True)\ntime.sleep(60)\n" % brief)
    return '"%s" "%s" {do}' % (sys.executable.replace("\\", "/"), script.replace("\\", "/")), brief


def stop(pid):
    if pid and W.pid_is_alive(pid):
        W.kill_owned_pid(pid)


def test_frozen_wake_is_replaced_once():
    lab = mklab()
    now = time.time()
    cmd, brief = runner(os.path.dirname(lab))
    pkg(lab, "inbox", "405-next.md", parallel="yes")
    pkg(lab, "running", "405-frozen.md", parallel="yes")
    rl.claim(lab, "405-frozen.md", "opencode", pid=os.getpid(), now=now)
    st = {}
    first = W.wake_opencode(lab, now, st, cmd, 0, False)
    old = W.oc_registry(lab, st).get("pid")
    check("frozen: first wake started a process", bool(old) and "woke opencode" in first, first)
    first_log = os.path.join(lab, "logs", "opencode-run.log")
    deadline = time.time() + 10
    while time.time() < deadline and not (os.path.isfile(first_log) and "frozen output line" in open(first_log, encoding="utf-8", errors="replace").read()):
        time.sleep(0.1)
    reg = W.oc_registry(lab, st)
    reg["cursor"]["moved_at"] = now - 1500
    W.save_oc_registry(lab, st, reg)
    second = W.wake_opencode(lab, now + 1500, st, cmd, 0, False)
    time.sleep(0.3)
    new = W.oc_registry(lab, st).get("pid")
    check("frozen: killed and replaced once", new != old and "replaced frozen wake" in second, second)
    check("frozen: old pid is gone", not W.pid_is_alive(old) if old else False, str(old))
    check("frozen: live pid is recorded", bool(new) and W.pid_is_alive(new), str(new))
    check("frozen: package requeued once", where(lab, "405-frozen.md") == ["inbox"], where(lab, "405-frozen.md"))
    deadline = time.time() + 5
    while time.time() < deadline and not (os.path.isfile(brief) and "frozen output line" in open(brief, encoding="utf-8").read()):
        time.sleep(0.1)
    brief_text = open(brief, encoding="utf-8", errors="replace").read() if os.path.isfile(brief) else ""
    check("frozen: fresh run got the 20-line brief", "frozen output line" in brief_text,
          "%s exists=%s len=%d head=%r" % (brief, os.path.isfile(brief), len(brief_text), brief_text[:80]))
    stop(new)


def test_two_failed_wakes_mark_worker_down():
    lab = mklab()
    now = time.time()
    st = {}
    pkg(lab, "inbox", "406-a.md")
    first = W.wake_failed(lab, st, now, "spawn: missing executable")
    states_first = W.read_worker_states(lab)
    second = W.wake_failed(lab, st, now + 10, "spawn: missing executable")
    states = W.read_worker_states(lab)
    problems = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md")
    check("down: first failure only retries", "retry allowed" in first and states_first.get("opencode") != "down", first)
    check("down: second failure marks opencode down", "opencode DOWN" in second and states.get("opencode") == "down", second)
    check("down: one generic alert line", os.path.isfile(problems) and len(open(problems, encoding="utf-8").read().splitlines()) == 1, problems)
    W.wake_failed(lab, st, now + 20, "spawn: missing executable")
    check("down: alert is not repeated", len(open(problems, encoding="utf-8").read().splitlines()) == 1)


def test_down_worker_gives_parallel_packages_to_cod():
    lab = mklab()
    relay = os.path.join(lab, "relay")
    pkg(lab, "inbox", "407-parallel.md", parallel="yes")
    pkg(lab, "inbox", "408-serial.md", parallel="no")
    plan = RP.plan(relay, os.path.dirname(lab), worker="cod", now=time.time())
    check("down: Cod does not take opencode packages while it is up", not plan["start"] and plan["other_workers"].get("opencode") == 2, str(plan))
    W.set_worker_state(lab, "opencode", "down")
    plan = RP.plan(relay, os.path.dirname(lab), worker="cod", now=time.time())
    check("down: Cod takes only the parallel package", plan["start"] == ["407-parallel.md"] and plan["other_workers"].get("opencode") == 1, str(plan))
    check("down: planner reports the down state", plan["opencode_down"] is True, str(plan))


def test_watchdog_samples_do_not_prove_opencode_alive():
    lab = mklab()
    now = int(time.time())
    iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
    rows = [{"event": "worker_heartbeat", "ts": iso(now - i * 10), "worker": "opencode", "cmd": "409", "source": "watchdog",
             "provider": "nvidia", "model": "minimax-m3.1", "tokens_in": 10, "tokens_out": 5, "last_msg_ts": 0}
            for i in range(22)]
    path = os.path.join(lab, "plan", "telemetry", "events.jsonl")
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(json.dumps(r) for r in rows))
    check("samples: 22 frozen watchdog rows are ignored for progress", A.opencode_last_progress(lab) == 0, str(A.opencode_last_progress(lab)))
    check("samples: 22 frozen watchdog rows are not a live model", not A.live_models(lab, now), str(A.live_models(lab, now)))
    rows[0]["source"] = "worker"
    rows[0]["tokens_in"] = 11
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(json.dumps(r) for r in rows))
    check("samples: a real worker heartbeat still counts", A.opencode_last_progress(lab) > 0, str(A.opencode_last_progress(lab)))


def test_worker_lease_cli_moves_cursor():
    lab = mklab()
    name = "410-cursor.md"
    pkg(lab, "running", name)
    rl.claim(lab, name, "opencode", pid=os.getpid(), now=time.time())
    cmd = [sys.executable, os.path.join(ROOT, "project-template", "Claude", "hooks", "relay_lease.py"),
           "beat", "--lab", lab, "--pkg", name, "--worker", "opencode", "--commit", "abc123"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    lease = rl.read_lease(lab, name)
    check("cursor: worker CLI exits 0", r.returncode == 0, r.stderr)
    check("cursor: worker CLI advances cursor and commit", lease.get("cursor", {}).get("calls") == 1 and lease["cursor"].get("commit") == "abc123", str(lease))


test_frozen_wake_is_replaced_once()
test_two_failed_wakes_mark_worker_down()
test_down_worker_gives_parallel_packages_to_cod()
test_watchdog_samples_do_not_prove_opencode_alive()
test_worker_lease_cli_moves_cursor()
print(("PASS " if not fails else "FAIL ") + "OpenCode wake supervision" + ("" if not fails else ": " + "; ".join(fails)))
sys.exit(1 if fails else 0)
