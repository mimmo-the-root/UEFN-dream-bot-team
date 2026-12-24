#!/usr/bin/env python3
"""Run one release end-to-end from its roadmap rows.

Usage:
  python tools/release_run.py <release> [--roadmap PATH] [--lab DIR] [--repo DIR]
      [--inbox DIR] [--dry-run] [--max-attempts 3]
      [--pm-cmd CMD] [--integrate-cmd CMD] [--gate-cmd CMD] [--task-status-cmd CMD]
      [--packages-dir DIR]

Reads the roadmap rows of <release>, writes one relay package per task with the
right worker, after: chain, ground rules and acceptance command, moves them to
the inbox, then loops: pm_routine --apply, integrate.py on each COMMITTED line,
gate.py, task_status Done --gate-pass, and stops with a digest (done, blocked,
needs owner). Idempotent: a second run creates no duplicate package.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

import machine_paths
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_MAX_ATTEMPTS = 3
GROUND_RULES = (
    "work ALONE, never ask the owner; if unclear pick the most reasonable reading "
    "and write one line 'DECISION: ...' in plan/FEEDBACK-FROM-COD.md. Kit code lives "
    "in the kit repo {kit}: never write in its main tree; make a worktree "
    "and branch: git worktree add \"{worktree}\" -b r1/pkg-{pkg} "
    "release/stable-1.124.59 (it already holds R12, R13 so far and the fixes). Never push, "
    "never publish, never bump the version, never delete (archive in _to_delete), LF endings, "
    "small pathspec commits, tests use temp dirs only; run python tests/run_all.py before the "
    "commit (baseline 217/217, it must not go down). Read docs/RELEASE-POLICY.md first: never "
    "commit to the stable branch, never edit a protected file unless this command names it. "
    "For the console restart use ONLY python Claude/hooks/console_restart.py; never compose "
    "Stop-Process or taskkill commands. Set the roadmap status with python "
    "Claude/hooks/task_status.py {task} \"In progress\" \"step\" --pct N while working; Done "
    "only with --gate-pass after the planner gate. ONE PACKAGE, at most 3 attempts; if it does "
    "not fit answer 'NOFIT: <reason> | SPLIT: <smaller packages>'. Proof of done = commit sha "
    "on r1/pkg-{pkg} AND the ACCEPTANCE below met with the real command output. After the package "
    "write one line COMMITTED pkg-{pkg} r1/pkg-{pkg} <sha> tests <passed>/<total> in "
    "plan/FEEDBACK-FROM-COD.md. The planner merges; you do no merge, tag or roadmap closing. "
    "Then the next command starts by itself."
)


def _debug(msg):
    if os.environ.get("DREAM_DEBUG") == "1":
        print(_msg("release_run.release_run") + str(msg), file=sys.stderr)


def kit_dir():
    p = os.environ.get("DREAM_KIT_DIR")
    source = "DREAM_KIT_DIR"
    if not p:
        source = "machine.json"
        registry = machine_paths.registry_path()
        try:
            with open(registry, encoding="utf-8") as f:
                cfg = json.load(f) or {}
            p = cfg.get("kit_dir") if "kit_dir" in cfg else None
        except Exception:
            p = None
    if p:
        if machine_paths.is_kit(p):
            return os.path.abspath(p)
        _debug("kit dir invalid from %s" % source)
        return ""
    if source == "machine.json":
        try:
            p = machine_paths.get_kit_dir()
        except Exception as e:
            _debug("kit dir not found: %s" % e)
            return ""
        if not machine_paths.is_kit(p):
            _debug("kit dir invalid from resolver")
            return ""
        return os.path.abspath(p)
    _debug("no kit dir configured")
    return ""


def ground_rules(pkg, task):
    kit = kit_dir()
    if not kit:
        return GROUND_RULES.format(pkg=pkg, task=task, kit="(kit repo not resolved on this machine)",
                                   worktree="(kit repo)/.par/pkg-" + pkg)
    return GROUND_RULES.format(pkg=pkg, task=task, kit=kit,
                               worktree=os.path.join(kit, ".par", "pkg-" + pkg))


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def parse_rows(text):
    rows = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or not re.match(r"^T-\d+$", cells[0]):
            continue
        tail = cells[-4:]
        rows.append({
            "id": cells[0],
            "feature": cells[1],
            "status": cells[2],
            "acceptance": " | ".join(cells[3:-4]).strip(),
            "priority": tail[0],
            "release": tail[1],
            "kind": tail[2],
            "source": tail[3],
            "line": line,
        })
    return rows


def status_name(status):
    return re.split(r"\s+-\s+", status, maxsplit=1)[0].strip().lower()


def release_rows(rows, release):
    want = str(release).strip().lower()
    return [r for r in rows if r["release"].strip().lower() == want]


def task_num(task_id):
    m = re.search(r"(\d+)", str(task_id))
    return int(m.group(1)) if m else 10 ** 9


def slug(text, limit=48):
    s = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    s = re.sub(r"-+", "-", s)
    return (s[:limit].rstrip("-") or "task")


def detect_worker(row):
    blob = " ".join([row.get("status", ""), row.get("feature", ""), row.get("source", "")]).lower()
    if "opencode" in blob or "executor opencode" in blob:
        return "opencode"
    return "cod"


def pkg_id_for(task_id, existing_ids=None):
    existing_ids = set(existing_ids or ())
    base = task_num(task_id)
    cand = base
    while cand in existing_ids:
        cand += 1000
    existing_ids.add(cand)
    return cand


def package_name(pkg_id, task_id, feature):
    return "%03d-%s-%s.md" % (pkg_id, task_id.lower(), slug(feature))


def find_existing_package(dirs, task_id):
    pat = re.compile(r"^(\d+)-%s(?:-|\.md$)" % re.escape(task_id.lower()), re.I)
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if pat.match(name):
                return os.path.join(d, name)
    return None


def planned_packages(rows):
    open_rows = [r for r in rows if status_name(r["status"]) != "done"]
    used_pkg_ids = set()
    pkgs = []
    prev = None
    for row in open_rows:
        pkg_id = pkg_id_for(row["id"], used_pkg_ids)
        name = package_name(pkg_id, row["id"], row["feature"])
        after = prev["pkg"] if prev else ""
        pkg = {
            "pkg": "pkg-%03d" % pkg_id,
            "pkg_id": pkg_id,
            "task": row["id"],
            "title": row["feature"],
            "worker": detect_worker(row),
            "after": after,
            "acceptance": row["acceptance"],
            "release": row["release"],
            "kind": row.get("kind") or "code",
            "file": name,
        }
        pkgs.append(pkg)
        prev = pkg
    return pkgs


def render_package(pkg):
    task = pkg["task"]
    pkg_num = "%03d" % pkg["pkg_id"]
    ground = ground_rules(pkg_num, task)
    do = "%s (%s): %s" % (task, pkg["release"], pkg["title"])
    fields = [
        ("id", pkg["pkg"]),
        ("title", "%s %s" % (task, pkg["title"])),
        ("risk", "low"),
        ("needs_owner", "no"),
        ("needs_mcp", "no"),
        ("worker", pkg["worker"]),
        ("parallel", "no" if pkg["after"] else "yes"),
        ("approved", "yes"),
        ("after", pkg["after"]),
        ("kind", pkg.get("kind") or "code"),
        ("do", do),
        ("ACCEPTANCE", pkg["acceptance"]),
        ("GROUND RULES", ground),
        ("report", "max 3 lines: branch, sha, tests passed/total, acceptance command output."),
    ]
    return "\n".join("%s: %s" % (k, v) for k, v in fields) + "\n"


def ensure_packages(rows, inbox, packages_dir=None, dry_run=False):
    """Create missing package files; return (created, existing, planned)."""
    dirs = [inbox, os.path.join(os.path.dirname(inbox), "running"), os.path.join(os.path.dirname(inbox), "done")]
    if packages_dir:
        dirs.insert(0, packages_dir)
    planned = planned_packages(rows)
    created, existing = [], []
    if not dry_run:
        os.makedirs(inbox, exist_ok=True)
        if packages_dir:
            os.makedirs(packages_dir, exist_ok=True)
    for pkg in planned:
        found = find_existing_package(dirs, pkg["task"])
        if found:
            pkg["path"] = found
            existing.append(pkg)
            continue
        path = os.path.join(packages_dir or inbox, pkg["file"])
        pkg["path"] = path
        created.append(pkg)
        if dry_run:
            continue
        write_text(path, render_package(pkg))
        if packages_dir and os.path.abspath(packages_dir) != os.path.abspath(inbox):
            dst = os.path.join(inbox, pkg["file"])
            if not os.path.exists(dst):
                write_text(dst, render_package(pkg))
    return created, existing, planned


def cmd_parts(cmd, **fmt):
    if isinstance(cmd, (list, tuple)):
        return [str(c).format(**fmt) for c in cmd]
    return shlex.split(str(cmd).format(**fmt), posix=(os.name != "nt"))


def run_cmd(cmd, cwd=None, timeout=1800):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return 1, str(e)


def last_committed_line(feedback_path, pkg_num):
    if not os.path.isfile(feedback_path):
        return ""
    pat = re.compile(r"^COMMITTED\s+pkg-%s\b.*$" % re.escape(str(pkg_num).lstrip("0").zfill(3)), re.I | re.M)
    # also accept pkg-4 / pkg-004
    text = read_text(feedback_path)
    lines = []
    for ln in text.splitlines():
        if re.search(r"\bCOMMITTED\s+pkg-0*%d\b" % int(pkg_num), ln, re.I):
            lines.append(ln.strip())
    return lines[-1] if lines else ""


def parse_committed(line):
    m = re.search(r"COMMITTED\s+(pkg-\d+)\s+(\S+)\s+([0-9a-f]{7,40})(?:\s+tests\s+(\d+)/(\d+))?", line, re.I)
    if not m:
        return None
    return {"pkg": m.group(1), "branch": m.group(2), "sha": m.group(3),
            "tests": "%s/%s" % (m.group(4), m.group(5)) if m.group(4) else ""}


def package_done(pkg, lab, feedback_path):
    # A COMMITTED line means worker produced a commit; the release loop still
    # must integrate/gate/task_status. Only gate-pass/result markers mean done.
    outbox = os.path.join(lab, "relay", "outbox")
    pat = re.compile(r"^%03d-.*\.result\.md$" % pkg["pkg_id"], re.I)
    if os.path.isdir(outbox):
        for n in sorted(os.listdir(outbox)):
            if pat.match(n):
                txt = read_text(os.path.join(outbox, n))
                if re.search(r"\bgate:\s*pass\b", txt, re.I):
                    return True, {"result": n}
    return False, None


def run_release(release, roadmap_path, lab, repo, inbox, packages_dir=None, dry_run=False,
                max_attempts=DEFAULT_MAX_ATTEMPTS, pm_cmd=None, integrate_cmd=None,
                gate_cmd=None, task_status_cmd=None, timeout=1800):
    rows = parse_rows(read_text(roadmap_path))
    rel = release_rows(rows, release)
    if not rel:
        return {"release": release, "created": [], "existing": [], "planned": [],
                "done": [], "blocked": [], "needs_owner": [], "error": "release not found"}
    created, existing, planned = ensure_packages(rel, inbox, packages_dir, dry_run=dry_run)
    feedback = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
    os.makedirs(os.path.dirname(feedback), exist_ok=True)
    if not os.path.exists(feedback):
        write_text(feedback, "")
    state = {}
    for pkg in planned:
        done, info = package_done(pkg, lab, feedback)
        state[pkg["pkg"]] = {"done": done, "attempts": 0, "blocked": False, "info": info or {}, "needs_owner": False}
        if detect_needs_owner(pkg):
            state[pkg["pkg"]]["needs_owner"] = True
        line = last_committed_line(feedback, pkg["pkg_id"])
        if line:
            state[pkg["pkg"]]["info"].update(parse_committed(line) or {"line": line})

    if dry_run:
        return digest(release, created, existing, planned, state)

    # loop: pm_routine --apply, integrate COMMITTED, gate, task_status Done --gate-pass
    pm = pm_cmd or [sys.executable, os.path.join(repo, "tools", "pm_routine.py"), lab, "--apply"]
    integrate = integrate_cmd or [sys.executable, os.path.join(repo, "tools", "integrate.py"), "--repo", repo, "--target", "release/stable-1.124.59", "--lab", lab, "--json"]
    gate = gate_cmd or [sys.executable, os.path.join(repo, "tools", "gate.py"), "check"]
    task_status = task_status_cmd or [sys.executable, os.path.join(lab, "Claude", "hooks", "task_status.py")]

    for _ in range(max(1, len(planned) * max_attempts + 2)):
        progressed = False
        run_cmd(cmd_parts(pm), cwd=repo, timeout=timeout)
        for pkg in planned:
            st = state[pkg["pkg"]]
            if st["done"] or st["blocked"] or st["needs_owner"]:
                continue
            line = last_committed_line(feedback, pkg["pkg_id"])
            if not line:
                st["attempts"] += 1
                if st["attempts"] >= max_attempts:
                    st["blocked"] = True
                    st["info"] = {"reason": "acceptance failed or no COMMITTED line after %d attempts" % max_attempts}
                continue
            info = parse_committed(line) or {"line": line}
            st["info"].update(info)
            if not st.get("integrated"):
                rc_i, out_i = run_cmd(cmd_parts(integrate), cwd=repo, timeout=timeout)
                st["info"]["integrate_rc"] = rc_i
                st["info"]["integrate_out"] = tail(out_i)
                if rc_i != 0:
                    st["attempts"] += 1
                    if st["attempts"] >= max_attempts:
                        st["blocked"] = True
                        st["info"]["reason"] = "integrate failed after %d attempts" % max_attempts
                    continue
                st["integrated"] = True
                progressed = True
            gate_ok, gate_out = run_gate(gate, pkg, repo, lab, timeout)
            st["info"]["gate_rc"] = 0 if gate_ok else 1
            st["info"]["gate_out"] = tail(gate_out)
            if not gate_ok:
                st["attempts"] += 1
                if st["attempts"] >= max_attempts:
                    st["blocked"] = True
                    st["info"]["reason"] = "gate/acceptance failed after %d attempts" % max_attempts
                continue
            rc_t, out_t = run_cmd(cmd_parts(task_status) + [pkg["task"], "Done", "release_run gate pass", "--gate-pass"], cwd=lab, timeout=120)
            st["info"]["task_status_rc"] = rc_t
            st["info"]["task_status_out"] = tail(out_t)
            if rc_t == 0:
                st["done"] = True
                progressed = True
            else:
                st["attempts"] += 1
                if st["attempts"] >= max_attempts:
                    st["blocked"] = True
                    st["info"]["reason"] = "task_status failed after %d attempts" % max_attempts
        if all(state[p["pkg"]]["done"] or state[p["pkg"]]["blocked"] or state[p["pkg"]]["needs_owner"] for p in planned):
            break
        if not progressed:
            # avoid tight loop when nothing moves
            pass
    return digest(release, created, existing, planned, state)


def detect_needs_owner(pkg):
    blob = (pkg.get("title", "") + " " + pkg.get("acceptance", "")).lower()
    return "[owner]" in blob or "needs_owner: yes" in blob


def tail(text, n=400):
    text = (text or "").strip()
    return text[-n:] if len(text) > n else text


def run_gate(gate_cmd, pkg, repo, lab, timeout):
    # gate.py check --plan ... --task ... --state ... --cwd ...
    # Build a minimal plan json for this task if gate.py contract mode is used.
    plan = {"items": [{"id": pkg["task"], "command": "", "acceptance": pkg.get("acceptance", ""), "status": "In progress",
                       "inputs": [], "outputs": []}]}
    fd, plan_path = tempfile.mkstemp(prefix="release-run-", suffix=".json")
    os.close(fd)
    state_path = plan_path + ".state.json"
    try:
        write_text(plan_path, json.dumps(plan))
        cmd = cmd_parts(gate_cmd)
        if cmd and os.path.basename(cmd[1] if len(cmd) > 1 and cmd[0].endswith("python") else cmd[0]).startswith("gate"):
            # tools/gate.py check --plan PLAN --task TASK --state STATE --cwd REPO
            base = cmd
            if "check" not in base:
                base = base + ["check"]
            base += ["--plan", plan_path, "--task", pkg["task"], "--state", state_path, "--cwd", repo]
            rc, out = run_cmd(base, cwd=repo, timeout=timeout)
            return rc == 0, out
        rc, out = run_cmd(cmd, cwd=repo, timeout=timeout)
        return rc == 0, out
    finally:
        for p in (plan_path, state_path):
            try:
                os.remove(p)
            except OSError:
                pass


def digest(release, created, existing, planned, state):
    done = [p for p in planned if state[p["pkg"]]["done"]]
    blocked = [p for p in planned if state[p["pkg"]]["blocked"]]
    needs_owner = [p for p in planned if state[p["pkg"]]["needs_owner"]]
    return {
        "release": release,
        "created": [p["file"] for p in created],
        "existing": [p["file"] for p in existing],
        "planned": [p["pkg"] for p in planned],
        "done": [{"pkg": p["pkg"], "task": p["task"], **state[p["pkg"]].get("info", {})} for p in done],
        "blocked": [{"pkg": p["pkg"], "task": p["task"], **state[p["pkg"]].get("info", {})} for p in blocked],
        "needs_owner": [{"pkg": p["pkg"], "task": p["task"]} for p in needs_owner],
    }


def render_digest(d):
    lines = [
        "release: %s" % d["release"],
        "created: %s" % (", ".join(d["created"]) or "none"),
        "existing: %s" % (", ".join(d["existing"]) or "none"),
        "done: %s" % (", ".join(x["pkg"] for x in d["done"]) or "none"),
        "blocked: %s" % (", ".join(x["pkg"] for x in d["blocked"]) or "none"),
        "needs_owner: %s" % (", ".join(x["pkg"] for x in d["needs_owner"]) or "none"),
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("release")
    ap.add_argument("--roadmap", default=os.path.join(ROOT, "docs", "ROADMAP.md"))
    ap.add_argument("--lab", default=os.environ.get("UEFN_LAB_ROOT") or os.path.join(ROOT, "Claude"))
    ap.add_argument("--repo", default=ROOT)
    ap.add_argument("--inbox", default=None)
    ap.add_argument("--packages-dir", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS)
    ap.add_argument("--pm-cmd", default=None)
    ap.add_argument("--integrate-cmd", default=None)
    ap.add_argument("--gate-cmd", default=None)
    ap.add_argument("--task-status-cmd", default=None)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    lab = os.path.abspath(args.lab)
    repo = os.path.abspath(args.repo)
    roadmap = os.path.abspath(args.roadmap)
    inbox = os.path.abspath(args.inbox) if args.inbox else os.path.join(lab, "relay", "inbox")
    packages_dir = os.path.abspath(args.packages_dir) if args.packages_dir else None
    pm_cmd = shlex.split(args.pm_cmd, posix=(os.name != "nt")) if args.pm_cmd else None
    integrate_cmd = shlex.split(args.integrate_cmd, posix=(os.name != "nt")) if args.integrate_cmd else None
    gate_cmd = shlex.split(args.gate_cmd, posix=(os.name != "nt")) if args.gate_cmd else None
    task_status_cmd = shlex.split(args.task_status_cmd, posix=(os.name != "nt")) if args.task_status_cmd else None

    d = run_release(args.release, roadmap, lab, repo, inbox, packages_dir, args.dry_run,
                    args.max_attempts, pm_cmd, integrate_cmd, gate_cmd, task_status_cmd, args.timeout)
    if args.json:
        print(json.dumps(d, indent=2, ensure_ascii=False))
    else:
        print(render_digest(d))
    if d.get("error"):
        return 2
    return 0 if not d["blocked"] else 1


if __name__ == "__main__":
    sys.exit(main())
