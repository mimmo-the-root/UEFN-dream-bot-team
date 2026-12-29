#!/usr/bin/env python3
"""relay_claim.py - the worker's mechanical claim of a relay package (pkg-686 / T-715). Stdlib only.

The page counts a package as running only when it sits in relay/running WITH a live lease. Before this script that depended on the
model remembering to do it. Now /relay calls these four steps and refuses to work on a package that was not claimed:

  python Claude/hooks/relay_claim.py claim  PKG [--worker cod]      inbox -> running, lease, HEARTBEAT, task In progress 10%
  python Claude/hooks/relay_claim.py step   PKG PCT "short note"    renew the lease, task_status --pct, HEARTBEAT
  python Claude/hooks/relay_claim.py finish PKG done|blocked ["reason"]   task Done / Blocked, package -> done/, lease closed
  python Claude/hooks/relay_claim.py check  PKG                     exit 0 only when PKG is in running/ with a live lease

PKG is a file name or just its number (686). The roadmap task comes from the name (NNN-t-715-...  ->  T-715); a package without
t-NNN in its name has no roadmap row and only the lease and HEARTBEAT move. `--lab DIR` points at the project's Claude/ folder
(default: the folder above this script). `done` asserts the worker's own gates passed (task_status needs --gate-pass for Done)."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import relay_lease as rl  # noqa: E402


def _dirs(lab):
    r = os.path.join(lab, "relay")
    return {k: os.path.join(r, k) for k in ("inbox", "running", "done", "outbox")}


def find(lab, folder, pkg):
    """Package file name in relay/<folder> whose number matches PKG (a name or a number); '' when absent."""
    d = _dirs(lab)[folder]
    key = rl.pkg_key(pkg)
    try:
        for n in sorted(os.listdir(d)):
            if n.endswith(".md") and rl.pkg_key(n) == key:
                return n
    except OSError:
        pass
    return ""


def task_id(name):
    m = re.search(r"(?:^|-)t-(\d+)", os.path.basename(name), re.I)
    return "T-%s" % m.group(1) if m else ""


def _task_status(lab, tid, status, note, pct=None, gate=False):
    """Flip the roadmap row with task_status.py (the one deterministic writer). Never raises: a missing row must not stop the worker."""
    if not tid:
        return "no task"
    script = os.path.join(lab, "hooks", "task_status.py")
    if not os.path.isfile(script):
        script = os.path.join(HERE, "task_status.py")
    cmd = [sys.executable, script, tid, status, note]
    if pct is not None:
        cmd += ["--pct", str(pct)]
    if gate:
        cmd.append("--gate-pass")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=360 if status == "Done" else 60)   # Done also gives the version (T-1050)
        lines =(r.stdout or r.stderr or "").strip().splitlines()
        return lines[-1] if lines else "ok"
    except (OSError, subprocess.SubprocessError) as e:
        return "task_status failed: %s" % e


def heartbeat(lab, state, current, last_result="", mcp="not needed", poll_in=30, now=None):
    now = time.time() if now is None else now
    out = _dirs(lab)["outbox"]
    os.makedirs(out, exist_ok=True)
    body = ("state: %s\nmcp: %s\nlast_poll: %s\ncurrent: %s\nlast_result: %s\nnext_poll_in: %d\n"
            % (state, mcp, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)), current or "none", last_result or "none", poll_in))
    with open(os.path.join(out, "HEARTBEAT.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(body)


def claim(lab, pkg, worker="cod", now=None):
    d = _dirs(lab)
    os.makedirs(d["running"], exist_ok=True)
    name = find(lab, "running", pkg)
    if not name:
        name = find(lab, "inbox", pkg)
        if not name:
            return None, "package %s is not in inbox/ or running/" % pkg
        closed = rl.close_if_done(lab, name, now)   # T-839: never redo finished work
        if closed:
            return None, closed
        shutil.move(os.path.join(d["inbox"], name), os.path.join(d["running"], name))
    lease = rl.claim(lab, name, worker, pid=rl.session_pid(), now=now)   # never this short-lived script
    lease["state"] = "running"
    rl._write_json(rl.lease_path(lab, name), lease)
    stem = os.path.splitext(name)[0]
    heartbeat(lab, "running %s" % rl.pkg_key(name), stem, "%s claimed" % rl.pkg_key(name), now=now)
    note = _task_status(lab, task_id(name), "In progress", "claimed by %s" % worker, 10)
    return name, note


def step(lab, pkg, pct, note, worker="cod", now=None):
    name = find(lab, "running", pkg)
    if not name:
        return None, "REFUSED: package %s is not claimed (not in running/)" % pkg
    rl.renew(lab, name, worker, now=now)
    heartbeat(lab, "running %s" % rl.pkg_key(name), os.path.splitext(name)[0], "%s %s%% %s" % (rl.pkg_key(name), pct, note), now=now)
    return name, _task_status(lab, task_id(name), "In progress", note, pct)


def finish(lab, pkg, outcome, reason="", worker="cod", now=None):
    now = time.time() if now is None else now
    d = _dirs(lab)
    name = find(lab, "running", pkg)
    if not name:
        return None, "REFUSED: package %s is not claimed (not in running/)" % pkg
    ok = outcome == "done"
    if ok and not rl.has_check_block(rl.result_file(lab, name)):   # T-818
        return None, "REFUSED: %s has no result with a Check: <command> line and its output; write it, or finish blocked and say what blocks" % name
    note = _task_status(lab, task_id(name), "Done" if ok else "Blocked", reason or ("finished by %s" % worker), 100 if ok else None, gate=ok)
    if ok:
        os.makedirs(d["done"], exist_ok=True)
        shutil.move(os.path.join(d["running"], name), os.path.join(d["done"], name))
    lease = rl.read_lease(lab, name)
    if lease and not ok:   # T-851: the other tasks of the package go back; its own row says Blocked
        rl.restore_rows(lab, name, lease)
    if lease:
        lease["state"] = "done" if ok else "blocked"
        rl._write_json(rl.lease_path(lab, name), lease)
    heartbeat(lab, "idle" if ok else "blocked (%s)" % (reason or "see result"), "", "%s %s %s" % (rl.pkg_key(name), "ok" if ok else "blocked", reason), now=now)
    return name, note


def check(lab, pkg, now=None):
    now = time.time() if now is None else now
    name = find(lab, "running", pkg)
    if not name:
        return False, "package %s is not in running/: claim it first" % pkg
    if not rl.is_alive(rl.read_lease(lab, name), now):
        return False, "package %s has no live lease: claim it first" % pkg
    return True, "claimed"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("claim", "step", "finish", "check"))
    ap.add_argument("args", nargs="*")
    ap.add_argument("--lab", default=os.path.abspath(os.path.join(HERE, "..")))
    ap.add_argument("--worker", default="cod")
    a = ap.parse_args(argv)
    lab, p = a.lab, a.args
    nested = os.path.join(lab, "Claude")   # T-1052: the project folder means its Claude/ folder
    if os.path.basename(os.path.normpath(lab)).lower() != "claude" and os.path.isdir(nested):
        lab = nested
    if not p:
        print("usage: relay_claim.py claim|step|finish|check PKG ...")
        return 2
    if a.cmd == "claim":
        name, msg = claim(lab, p[0], a.worker)
    elif a.cmd == "step":
        if len(p) < 3 or not p[1].isdigit():
            print("usage: relay_claim.py step PKG PCT \"note\"")
            return 2
        name, msg = step(lab, p[0], int(p[1]), p[2], a.worker)
    elif a.cmd == "finish":
        if len(p) < 2 or p[1] not in ("done", "blocked"):
            print("usage: relay_claim.py finish PKG done|blocked [\"reason\"]")
            return 2
        name, msg = finish(lab, p[0], p[1], p[2] if len(p) > 2 else "", a.worker)
    else:
        ok, msg = check(lab, p[0])
        print(msg)
        return 0 if ok else 1
    print("%s: %s" % (name or "none", msg))
    return 0 if name else 1


if __name__ == "__main__":
    sys.exit(main())
