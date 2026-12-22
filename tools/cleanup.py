#!/usr/bin/env python3
"""Safe cleanup after integration: merged package branches, their worktrees and old temp folders.

Usage: python tools/cleanup.py --repo REPO --target release/x [--lab LAB] [--tmp-hours 24] [--apply] [--json]
       python tools/cleanup.py --self-clean --lab LAB/Claude [--repo REPO] [--apply] [--json]   (T-848: archives; T-862: old archives expire)

Without --apply it only reports. With --apply it removes, and only these:
  - a worktree under REPO/.par whose branch is already contained in the target (or that has no branch), has no local change
    and is older than 12 hours (a fresh package worktree sits at the release tip and looks "merged": it is kept). With --lab it is
    also kept while its package number is in LAB/relay/running or inbox, or has no result file in LAB/relay/outbox yet
  - a local branch r1/* or r2/* already contained in the target and not checked out in any worktree (git branch -d, never -D)
  - temp folders integrate-* and test-integrate-* in the system temp dir older than --tmp-hours
Never touches: unmerged branches, dirty worktrees, tags, the target, remote refs, files inside the repo. Never pushes.
A branch whose code was brought in by cherry-pick is not contained in the target: it is kept and listed as 'kept'.
Exit 0 always unless usage is wrong (2). One summary line goes to LAB/logs/cleanup.log when --lab is given.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

PREFIXES = ("r1/", "r2/")
TMP_PREFIXES = ("integrate-", "test-integrate-")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def out(repo, *args):
    p = git(repo, *args)
    return p.stdout.strip() if p.returncode == 0 else ""


def worktrees(repo):
    res, cur = [], {}
    for ln in out(repo, "worktree", "list", "--porcelain").splitlines() + [""]:
        if not ln:
            if cur:
                res.append((cur.get("worktree"), cur.get("branch", "").replace("refs/heads/", "") or None))
            cur = {}
        elif " " in ln:
            k, v = ln.split(" ", 1)
            cur[k] = v
    return res


def force_remove(path):
    """rmtree that also removes read-only files (git objects on Windows); True when the folder is gone."""
    def onerr(func, p, exc):
        try:
            os.chmod(p, 0o700)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=onerr)
    return not os.path.exists(path)


def merged(repo, target, branch):
    return git(repo, "merge-base", "--is-ancestor", branch, target).returncode == 0


WT_MIN_HOURS = 12


def pkg_number(branch, folder):
    m = re.search(r"pkg-(\d+)", branch or "") or re.match(r"(\d+)", folder or "")
    return m.group(1) if m else None


def relay_has(lab, sub, num, result=False):
    d = os.path.join(lab, "relay", sub)
    try:
        names = os.listdir(d)
    except OSError:
        return False
    return any(re.match(r"0*%s(?!\d)" % num, n) and (not result or n.endswith(".result.md")) for n in names)


def keep_reason(lab, branch, path, now):
    """Why a worktree must stay although its branch is merged and clean; None when it may go."""
    try:
        born = os.path.getmtime(os.path.join(path, ".git"))
    except OSError:
        born = now
    if now - born < WT_MIN_HOURS * 3600:
        return "younger than %d hours" % WT_MIN_HOURS
    num = pkg_number(branch, os.path.basename(path))
    if lab and num:
        if relay_has(lab, "running", num) or relay_has(lab, "inbox", num):
            return "package %s still running or queued" % num
        if not relay_has(lab, "outbox", num, result=True):
            return "package %s has no result yet" % num
    return None


def run(repo, target, apply, tmp_hours, now=None, lab=None, branches=True):
    now = now or time.time()
    res = {"worktrees": [], "branches": [], "kept": [], "tmp": []}
    par = os.path.realpath(os.path.join(repo, ".par"))
    held = set()
    for path, br in worktrees(repo):
        if not path:
            continue
        rp = os.path.realpath(path)
        if os.path.dirname(rp) != par:
            if br:
                held.add(br)
            continue
        dirty = bool(out(path, "status", "--porcelain", "--untracked-files=no").strip())
        if br and not merged(repo, target, br):
            held.add(br)
            res["kept"].append("%s (worktree %s: not merged)" % (br, os.path.basename(rp)))
            continue
        if dirty:
            if br:
                held.add(br)
            res["kept"].append("%s (worktree %s: local changes)" % (br or "-", os.path.basename(rp)))
            continue
        why = keep_reason(lab, br, path, now)
        if why:
            if br:
                held.add(br)
            res["kept"].append("%s (worktree %s: %s)" % (br or "-", os.path.basename(rp), why))
            continue
        res["worktrees"].append(os.path.basename(rp))
        if apply and git(repo, "worktree", "remove", path).returncode != 0:
            res["kept"].append("worktree %s (git refused)" % os.path.basename(rp))
            res["worktrees"].pop()
    if apply:
        git(repo, "worktree", "prune")
    names = out(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/").splitlines() if branches else []
    for b in sorted(names):
        if b == target or not b.startswith(PREFIXES) or b in held:
            continue
        if not merged(repo, target, b):
            if not any(b in k for k in res["kept"]):
                res["kept"].append("%s (not merged)" % b)
            continue
        if apply and git(repo, "branch", "-d", b).returncode != 0:
            res["kept"].append("%s (git refused)" % b)
            continue
        res["branches"].append(b)
    tmp = os.path.realpath(tempfile.gettempdir())
    try:
        entries = os.listdir(tmp)
    except OSError:
        entries = []
    for name in entries:
        if not name.startswith(TMP_PREFIXES):
            continue
        p = os.path.join(tmp, name)
        try:
            old = now - os.path.getmtime(p) > tmp_hours * 3600
        except OSError:
            continue
        if old and os.path.isdir(p):
            if apply and not force_remove(p):
                res["kept"].append("%s (temp folder in use or locked)" % name)
                continue
            res["tmp"].append(name)
    return res


# ---------------------------------------------------------------- self-clean (T-848)
EVERY_HOURS = 24
LIVE_PID_HOURS = 24      # a pid can be reused after a restart: a live pid with a cursor this old is not a worker
ROW_FRESH_S = 3600       # a row somebody set In progress within the hour is being worked on
ARCHIVE_DAYS = 30        # T-862: default of pipeline.archive_retention_days (0 = keep forever)
MANIFEST = "manifest.json"
LOCK_DIRS = ("", "docs", "logs", "relay")
VERSION_RE = re.compile(r"(?<![\d.])v?(\d+\.\d+\.\d+)(?![\d.])")


def _relay_lease():
    top = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for d in (os.path.join(top, "project-template", "Claude", "hooks"),   # the kit repo
              os.path.join(top, "Claude", "hooks"), os.path.join(top, "hooks")):   # an installed kit or a project
        try:   # a lab can hold an old kit copy: take only one that has the lock helper
            with open(os.path.join(d, "relay_lease.py"), encoding="utf-8", errors="replace") as f:
                new_enough = "def retire_dead_lock" in f.read()
        except OSError:
            new_enough = False
        if new_enough:
            if d not in sys.path:
                sys.path.insert(0, d)
            break
    import relay_lease
    return relay_lease


def _md(folder):
    try:
        return sorted(n for n in os.listdir(folder) if n.endswith(".md") and n[:1].isdigit())
    except OSError:
        return []


def _live(rl, lease, now):
    """A worker is really on this lease: the cursor moved within its limit, or its process runs and moved today."""
    if not lease or lease.get("state") not in ("claimed", "running"):
        return False
    if rl.is_alive(lease, now):
        return True
    moved = float((lease.get("cursor") or {}).get("moved_at", 0) or 0)
    return rl.pid_alive(lease.get("pid")) and now - moved < LIVE_PID_HOURS * 3600


def _move(src, dst, apply):
    """Move, never overwrite, never delete."""
    if not apply:
        return True
    n, target = 1, dst
    while os.path.exists(target):
        target = "%s.%d" % (dst, n)
        n += 1
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.replace(src, target)
        return True
    except OSError:
        return False


def _clean_packages(rl, lab, arch, apply, now, res):
    """inbox/running packages whose every task is Done (-> done/) or Out of scope (-> the archive)."""
    relay, cells = os.path.join(lab, "relay"), rl.task_cells(lab)
    for folder in ("inbox", "running"):
        for n in _md(os.path.join(relay, folder)):
            path = os.path.join(relay, folder, n)
            tids = rl.tasks_in(path, n)
            if not rl.task_closed(cells, tids):
                continue
            if folder == "running" and _live(rl, rl.read_lease(lab, n), now):
                continue
            done = all(cells[t].lower().startswith("done") for t in tids)
            dst = os.path.join(relay, "done", n) if done else os.path.join(arch, folder, n)
            if _move(path, dst, apply):
                res["packages"].append(n)


def _clean_leases(rl, lab, arch, apply, now, res):
    """Lease files of nobody: expired, or of a package that is finished or gone. A requeued lease of a queued package stays."""
    relay = os.path.join(lab, "relay")
    held = {f: {rl.pkg_key(n) for n in _md(os.path.join(relay, f))} for f in ("running", "inbox", "later", "abandoned")}
    queued = held["inbox"] | held["later"] | held["abandoned"]
    try:
        names = sorted(os.listdir(os.path.join(relay, "lease")))
    except OSError:
        return
    for f in names:
        key, ext = os.path.splitext(f)
        if ext not in (".json", ".held") or key == "oc-wake" or key in held["running"]:
            continue   # a running package is the job of reclaim_orphans
        lease = rl.read_lease(lab, key) if ext == ".json" else {}
        state = lease.get("state")
        if _live(rl, lease, now) or (key in queued and state in ("requeued", "abandoned")):
            continue
        if _move(os.path.join(relay, "lease", f), os.path.join(arch, "lease", f), apply):
            res["leases"].append(f)


def _clean_locks(rl, lab, arch, apply, res):
    for sub_dir in LOCK_DIRS:
        folder = os.path.join(lab, sub_dir) if sub_dir else lab
        try:
            names = sorted(n for n in os.listdir(folder) if n.endswith(".lock"))
        except OSError:
            continue
        for n in names:
            path = os.path.join(folder, n)
            dst = os.path.join(arch, "locks", (sub_dir + "-" if sub_dir else "") + n)
            # only a roadmap lock is held for a moment; another lock with no pid (editor.lock has its own timer) waits a day
            age = rl.LOCK_DEAD_S if "ROADMAP" in n else EVERY_HOURS * 3600
            if apply:
                gone = rl.retire_dead_lock(path, move_to=dst, max_age=age)
            else:   # dry run: try it on a copy, so nothing moves
                probe = tempfile.mkdtemp(prefix="selfclean-probe-")
                try:
                    gone = rl.retire_dead_lock(shutil.copy2(path, os.path.join(probe, n)), max_age=age)
                except OSError:
                    gone = False
                finally:
                    shutil.rmtree(probe, ignore_errors=True)
            if gone:
                res["locks"].append(n)


def _clean_brakes(lab, repo, arch, apply, res):
    """relay/STOP-<worker> naming only versions that git already has as tags. relay/STOP and Claude/STOP are never touched."""
    relay = os.path.join(lab, "relay")
    try:
        names = sorted(n for n in os.listdir(relay) if n.startswith("STOP-"))
    except OSError:
        return
    if not names or not repo:
        return
    tags = {t.lstrip("v") for t in out(repo, "tag", "--list").split()}
    for n in names:
        try:
            with open(os.path.join(relay, n), encoding="utf-8", errors="replace") as f:
                named = set(VERSION_RE.findall(f.read()))
        except OSError:
            continue
        if named and named <= tags and _move(os.path.join(relay, n), os.path.join(arch, "brakes", n), apply):
            res["brakes"].append(n)


def _recent_rows(lab, now):
    """Tasks somebody flipped to In progress within ROW_FRESH_S (logs/task-status.log), plus a fresh .active-task."""
    ids = set()
    try:
        with open(os.path.join(lab, "logs", "task-status.log"), encoding="utf-8", errors="replace") as f:
            for line in f.read().splitlines()[-500:]:
                try:
                    when = time.mktime(time.strptime(line[:19], "%Y-%m-%d %H:%M:%S"))
                except (ValueError, OverflowError):
                    continue
                if now - when < ROW_FRESH_S:
                    ids.update(re.findall(r"\bT-\d+\b", line))
    except OSError:
        pass
    for p in (os.path.join(lab, ".active-task"), os.path.join(os.path.dirname(lab), ".active-task")):
        try:
            if now - os.path.getmtime(p) < LIVE_PID_HOURS * 3600:
                with open(p, encoding="utf-8", errors="replace") as f:
                    ids.update(re.findall(r"\bT-\d+\b", f.read()))
        except OSError:
            pass
    return ids


def _reset_rows(rl, lab, apply, now, res):
    """In progress with no live worker -> To do. Kept: a live lease, finished work waiting for its gate (a result in
    outbox), a queued gate package, a row set within the hour."""
    relay = os.path.join(lab, "relay")
    keep = _recent_rows(lab, now)
    for n in _md(os.path.join(relay, "running")):
        if _live(rl, rl.read_lease(lab, n), now) or rl.result_file(lab, n):
            keep.update(rl.covered_tasks(lab, n))
    for n in _md(os.path.join(relay, "outbox")):
        if rl.task_id(n):
            keep.add(rl.task_id(n))
    for folder in ("inbox", "later", "done"):
        for n in _md(os.path.join(relay, folder)):
            if rl.result_file(lab, n) or "gate" in n:
                keep.update(rl.tasks_in(os.path.join(relay, folder, n), n))

    def change(tid, cell):
        if tid in keep or not cell.lower().startswith("in progress"):
            return None
        res["rows"].append(tid)
        return "To do - reset by the kit self-clean: no live worker" if apply else None
    if apply:
        rl._edit_rows(lab, change)
    else:
        for tid, cell in rl.task_cells(lab).items():
            change(tid, cell)


def _archive_days(lab):
    """Days an archived file is kept; 0 (keep) when the settings cannot be read for sure."""
    try:
        import kit_config   # the copy next to relay_lease: _relay_lease put its folder first on sys.path
        cfg, note = kit_config.load(os.path.dirname(lab))
        if note and ("broken" in note or "not a JSON" in note):
            return 0
        days = cfg.get("pipeline", {}).get("archive_retention_days", ARCHIVE_DAYS)
    except Exception:
        return 0
    return days if type(days) is int and 0 <= days <= 3650 else ARCHIVE_DAYS


def _read_manifest(folder):
    try:
        with open(os.path.join(folder, MANIFEST), encoding="utf-8") as f:
            names = json.load(f)["files"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    return [n for n in names if isinstance(n, str)] if isinstance(names, list) else []


def _write_manifest(arch):
    """List what this run put in its own stamp folder: retention deletes these files and no others."""
    names = set(_read_manifest(arch))
    for folder, _dirs, files in os.walk(arch):
        for n in files:
            rel = os.path.relpath(os.path.join(folder, n), arch).replace(os.sep, "/")
            if rel != MANIFEST:
                names.add(rel)
    if names:
        with open(os.path.join(arch, MANIFEST), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"files": sorted(names)}, f)


def _prune_archive(lab, apply, now, res):
    """T-862: delete archived files older than the retention setting. Only files a run listed in its manifest; a folder
    with no manifest, a link, or a file somebody added by hand is left alone."""
    days = _archive_days(lab)
    root = os.path.join(lab, "relay", "archive", "self-clean")
    if days <= 0 or not os.path.isdir(root):
        return
    real_root = os.path.realpath(root)
    for stamp in sorted(os.listdir(root)):
        try:
            born = time.mktime(time.strptime(stamp, "%Y%m%d-%H%M%S"))
        except (ValueError, OverflowError):
            continue
        folder = os.path.join(root, stamp)
        real = os.path.normcase(os.path.realpath(folder))
        if now - born < days * 86400 or real != os.path.normcase(os.path.join(real_root, stamp)):
            continue
        names, left = _read_manifest(folder), 0
        for rel in names:
            path = os.path.join(folder, *rel.split("/"))
            if not os.path.normcase(os.path.realpath(path)).startswith(real + os.sep) or not os.path.isfile(path):
                continue
            if apply:
                try:
                    os.remove(path)
                except OSError:
                    left += 1
                    continue
            res["pruned"].append("%s/%s" % (stamp, rel))
        if apply and names and not left:
            try:
                os.remove(os.path.join(folder, MANIFEST))
            except OSError:
                continue
            for sub, _dirs, _files in os.walk(folder, topdown=False):
                try:
                    os.rmdir(sub)   # only ever removes an empty folder
                except OSError:
                    pass


def self_clean(lab, repo=None, apply=False, now=None):
    """Archive what a long pause leaves behind. lab = <project>/Claude. Files move to
    relay/archive/self-clean/<stamp>/ and are deleted only after pipeline.archive_retention_days (T-862). relay/STOP, Claude/STOP and manual locks are never touched."""
    now = time.time() if now is None else now
    rl = _relay_lease()
    lab = os.path.abspath(lab)
    res = {"packages": [], "leases": [], "locks": [], "brakes": [], "requeued": [], "worktrees": [], "rows": [], "pruned": [], "errors": []}
    if not os.path.isdir(lab):
        return res
    arch = os.path.join(lab, "relay", "archive", "self-clean", time.strftime("%Y%m%d-%H%M%S", time.localtime(now)))

    def requeue():
        if apply:
            res["requeued"] += [m for m in rl.reclaim_orphans(lab, "self-clean", now=now) if not m.startswith("skipped")]

    def worktree_step():
        if repo and os.path.isdir(os.path.join(repo, ".git")):
            branch = out(repo, "rev-parse", "--abbrev-ref", "HEAD")
            res["worktrees"] = run(repo, branch, apply, EVERY_HOURS, lab=lab, branches=False)["worktrees"]

    for name, step in (("locks", lambda: _clean_locks(rl, lab, arch, apply, res)),
                       ("packages", lambda: _clean_packages(rl, lab, arch, apply, now, res)),
                       ("leases", lambda: _clean_leases(rl, lab, arch, apply, now, res)),
                       ("requeue", requeue),
                       ("brakes", lambda: _clean_brakes(lab, repo, arch, apply, res)),
                       ("worktrees", worktree_step),
                       ("rows", lambda: _reset_rows(rl, lab, apply, now, res)),
                       ("manifest", lambda: apply and os.path.isdir(arch) and _write_manifest(arch)),
                       ("pruned", lambda: _prune_archive(lab, apply, now, res))):
        try:
            step()
        except Exception as e:   # one broken step must not stop the others, or the pipeline
            res["errors"].append("%s: %s" % (name, type(e).__name__))
    if apply:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
        detail = "".join(" | %s: %s" % (k, ", ".join(v)) for k, v in res.items() if v)
        try:
            logs = os.path.join(lab, "logs")
            os.makedirs(logs, exist_ok=True)
            with open(os.path.join(logs, "self-clean.log"), "a", encoding="utf-8", newline="\n") as f:
                f.write("%s | %s%s\n" % (stamp, self_clean_summary(res), detail))
            with open(os.path.join(logs, "self-clean.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump({"ts": now}, f)
        except OSError:
            pass
    return res


def self_clean_summary(res):
    return "self-clean: " + ", ".join("%d %s" % (len(v), k) for k, v in res.items())


def self_clean_due(lab, now=None, hours=EVERY_HOURS):
    try:
        with open(os.path.join(lab, "logs", "self-clean.json"), encoding="utf-8") as f:
            last = float(json.load(f)["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return (time.time() if now is None else now) - last >= hours * 3600


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cleanup.py", description=__doc__.split("\n")[0])
    ap.add_argument("--repo")
    ap.add_argument("--target")
    ap.add_argument("--lab")
    ap.add_argument("--tmp-hours", type=float, default=24)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-clean", action="store_true", help="archive stale leases, packages, brakes, locks (needs --lab)")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if args.self_clean:
        if not args.lab:
            print("cleanup: --self-clean needs --lab", file=sys.stderr)
            return 2
        res = self_clean(args.lab, args.repo and os.path.abspath(args.repo), args.apply)
        print(json.dumps(res, indent=2) if args.json else self_clean_summary(res) + ("" if args.apply else " (dry run)"))
        return 0
    if not args.repo or not args.target:
        print("cleanup: --repo and --target are required", file=sys.stderr)
        return 2
    repo = os.path.abspath(args.repo)
    if not os.path.isdir(repo) or git(repo, "rev-parse", "--git-dir").returncode != 0 \
            or git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + args.target).returncode != 0:
        print("cleanup: --repo must be a git repository with the target branch", file=sys.stderr)
        return 2
    res = run(repo, args.target, args.apply, args.tmp_hours, lab=args.lab)
    line = "%s | %s | worktrees %d, branches %d, tmp %d, kept %d" % (
        time.strftime("%Y-%m-%d %H:%M"), "applied" if args.apply else "dry-run",
        len(res["worktrees"]), len(res["branches"]), len(res["tmp"]), len(res["kept"]))
    if args.lab:
        try:
            os.makedirs(os.path.join(args.lab, "logs"), exist_ok=True)
            if args.apply and (res["worktrees"] or res["branches"] or res["tmp"]):
                with open(os.path.join(args.lab, "logs", "cleanup.log"), "a", encoding="utf-8", newline="\n") as f:
                    f.write(line + " | " + ", ".join(res["branches"] + res["worktrees"] + res["tmp"])[:300] + "\n")
        except OSError:
            pass
    if args.json:
        print(json.dumps(dict(res, summary=line), indent=2))
    else:
        print(line)
        for k in ("worktrees", "branches", "tmp"):
            for n in res[k]:
                print("  %s %s: %s" % ("removed" if args.apply else "would remove", k[:-1] if k != "tmp" else "temp folder", n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
