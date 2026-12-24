#!/usr/bin/env python3
"""Auto-integrator: merge r1/* and r2/* branches into a target branch when the suite passes.

Usage: python tools/integrate.py --repo REPO --target release/ibrido-0 [--lab LABDIR]
       [--timeout 600] [--batch N] [--test-cmd "python tests/run_all.py"] [--dry-run] [--json]

For each local branch r1/* or r2/* with commits not in the target: temp detached worktree,
merge --no-ff, run the test command, and only on a pass move the target to the merge commit.
Never pushes, never deletes branches or tags, never forces. Exit: 0 ok/nothing to do, 1 a branch
failed or integration was blocked, 2 usage error.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

PREFIXES = ("r1/", "r2/")
TRIAL_BRANCH = "release/auto-trial"
GIT_TIMEOUT = 30
HELPER_TIMEOUT = 30
_CHILD = [None]  # test process currently running, killed if this run is terminated
TID = re.compile(r"\bT-\d{1,4}\b")


def now():
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime())


def git(repo, *args, check=False):
    cmd = ["git", "-C", repo] + list(args)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=GIT_TIMEOUT, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        p = subprocess.CompletedProcess(cmd, -1, "", "git timed out after %s s" % GIT_TIMEOUT)
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), (p.stderr or p.stdout).strip()))
    return p


def out(repo, *args):
    p = git(repo, *args)
    return p.stdout.strip() if p.returncode == 0 else ""


def append_line(path, line):
    """Append one line, matching the file's existing line ending (default LF)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = b""
    if os.path.exists(path):
        with open(path, "rb") as f:
            data = f.read()
    nl = b"\r\n" if b"\r\n" in data else b"\n"
    if data and not data.endswith(b"\n"):
        data += nl
    with open(path, "wb") as f:
        f.write(data + line.encode("utf-8") + nl)


def worktrees(repo):
    """List of (path, branch-or-None) from git worktree list --porcelain."""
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


def unfinished_merge(repo):
    for wt, _ in worktrees(repo):
        p = git(wt, "rev-parse", "--git-path", "MERGE_HEAD")
        if p.returncode == 0:
            mh = p.stdout.strip()
            if not os.path.isabs(mh):
                mh = os.path.join(wt, mh)
            if os.path.exists(mh):
                return wt
    return None


PKG_BRANCH = re.compile(r"^r\d/pkg-(\d+)")
# tracked files that tests and hooks rewrite on every run: they never block the fast-forward of a checked-out target
VOLATILE = ("Claude/logs/", "project-template/Claude/logs/", "plan/telemetry/", "logs/")
TRANSIENT_FAILURE = ("target ", "checked out in ", "with local changes; not touched")


def dirty_paths(holder):
    """Tracked local changes on the checked-out target (untracked files and volatile logs do not count)."""
    paths = []
    for ln in out(holder, "status", "--porcelain", "--untracked-files=no").splitlines():
        path = ln[2:].strip().strip('"')
        if not path.startswith(VOLATILE):
            paths.append(path)
    return paths


def eol_only(holder, path):
    """True when a dirty path differs from HEAD only by CR-at-EOL bytes."""
    return not out(holder, "diff", "--ignore-cr-at-eol", "HEAD", "--", path)


def dirty(holder):
    """True when the checked-out target has local changes that matter; EOL-only rewrites do not."""
    return any(not eol_only(holder, path) for path in dirty_paths(holder))


def normalize_eol_only(holder, log):
    """Restore only EOL-only local changes so a fast-forward leaves a clean target."""
    for path in dirty_paths(holder):
        if eol_only(holder, path):
            p = git(holder, "restore", "--source=HEAD", "--staged", "--worktree", "--", path)
            if p.returncode != 0:
                return "could not normalize EOL-only file %s: %s" % (path, p.stderr.strip()[:120])
            log("ignore EOL-only local change in %s (normalized to HEAD; other local changes untouched)" % path)
    return ""


def discover(repo, target, min_pkg=0):
    names = out(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/").splitlines()
    found = []
    for b in sorted(names):
        if b == target or not b.startswith(PREFIXES):
            continue
        if min_pkg:
            m = PKG_BRANCH.match(b)
            if not m or int(m.group(1)) < min_pkg:
                continue
        n = out(repo, "rev-list", "--count", "%s..%s" % (target, b))
        if n.isdigit() and int(n) > 0:
            found.append(b)
    return found


def kill_group(proc):
    """Kill the whole process group of a child started with start_new_session."""
    try:
        if os.name != "nt":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True,
                           timeout=10, stdin=subprocess.DEVNULL)
            proc.kill()
    except (OSError, subprocess.TimeoutExpired):
        try:
            proc.kill()
        except OSError:
            pass


def pid_alive(pid):
    """Is this process running? Never use os.kill(pid, 0) on Windows: it ends the process."""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def acquire_lock(repo, path=None):
    """Create the lock holding our pid. Returns its path, or None when another live run holds it.
    A lock whose pid is dead is taken over. Tests pass their own path inside a temp folder."""
    if path:
        path = os.path.abspath(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
    else:
        gd = out(repo, "rev-parse", "--git-common-dir")
        gd = gd if os.path.isabs(gd) else os.path.join(repo, gd)
        path = os.path.join(gd, "integrate.lock")
    for _ in range(3):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    pid = int(f.read().strip() or 0)
            except (OSError, ValueError):
                pid = 0
            if pid and pid_alive(pid):
                return None
            try:
                os.unlink(path)
            except OSError:
                pass
            continue
        with os.fdopen(fd, "w") as f:
            f.write("%d\n" % os.getpid())
        return path
    return None


def prune_stale(repo, log):
    """Remove leftover temp worktrees (<tmp>/integrate-*/wt) of killed runs, then git worktree prune."""
    tmp = os.path.realpath(tempfile.gettempdir())
    for path, _ in worktrees(repo):
        if not path:
            continue
        rp = os.path.realpath(path)
        base = os.path.dirname(rp)
        if (os.path.basename(rp) == "wt" and os.path.basename(base).startswith("integrate-")
                and os.path.dirname(base) == tmp):
            git(repo, "worktree", "unlock", path)
            git(repo, "worktree", "remove", "--force", "--force", path)
            shutil.rmtree(base, ignore_errors=True)
            log("removed stale worktree %s" % path)
    git(repo, "worktree", "prune")


_LOCK_PATH = [None]


def _terminate(signum, frame):
    path = _LOCK_PATH[0]
    if path:
        try:
            os.unlink(path)
        except OSError:
            pass
    raise SystemExit(128 + signum)


def redact(text):
    text = re.sub(r"([A-Za-z]:\\Users\\)[^\\/\s]+", r"\1***", text)
    slash_users = "/Use" + "rs/"
    slash_home = "/hom" + "e/"
    text = re.sub("(" + slash_users + "|" + slash_home + ")[^/\\s]+", r"\1***", text)
    return re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "***", text)


def run_tests(cmd, cwd, timeout):
    argv = shlex.split(cmd)
    if argv and argv[0] in ("python", "python3") and not shutil.which(argv[0]):
        argv[0] = sys.executable
    try:
        proc = subprocess.Popen(argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace",
                                start_new_session=(os.name != "nt"))
    except OSError as e:
        return False, "test command could not start: %s" % e, []
    _CHILD[0] = proc
    try:
        text, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as e:
        kill_group(proc)
        remaining, _ = proc.communicate()
        head = e.output or ""
        if isinstance(head, bytes):  # TimeoutExpired keeps what was read as BYTES even when the pipe is text (Linux, Python 3.10-3.12)
            head = head.decode("utf-8", "replace")
        partial = head + (remaining or "")
        lines = [l.strip() for l in partial.splitlines() if l.strip()]
        active = next((l[3:].strip() for l in reversed(lines) if l.startswith("RUN")), "")
        if active:
            why = "TIMEOUT %s after %s s" % (active, timeout)
            return False, why, [why]
        return False, "TIMEOUT after %s s" % timeout, ["tests timed out after %ss" % timeout]
    except BaseException:
        kill_group(proc)
        raise
    finally:
        _CHILD[0] = None
    if proc.returncode == 0:
        return True, "", []
    lines = [l.strip() for l in (text or "").splitlines() if l.strip()]
    timeouts = ["TIMEOUT " + l[7:].strip() for l in lines if l.startswith("TIMEOUT")]
    failed = [l[4:].strip() for l in lines if l.startswith("FAIL")]
    detail = [l[7:].strip() for l in lines if l.startswith("STDERR:")]
    summary = next((l for l in reversed(lines) if "steps passed" in l), "")
    pieces = timeouts[:1]
    if failed:  # name the failing steps: the last lines alone ("ok token_budget") never said which tests broke
        pieces.append("FAIL: " + ", ".join(failed[:8]))
    if not pieces:
        pieces.append(" / ".join(lines[-2:]))
    why = "tests failed (exit %d) %s %s" % (proc.returncode, summary, "; ".join(pieces))
    first_lines = " / ".join(redact(x)[:400] for x in detail[:15]) if detail else ""
    return False, redact(why.strip()[:400]), [first_lines] if first_lines else []


def task_ids(repo, target, branch):
    msgs = out(repo, "log", "--format=%B", "%s..%s" % (target, branch))
    seen = []
    for t in TID.findall(msgs):
        if t not in seen:
            seen.append(t)
    return seen


def set_status(lab, ids, status, note, pct, gate, log):
    """Write roadmap status: batch mode of task_status.py if it has one, else one direct row edit."""
    if not lab or not ids:
        return
    ts = os.path.join(lab, "hooks", "task_status.py")
    if os.path.exists(ts):
        try:
            has_batch = "--batch" in open(ts, encoding="utf-8", errors="replace").read()
        except OSError:
            has_batch = False
        if has_batch:
            fd, tmp = tempfile.mkstemp(suffix=".txt", text=True)
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                for i in ids:
                    f.write("%s|%s|%s|%s|%s\n" % (i, status, note, pct, gate))
            try:
                p = subprocess.run([sys.executable, ts, "--batch", tmp], cwd=lab, capture_output=True, text=True,
                                   timeout=HELPER_TIMEOUT, stdin=subprocess.DEVNULL)
                if p.returncode != 0:
                    log("status batch failed: %s" % (p.stderr or p.stdout).strip()[:200])
            except subprocess.TimeoutExpired:
                log("status batch timed out after %s s" % HELPER_TIMEOUT)
            finally:
                os.unlink(tmp)
            return
    road = os.path.join(lab, "docs", "ROADMAP.md")
    if not os.path.exists(road):
        return
    with open(road, "rb") as f:
        raw = f.read()
    lines = raw.splitlines(keepends=True)
    changed = False
    for n, ln in enumerate(lines):
        for i in ids:
            if ln.startswith(("| %s |" % i).encode()):
                body = ln.rstrip(b"\r\n")
                tail = ln[len(body):]
                cells = body.decode("utf-8").split(" | ")
                if len(cells) > 3:
                    cells[2] = "%s - %s" % (status, note)
                    lines[n] = " | ".join(cells).encode("utf-8") + tail
                    changed = True
    if changed:
        with open(road, "wb") as f:
            f.write(b"".join(lines))


def lint(lab, log):
    lp = os.path.join(lab, "hooks", "docs_lint.py") if lab else ""
    if lp and os.path.exists(lp):
        try:
            p = subprocess.run([sys.executable, lp], cwd=lab, capture_output=True, text=True,
                               timeout=HELPER_TIMEOUT, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            log("docs_lint timed out after %s s" % HELPER_TIMEOUT)
            return
        if p.returncode != 0:
            log("docs_lint reported problems: %s" % (p.stdout or p.stderr).strip()[:300])


def already_failed(lab, branch, tip):
    """True for a real failure at this tip; a dirty checked-out target is retryable."""
    path = os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md") if lab else ""
    if not path or not os.path.exists(path):
        return False
    key = "| integrate | %s |" % branch
    with open(path, encoding="utf-8", errors="replace") as f:
        return any(key in l and "tip %s" % tip in l
                   and not all(part in l for part in TRANSIENT_FAILURE) for l in f)


def integrate_one(repo, target, branch, tip, args, lab, log):
    """Returns dict result. Leaves the repo untouched on failure."""
    res = {"branch": branch, "tip": tip, "status": "failed", "sha": "", "reason": ""}
    base = tempfile.mkdtemp(prefix="integrate-")
    wt = os.path.join(base, "wt")
    added = False

    def fail(reason, detail=""):
        res["status"], res["reason"] = "failed", reason
        if isinstance(detail, (list, tuple)):
            detail = " / ".join(detail)
        if detail:
            res["reason"] += " | STDERR: " + detail
        if lab:
            line = "%s | integrate | %s | %s (tip %s)" % (now(), branch, reason, tip)
            if detail:
                line += " | STDERR: " + detail
            append_line(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), line)
        return res
    try:
        old = out(repo, "rev-parse", target)
        p = git(repo, "worktree", "add", "--detach", wt, target)
        if p.returncode != 0:
            return fail("worktree add failed: %s" % p.stderr.strip()[:200])
        added = True
        ident = []
        if not out(wt, "config", "user.name"):
            ident += ["-c", "user.name=integrator"]
        if not out(wt, "config", "user.email"):
            ident += ["-c", "user.email=integrator@localhost"]
        m = git(wt, *(ident + ["merge", "--no-ff", "-m", "Merge %s (auto-integrate)" % branch, branch]))
        if m.returncode != 0:
            git(wt, "merge", "--abort")
            return fail("merge failed: %s" % " ".join((m.stdout + m.stderr).split())[:200])
        sha = out(wt, "rev-parse", "HEAD")
        short = sha[:9]
        ids = task_ids(repo, target, branch)
        set_status(lab, ids, "In progress", "merged %s; suite running" % short, 80, "", log)
        ok, why, detail = run_tests(args.test_cmd, wt, args.timeout)
        if not ok:
            set_status(lab, ids, "In progress", "integration of %s failed: %s" % (short, why[:80]), 80, "", log)
            lint(lab, log)
            return fail(why, detail)
        # advance the target
        holder = next((p for p, b in worktrees(repo) if b == target), None)
        if holder:
            if dirty(holder):
                set_status(lab, ids, "In progress", "merged %s; blocked: target worktree dirty" % short, 80, "", log)
                return fail("target %s is checked out in %s with local changes; not touched" % (target, holder))
            err = normalize_eol_only(holder, log)
            if err:
                return fail(err)
            f = git(holder, "merge", "--ff-only", sha)
            if f.returncode != 0:
                return fail("fast-forward of checked-out target failed: %s" % f.stderr.strip()[:200])
        else:
            u = git(repo, "update-ref", "-m", "integrate %s" % branch, "refs/heads/" + target, sha, old)
            if u.returncode != 0:
                return fail("update-ref failed: %s" % u.stderr.strip()[:200])
        set_status(lab, ids, "Done", "merged %s, suite ok" % short, 100, "pass", log)
        lint(lab, log)
        if lab:
            append_line(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md"),
                        "%s | PLANNER-AUTO: COMMITTED %s %s tests ok" % (now(), branch, short))
        res.update(status="merged", sha=sha)
        return res
    finally:
        if added:
            git(repo, "worktree", "remove", "--force", wt)
        shutil.rmtree(base, ignore_errors=True)
        git(repo, "worktree", "prune")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="integrate.py", description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--lab")
    ap.add_argument("--lock-path", help="use this lock file instead of <git-common-dir>/integrate.lock (tests only)")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--test-cmd", default="python tests/run_all.py")
    ap.add_argument("--min-pkg", type=int, default=0, help="only r*/pkg-N branches with N >= this number (older branches were integrated by hand)")
    ap.add_argument("--only", default="", help="comma-separated branch names to integrate; all other discovered branches are ignored")
    ap.add_argument("--batch", type=int, default=1, help="merge up to N branches in one worktree and run the suite once (default 1 = one branch at a time); a red batch is bisected")
    ap.add_argument("--trial", action="store_true", help="trial mode: --target is the STABLE branch (never written); merge into --trial-branch instead")
    ap.add_argument("--trial-branch", default=TRIAL_BRANCH, help="trial branch (default %s), created from the stable tip if missing" % TRIAL_BRANCH)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    repo = os.path.abspath(args.repo)
    lab = os.path.abspath(args.lab) if args.lab else None
    msgs = []

    def log(m):
        msgs.append(m)
        if not args.json:
            print(m)

    def finish(results, code):
        if args.json:
            print(json.dumps({"repo": repo, "target": args.target, "dry_run": args.dry_run,
                              "results": results, "messages": msgs}, indent=2))
        return code

    if args.timeout <= 0 or args.batch < 1 or not os.path.isdir(repo) or git(repo, "rev-parse", "--git-dir").returncode != 0:
        print(_msg("integrate.integrate_repo_must_be_a"), file=sys.stderr)
        return 2
    if git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + args.target).returncode != 0:
        print(_msg("integrate.integrate_target_branch_not_found") % args.target, file=sys.stderr)
        return 2
    if args.trial:
        err = setup_trial(repo, args, log)
        if err:
            print("integrate: " + err, file=sys.stderr)
            return 2
    blocked = unfinished_merge(repo)
    if blocked:
        log("unfinished merge in %s: resolve or abort it first; nothing done" % blocked)
        return finish([], 1)
    lock = None
    if not args.dry_run:
        lock = acquire_lock(repo, args.lock_path)
        _LOCK_PATH[0] = lock
        if lock is None:
            print(_msg("integrate.integrate_another_run_is_active"))
            return 0
        _LOCK_PATH[0] = lock
    old_handlers = {}
    try:
        stop_signals = [signal.SIGTERM, signal.SIGINT]
        if hasattr(signal, "SIGBREAK"):
            stop_signals.append(signal.SIGBREAK)
        for sg in stop_signals:
            old_handlers[sg] = signal.signal(sg, _terminate)
        if not args.dry_run:
            prune_stale(repo, log)
        return run_all(repo, args, lab, log, finish)
    finally:
        if _CHILD[0] is not None:
            kill_group(_CHILD[0])
        for sg, h in old_handlers.items():
            signal.signal(sg, h)
        if lock:
            try:
                os.unlink(lock)
            except OSError:
                pass
        _LOCK_PATH[0] = None


def setup_trial(repo, args, log):
    """Trial mode: args.stable stays read-only; args.target becomes the trial branch, created from the
    stable tip when missing and fast-forwarded to it when stable moved ahead (planner fast-forwarded it).
    Returns an error text or "". A dry run creates and moves nothing."""
    stable, tb = args.target, args.trial_branch
    args.stable = stable
    if not tb or tb == stable or tb.lstrip("/") != tb:
        return "--trial-branch must be a branch other than the stable branch %s" % stable
    if git(repo, "check-ref-format", "--branch", tb).returncode != 0:
        return "invalid trial branch name %s" % tb
    if git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + tb).returncode != 0:
        if args.dry_run:
            log("trial branch %s missing: would be created from %s" % (tb, stable))
            return ""
        c = git(repo, "branch", tb, stable)
        if c.returncode != 0:
            return "could not create %s: %s" % (tb, c.stderr.strip()[:200])
        log("created trial branch %s from %s" % (tb, stable))
    elif not args.dry_run:
        old, new = out(repo, "rev-parse", tb), out(repo, "rev-parse", stable)
        if old != new and git(repo, "merge-base", "--is-ancestor", old, new).returncode == 0:
            e = advance_target(repo, tb, new, old, "trial follows stable", log)
            if e:
                return e
            log("trial branch %s moved up to stable %s" % (tb, new[:9]))
    args.target = tb
    return ""


def requeue_trial_failures(repo, args, lab, results, log):
    """Trial mode: a failed branch goes back to To do with the reason; a merged one waits for the planner."""
    if not lab:
        return
    for r in results:
        ids = task_ids(repo, args.stable, r["branch"])
        if r["status"] == "failed":
            set_status(lab, ids, "To do", "requeued: %s" % r["reason"].split(" | ")[0][:80], 0, "", log)
        elif r["status"] == "merged":
            set_status(lab, ids, "In progress", "merged on %s %s; planner fast-forwards %s" % (
                args.target, r["sha"][:9], args.stable), 90, "pass", log)
    lint(lab, log)


def advance_target(repo, target, sha, old, label, log):
    """Move the target to sha (ff of the checked-out copy, else update-ref). Returns an error text or ""."""
    holder = next((p for p, b in worktrees(repo) if b == target), None)
    if holder:
        if dirty(holder):
            return "target %s is checked out in %s with local changes; not touched" % (target, holder)
        err = normalize_eol_only(holder, log)
        if err:
            return err
        f = git(holder, "merge", "--ff-only", sha)
        if f.returncode != 0:
            return "fast-forward of checked-out target failed: %s" % f.stderr.strip()[:200]
        return ""
    u = git(repo, "update-ref", "-m", "integrate %s" % label, "refs/heads/" + target, sha, old)
    return "" if u.returncode == 0 else "update-ref failed: %s" % u.stderr.strip()[:200]


def record_failure(repo, target, br, lab, reason, detail, log, short=""):
    """Failure of one branch inside a batch, written exactly as integrate_one writes it."""
    res = {"branch": br, "tip": out(repo, "rev-parse", "--short=9", br), "status": "failed", "sha": "", "reason": reason}
    if isinstance(detail, (list, tuple)):
        detail = " / ".join(detail)
    if detail:
        res["reason"] += " | STDERR: " + detail
    if lab:
        line = "%s | integrate | %s | %s (tip %s)" % (now(), br, reason, res["tip"])
        if detail:
            line += " | STDERR: " + detail
        append_line(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), line)
        if short:
            set_status(lab, task_ids(repo, target, br), "In progress",
                       "integration of %s failed: %s" % (short, reason[:80]), 80, "", log)
            lint(lab, log)
    return res


class Batch:
    """Merge a group in ONE temp worktree, run the suite once; on red split in two halves (bisect)."""

    def __init__(self, repo, target, args, lab, log):
        self.repo, self.target, self.args, self.lab, self.log = repo, target, args, lab, log
        self.runs = 0
        self.results = {}

    def solve(self, group, red=None):
        """red: (why, detail) when this exact group is already known to fail the suite (no rerun)."""
        if not group:
            return
        if len(group) == 1:
            br = group[0]
            if red is None:
                tip = out(self.repo, "rev-parse", "--short=9", br)
                self.runs += 1
                self.results[br] = integrate_one(self.repo, self.target, br, tip, self.args, self.lab, self.log)
            else:
                self.results[br] = record_failure(self.repo, self.target, br, self.lab, red[0], red[1], self.log, "batch")
            return
        if red is None:
            red = self.try_group(group)
            if red is None:
                return
            group = [b for b in group if b not in self.results]
        if len(group) == 1:
            return self.solve(group, red)
        half = len(group) // 2
        left, right = group[:half], group[half:]
        self.solve(left)
        # right on top of a fully merged left is the very tree that just failed: do not run it again
        self.solve(right, red if all(self.results.get(b, {}).get("status") == "merged" for b in left) else None)

    def try_group(self, group):
        """Merge all, one suite run, advance on green. Returns None when settled, else (why, detail) of the red run."""
        repo, target, args, lab, log = self.repo, self.target, self.args, self.lab, self.log
        base = tempfile.mkdtemp(prefix="integrate-")
        wt = os.path.join(base, "wt")
        added = False
        try:
            old = out(repo, "rev-parse", target)
            p = git(repo, "worktree", "add", "--detach", wt, target)
            if p.returncode != 0:
                for br in group:
                    self.results[br] = record_failure(repo, target, br, lab, "worktree add failed: %s" % p.stderr.strip()[:200], "", log)
                return None
            added = True
            ident = []
            if not out(wt, "config", "user.name"):
                ident += ["-c", "user.name=integrator"]
            if not out(wt, "config", "user.email"):
                ident += ["-c", "user.email=integrator@localhost"]
            merged = {}
            for br in group:
                m = git(wt, *(ident + ["merge", "--no-ff", "-m", "Merge %s (auto-integrate)" % br, br]))
                if m.returncode != 0:
                    git(wt, "merge", "--abort")
                    self.results[br] = record_failure(repo, target, br, lab, "merge failed: %s" % " ".join((m.stdout + m.stderr).split())[:200], "", log)
                    continue
                merged[br] = out(wt, "rev-parse", "HEAD")
            if not merged:
                return None
            sha = out(wt, "rev-parse", "HEAD")
            ids = {br: task_ids(repo, target, br) for br in merged}
            for br in merged:
                set_status(lab, ids[br], "In progress", "merged %s; suite running (batch)" % merged[br][:9], 80, "", log)
            self.runs += 1
            okk, why, detail = run_tests(args.test_cmd, wt, args.timeout)
            if not okk:
                if len(merged) == 1:
                    br = next(iter(merged))
                    self.results[br] = record_failure(repo, target, br, lab, why, detail, log, merged[br][:9])
                    return None
                return (why, detail)
            err = advance_target(repo, target, sha, old, "batch of %d" % len(merged), log)
            for br, msha in merged.items():
                if err:
                    self.results[br] = record_failure(repo, target, br, lab, err, "", log, msha[:9])
                    continue
                set_status(lab, ids[br], "Done", "merged %s, suite ok" % msha[:9], 100, "pass", log)
                if lab:
                    append_line(os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md"),
                                "%s | PLANNER-AUTO: COMMITTED %s %s tests ok" % (now(), br, msha[:9]))
                self.results[br] = {"branch": br, "tip": out(repo, "rev-parse", "--short=9", br),
                                    "status": "merged", "sha": msha, "reason": ""}
            lint(lab, log)
            return None
        finally:
            if added:
                git(repo, "worktree", "remove", "--force", wt)
            shutil.rmtree(base, ignore_errors=True)
            git(repo, "worktree", "prune")


def selected(repo, args):
    """Discovered branches narrowed by --only; unknown names are ignored."""
    branches = discover(repo, args.target, args.min_pkg)
    if args.only:
        wanted = set(b.strip() for b in args.only.split(",") if b.strip())
        branches = [b for b in branches if b in wanted]
    return branches


def oldest_first(repo, branches):
    def key(b):
        t = out(repo, "log", "-1", "--format=%ct", b)
        return (int(t) if t.isdigit() else 0, b)
    return sorted(branches, key=key)


def run_batches(repo, args, lab, log, finish):
    results, code, todo = [], 0, []
    for br in oldest_first(repo, selected(repo, args)):
        tip = out(repo, "rev-parse", "--short=9", br)
        if already_failed(lab, br, tip):
            results.append({"branch": br, "tip": tip, "status": "skipped", "sha": "",
                            "reason": "already failed at this tip"})
            log("skip %s: already failed at tip %s" % (br, tip))
        else:
            todo.append(br)
    for i in range(0, len(todo), args.batch):
        group = todo[i:i + args.batch]
        t0 = time.time()
        b = Batch(repo, args.target, args, lab, log)
        b.solve(group)
        for br in group:
            r = b.results[br]
            results.append(r)
            if r["status"] == "merged":
                log("merged %s -> %s %s" % (br, args.target, r["sha"][:9]))
            else:
                code = 1
                log("FAILED %s: %s" % (br, r["reason"]))
        n_ok = sum(b.results[br]["status"] == "merged" for br in group)
        log("batch: branches=%s result=%d merged, %d failed suite_runs=%d minutes=%.1f" % (
            ",".join(group), n_ok, len(group) - n_ok, b.runs, (time.time() - t0) / 60.0))
    if not results:
        log("nothing to integrate")
    return finish(results, code)


def run_all(repo, args, lab, log, finish):
    if getattr(args, "trial", False) and not args.dry_run:
        fin = finish

        def finish(results, code):  # noqa: F811 - wrap: requeue/mark after the run, then report
            requeue_trial_failures(repo, args, lab, results, log)
            return fin(results, code)
    if args.batch > 1 and not args.dry_run:
        return run_batches(repo, args, lab, log, finish)
    results, code = [], 0
    for br in selected(repo, args):
        tip = out(repo, "rev-parse", "--short=9", br)
        if args.dry_run:
            results.append({"branch": br, "tip": tip, "status": "would-merge", "sha": "", "reason": ""})
            log("would merge %s (%s)" % (br, tip))
            continue
        if already_failed(lab, br, tip):
            results.append({"branch": br, "tip": tip, "status": "skipped", "sha": "",
                            "reason": "already failed at this tip"})
            log("skip %s: already failed at tip %s" % (br, tip))
            continue
        r = integrate_one(repo, args.target, br, tip, args, lab, log)
        results.append(r)
        if r["status"] == "merged":
            log("merged %s -> %s %s" % (br, args.target, r["sha"][:9]))
        else:
            code = 1
            log("FAILED %s: %s" % (br, r["reason"]))
    if not results:
        log("nothing to integrate")
    return finish(results, code)


if __name__ == "__main__":
    sys.exit(main())
