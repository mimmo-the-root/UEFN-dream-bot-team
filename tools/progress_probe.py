#!/usr/bin/env python3
"""The planner's own liveness check, built on OUTCOMES (not heartbeats, not the shape of the queue).

The verdict is PER WORKER (cod, opencode; a package names its worker in its "worker:" line, default cod). Work is "waiting" when relay/inbox or relay/running holds a package. Something "moved" when any of these changed since the last probe:
the newest ts and tail of logs/cod-activity.jsonl (never its line count: that file is capped at 2000 rows), the worker's relay/lease
cursor (moved_at / calls), new rows in logs/progress.jsonl, growth of logs/opencode-run.log, the tips of the r1/* branches or the
release branch, or the number of result files in relay/outbox. Waiting and not moved for stall_min minutes = STALLED.
With --apply a stall asks relay_lease._requeue() to move packages (one mover, with claim grace and attempt limits), and writes ONE
line for the owner in plan/PROBLEMS-FROM-COD.md per stall. Never kills a process, never pushes.

Usage: python tools/progress_probe.py --lab LAB --repo REPO [--stall-min 10] [--apply]   (prints one JSON line)
"""
import argparse, hashlib, importlib.util, json, os, re, shutil, subprocess, sys, time

HOOKS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "project-template", "Claude", "hooks"))
GRACE_SEC = 10 * 60


def _activity_sig(path):
    """Newest row ts + hash of the tail: a capped or rotated file still changes when new rows arrive."""
    try:
        with open(path, "rb") as f:
            tail = f.readlines()[-20:]
    except OSError:
        return ""
    if not tail:
        return ""
    newest = ""
    for raw in reversed(tail):
        try:
            row = json.loads(raw.decode("utf-8", "replace"))
        except (ValueError, AttributeError):
            continue
        if isinstance(row, dict) and row.get("ts") not in (None, ""):
            newest = str(row["ts"])
            break
    return "%s:%s" % (newest, hashlib.sha1(b"".join(tail)).hexdigest())


def _lease_module(lab):
    """The lab's relay_lease when it has one, else this checkout's (pkg-493 reads lab hooks the same way)."""
    path = os.path.join(lab, "hooks", "relay_lease.py")
    if not os.path.isfile(path):
        path = os.path.join(HOOKS, "relay_lease.py")
    try:
        spec = importlib.util.spec_from_file_location("probe_relay_lease_" + str(abs(hash(path))), path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def _lease_sigs(lab):
    """Signature per worker of every lease cursor (moved_at / calls), so a capped activity file is not the only signal."""
    out = {w: [] for w in WORKERS}
    try:
        names = sorted(n for n in os.listdir(os.path.join(lab, "relay", "lease")) if n.endswith(".json"))
    except OSError:
        return {w: "" for w in WORKERS}
    for name in names:
        lease = _read_json(os.path.join(lab, "relay", "lease", name))
        worker = str(lease.get("worker", "cod")).lower()
        if worker not in out:
            continue
        cur = lease.get("cursor") or {}
        moved_at, calls = str(cur.get("moved_at", "")), str(cur.get("calls", ""))
        if not moved_at and calls in ("", "0"):
            continue   # a requeue receipt is not worker movement; a fresh claim has moved_at
        out[worker].append((os.path.splitext(name)[0], moved_at, calls))
    return {w: hashlib.sha1(json.dumps(rows, sort_keys=True).encode()).hexdigest() if rows else ""
            for w, rows in out.items()}


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _grace_for(lease, worker, mod):
    """Claim grace from the lease's own ttl (fallback: the worker limit), never shorter than 10 minutes."""
    try:
        ttl = float(lease.get("lease_until", 0)) - float(lease.get("claimed_at", 0))
    except (TypeError, ValueError):
        ttl = 0
    if ttl <= 0 and mod is not None:
        try:
            ttl = float(mod.limit_min(worker)) * 60
        except Exception:
            ttl = 0
    return max(GRACE_SEC, ttl)


def _size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def _count(d, suffix=None):
    try:
        names = [n for n in os.listdir(d) if not n.startswith(".")]
    except OSError:
        return 0
    return len([n for n in names if not suffix or n.endswith(suffix)])


def _git_tips(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads/r1", "refs/heads/release"],
                             capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""
    return hashlib.sha1(out.encode()).hexdigest()


WORKERS = ("cod", "opencode")
# Own signals per worker. git tips and result counts are global (the orchestrator merges and writes them): they are reported in
# "moved" but never count as movement of a worker, which is what used to hide an idle worker.
OWN = {"cod": ("cod_rows", "progress_cod", "lease_cod"),
       "opencode": ("oc_log", "oc_poll", "progress_opencode", "lease_opencode")}


def _progress_rows(path):
    """Rows of progress.jsonl per worker (a row without a worker field counts for nobody)."""
    n = {w: 0 for w in WORKERS}
    try:
        with open(path, "rb") as f:
            for raw in f:
                try:
                    w = str(json.loads(raw.decode("utf-8", "replace")).get("worker", "")).lower()
                except (ValueError, AttributeError):
                    continue
                if w in n:
                    n[w] += 1
    except OSError:
        pass
    return n


def _last_poll(lab):
    try:
        with open(os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md"), encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("last_poll:"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return ""


def _pkg_worker(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.lower().startswith("worker:"):
                    w = line.split(":", 1)[1].strip().lower()
                    return w if w in WORKERS else "cod"
    except OSError:
        pass
    return "cod"


def _waiting(lab):
    """{worker: [(sub, name), ...]} for every package in inbox/running."""
    out = {w: [] for w in WORKERS}
    for sub in ("inbox", "running"):
        d = os.path.join(lab, "relay", sub)
        try:
            names = sorted(n for n in os.listdir(d) if n.endswith(".md") and not n.startswith("."))
        except OSError:
            continue
        for n in names:
            out[_pkg_worker(os.path.join(d, n))].append((sub, n))
    return out


_ERR = re.compile(r"START FAILED|Traceback|Error|rc=(?!0\b)\d+")


def _errors(lab, tail=40):
    """Newest error line in the last `tail` lines of logs/watchdog.log and logs/pipeline-guardian.log ("" if none).
    The newest is taken from the log file written last."""
    found = []
    for name in ("watchdog.log", "pipeline-guardian.log"):
        path = os.path.join(lab, "logs", name)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-tail:]
            mt = os.path.getmtime(path)
        except OSError:
            continue
        hit = [ln.strip() for ln in lines if _ERR.search(ln)]
        if hit:
            found.append((mt, hit[-1]))
    return max(found)[1] if found else ""


def fingerprint(lab, repo):
    logs = os.path.join(lab, "logs")
    prog = _progress_rows(os.path.join(logs, "progress.jsonl"))
    leases = _lease_sigs(lab)
    return {"cod_rows": _activity_sig(os.path.join(logs, "cod-activity.jsonl")),
            "progress_cod": prog["cod"], "progress_opencode": prog["opencode"],
            "lease_cod": leases["cod"], "lease_opencode": leases["opencode"],
            "oc_log": _size(os.path.join(logs, "opencode-run.log")),
            "oc_poll": _last_poll(lab),
            "results": _count(os.path.join(lab, "relay", "outbox"), ".result.md"),
            "git": _git_tips(repo)}


def _hot_age_min(lab, now):
    path = os.path.join(lab, "plan", "HOT.md")
    try:
        return max(0.0, (now - os.path.getmtime(path)) / 60.0)
    except OSError:
        return None


def probe(lab, repo, now=None, stall_min=10, apply=False):
    now = time.time() if now is None else now
    state_path = os.path.join(lab, "logs", "probe-state.json")
    try:
        with open(state_path, encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    fp = fingerprint(lab, repo)
    old = st.get("fp")
    moved = sorted(k for k in fp if old is not None and fp[k] != old.get(k))
    waiting = _waiting(lab)
    wst = st.setdefault("workers", {})
    workers = {}
    for w in WORKERS:
        s = wst.setdefault(w, {})
        own = [k for k in moved if k in OWN[w]]
        if old is None or own or "last_move" not in s:
            s["last_move"] = now
            s["alerted"] = False
        quiet = (now - float(s["last_move"])) / 60.0
        n = len(waiting[w])
        v = "IDLE" if not n else ("STALLED" if quiet >= stall_min else "OK")
        workers[w] = {"verdict": v, "waiting": n, "moved": own, "quiet_min": round(quiet, 1)}
    verdicts = [x["verdict"] for x in workers.values()]
    verdict = "STALLED" if "STALLED" in verdicts else ("OK" if "OK" in verdicts else "IDLE")
    hot_age = _hot_age_min(lab, now)
    hot_stale = hot_age is not None and hot_age > 15
    res = {"verdict": verdict, "waiting": sum(len(v) for v in waiting.values()), "moved": moved,
           "quiet_min": max([x["quiet_min"] for x in workers.values() if x["verdict"] != "IDLE"] or [0.0]),
           "workers": workers, "requeued": [], "hot_age_min": (round(hot_age, 1) if hot_age is not None else None), "hot_stale": hot_stale}
    if apply:
        lease_mod = _lease_module(lab)
        for w in WORKERS:
            if workers[w]["verdict"] != "STALLED":
                continue
            mine = []
            for sub, n in waiting[w]:
                if sub != "running" or lease_mod is None or lease_mod._has_result(lab, n):
                    continue
                lease = lease_mod.read_lease(lab, n)
                try:
                    claimed = float((lease or {}).get("claimed_at", 0) or 0)
                except (TypeError, ValueError):
                    claimed = 0.0
                if claimed and now - claimed < _grace_for(lease, w, lease_mod):
                    continue   # a just-claimed package gets its grace period, no matter how quiet the logs are
                lease_mod._requeue(lab, n, lease, now, "probe stall %d min" % int(workers[w]["quiet_min"]))
                mine.append(n)
            res["requeued"] += mine
            if not wst[w].get("alerted"):
                wst[w]["alerted"] = True
                line = "%s | probe | worker %s: no activity for %d min while %d package(s) wait; requeued: %s | planner restarts the wake | NONE\n" % (
                    time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), w, int(workers[w]["quiet_min"]), workers[w]["waiting"], ",".join(mine) or "-")
                try:
                    with open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), "a", encoding="utf-8", newline="") as f:
                        f.write(line)
                except OSError:
                    pass
    err = _errors(lab)
    res["errors"] = err
    if apply and err:
        # the same error text on 2 probe cycles in a row is real: one owner line, once
        if st.get("last_error") == err and st.get("error_written") != err:
            st["error_written"] = err
            line = "%s | probe | component error repeated: %s | planner reads the log and fixes the component | NONE\n" % (
                time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), err[:300])
            try:
                with open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), "a", encoding="utf-8", newline="") as f:
                    f.write(line)
            except OSError:
                pass
    if apply and hot_age is not None and hot_age > 15 and st.get("hot_alerted") != "stale":
        st["hot_alerted"] = "stale"
        line = "%s | probe | HOT.md stale: %.1f min old (>15) while guardian should refresh it | planner runs hot_update.py / checks pipeline guardian | NONE\n" % (
            time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), hot_age)
        try:
            with open(os.path.join(lab, "plan", "PROBLEMS-FROM-COD.md"), "a", encoding="utf-8", newline="") as f:
                f.write(line)
        except OSError:
            pass
    if hot_age is not None and hot_age <= 15:
        st["hot_alerted"] = ""
    st["last_error"] = err
    st["fp"] = fp
    try:
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(st, f)
    except OSError:
        pass
    return res

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--stall-min", type=int, default=10)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    print(json.dumps(probe(a.lab, a.repo, stall_min=a.stall_min, apply=a.apply)))
    res = probe(a.lab, a.repo, stall_min=a.stall_min, apply=a.apply)
    print(json.dumps(res))   # the verdict line carries "errors": the newest crash line, "" when none
    return 0


if __name__ == "__main__":
    sys.exit(main())
