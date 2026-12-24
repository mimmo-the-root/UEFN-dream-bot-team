#!/usr/bin/env python3
"""tools/mcp_queue.py - one executor for MCP jobs, in seq order, with restart recovery (T-188).

Queue folders are Claude/relay/mcpq/{pending,running,done,failed}. A crash leaves a job in
running; the next executor start puts it back at the front of pending. Only the executor
calls the editor, one job at a time, inside the mcp_slots limiter when it is enabled.
"""
import argparse
import contextlib
import datetime
import importlib.util
import json
import os
import sys
import tempfile
import time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMAT = 1
STATES = ("pending", "running", "done", "failed", "parked")
FOLDERS = ("pending", "running", "done", "failed")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import mcp_battery as B
except ImportError:
    B = None


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure(root):
    paths = {name: os.path.join(root, name) for name in FOLDERS}
    for path in paths.values():
        os.makedirs(path, exist_ok=True)
    return paths


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(tmp, path)
    return path


def read_job(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        return None, "cannot read job: %s" % exc
    if not isinstance(data, dict):
        return None, "job must be an object"
    if data.get("format") != FORMAT:
        return None, "unsupported queue format: %r" % data.get("format")
    return data, ""


def validate_job(job):
    errors = []
    if job.get("format") != FORMAT:
        errors.append("format must be %d" % FORMAT)
    for field in ("id", "lane", "package", "model", "manifest"):
        if not str(job.get(field) or "").strip():
            errors.append("missing %s" % field)
    try:
        seq = int(job.get("seq", -1))
        if seq < 0:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("seq must be a non-negative integer")
    if job.get("state", "pending") not in STATES:
        errors.append("unknown state: %s" % job.get("state"))
    return errors


def job_name(job):
    seq = int(job.get("seq") or 0)
    lane = "".join(ch if ch.isalnum() else "-" for ch in str(job.get("lane") or "lane")).strip("-") or "lane"
    package = "".join(ch if ch.isalnum() else "-" for ch in str(job.get("package") or "pkg")).strip("-") or "pkg"
    return "%06d-%s-%s.json" % (seq, lane, package)


def next_seq(root):
    used = []
    for folder in FOLDERS:
        for path in os.listdir(os.path.join(root, folder)):
            if not path.endswith(".json"):
                continue
            job, error = read_job(os.path.join(root, folder, path))
            if not error and job is not None:
                try:
                    used.append(int(job.get("seq") or 0))
                except (TypeError, ValueError):
                    pass
    return (max(used) + 1) if used else 0


def enqueue(root, job, now=None):
    folders = ensure(root)
    payload = dict(job or {})
    payload["format"] = FORMAT
    payload.setdefault("created", now or now_iso())
    payload.setdefault("state", "pending")
    payload.setdefault("seq", next_seq(root))
    payload.setdefault("id", "q-%06d" % int(payload["seq"]))
    errors = validate_job(payload)
    if errors:
        raise ValueError("; ".join(errors))
    name = job_name(payload)
    path = folders["pending"] if payload["state"] == "pending" else folders["failed"]
    write_json(os.path.join(path, name), payload)
    return os.path.join(path, name)


def _files(root, folder):
    ensure(root)
    base = os.path.join(root, folder)
    return sorted((p for p in os.listdir(base) if p.endswith(".json")), key=lambda p: (p[:6], p))


def pending(root):
    rows = []
    for name in _files(root, "pending"):
        source = os.path.join(root, "pending", name)
        job, error = read_job(source)
        if error:
            fail_name(root, name, source, error)
            continue
        if job is not None:
            rows.append((name, job))
    return sorted(rows, key=lambda pair: (int(pair[1].get("seq") or 0), pair[0]))


def recover(root):
    folders = ensure(root)
    moved = []
    for name in _files(root, "running"):
        job, error = read_job(os.path.join(folders["running"], name))
        if error:
            fail_name(root, name, os.path.join(folders["running"], name), error)
            continue
        job["state"] = "pending"
        write_json(os.path.join(folders["pending"], name), job)
        os.replace(os.path.join(folders["running"], name), os.path.join(folders["running"], name + ".recovered"))
        os.replace(os.path.join(folders["running"], name + ".recovered"), os.path.join(folders["pending"], name))
        moved.append(name)
    return moved


def fail_name(root, name, source, reason):
    folders = ensure(root)
    target = os.path.join(folders["failed"], name)
    if os.path.abspath(source) != os.path.abspath(target) and os.path.exists(source):
        os.replace(source, target)
    with open(target + ".reason.txt", "w", encoding="utf-8", newline="\n") as handle:
        handle.write(str(reason).strip() + "\n")
    return target


def fail_job(root, name, job, reason):
    folders = ensure(root)
    job["state"] = "failed"
    source = os.path.join(folders["running"], name)
    if not os.path.exists(source):
        source = os.path.join(folders["pending"], name)
    write_json(source, job)
    return fail_name(root, name, source, reason)


def token_path(job, root):
    explicit = str(job.get("token_ledger") or "")
    if explicit:
        return explicit
    base = os.path.abspath(root)
    if os.path.basename(base) == "mcpq":
        base = os.path.dirname(os.path.dirname(base))
    return os.path.join(base, "logs", "mcp-lane-tokens.jsonl")


def token_row(job, summary, now=None):
    stamp = now or now_iso()
    if isinstance(stamp, datetime.datetime):
        stamp = stamp.astimezone(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    day = stamp[:10]
    provider, sep, model = str(job.get("model") or "").partition("/")
    if not sep:
        provider, model = str(job.get("model") or ""), "unknown"
    declared = job.get("tokens") if isinstance(job.get("tokens"), dict) else {}
    declared_in = declared.get("tokens_in", declared.get("in"))
    declared_out = declared.get("tokens_out", declared.get("out"))
    estimated = declared_in is None and declared_out is None
    if estimated:
        chars = int(summary.get("chars") or 0) if isinstance(summary, dict) else 0
        tin, tout = 0, chars
    else:
        tin, tout = int(declared_in or 0), int(declared_out or 0)
    return {"src": "mcp_lane", "free": True, "day": day, "ts": stamp,
            "provider": provider, "model": model, "package": str(job.get("package") or ""),
            "lane": str(job.get("lane") or ""), "tokens_in": tin, "tokens_out": tout,
            "estimated": estimated}


def append_token(row, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    return path


def record_probe(path, provider, model, tokens_in=0, tokens_out=0, now=None):
    stamp = now or now_iso()
    return append_token({"src": "mcp_lane", "free": True, "day": stamp[:10], "ts": stamp,
                         "provider": str(provider), "model": str(model), "package": "",
                         "lane": "keeper", "tokens_in": int(tokens_in or 0), "tokens_out": int(tokens_out or 0),
                         "estimated": False}, path)


def _slot_helper(hooks=None):
    folder = hooks or os.path.join(ROOT, "project-template", "Claude", "hooks")
    path = os.path.join(folder, "mcp_slots.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("queue_mcp_slots", path)
    if not spec or not spec.loader:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module if hasattr(module, "acquire_slot") and hasattr(module, "release_slot") else None


def _retire_stale_lock(path):
    """Remove a stale executor lock; when removal is denied, rename it aside instead of spinning."""
    try:
        os.unlink(path)
        return True
    except OSError:
        stamp = int(time.time())
        stale = "%s.stale-%d" % (path, stamp)
        n = 1
        while os.path.exists(stale):
            stale = "%s.stale-%d-%d" % (path, stamp, n)
            n += 1
        try:
            os.rename(path, stale)
        except OSError:
            return False
        print(_msg("mcp_queue.executor_lock_could_not_be") % os.path.basename(stale), flush=True)
        return True


@contextlib.contextmanager
def executor_lock(root, timeout=3600):
    ensure(root)
    path = os.path.join(root, "executor.lock")
    deadline = time.time() + max(0, timeout)
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(now_iso() + "\n")
            break
        except FileExistsError:
            try:
                age = time.time() - os.path.getmtime(path)
            except OSError:
                age = 0
            if age > timeout:
                if not _retire_stale_lock(path) and time.time() >= deadline:
                    raise TimeoutError("another executor holds %s" % path)
                time.sleep(0.1)
                continue
            if time.time() >= deadline:
                raise TimeoutError("another executor holds %s" % path)
            time.sleep(0.1)
    try:
        yield path
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def _battery(job, call, out_dir, scratch_level):
    if B is None:
        raise RuntimeError("mcp_battery is unavailable")
    manifest = str(job.get("manifest") or "")
    if not os.path.isfile(manifest):
        raise ValueError("manifest not found: %s" % manifest)
    return B.run(manifest, out_dir, call=call, scratch_level=scratch_level)


def _run_next_unlocked(root, call, out=None, slots=None, hooks=None, verify_project=None,
                       token_ledger=None, now=None):
    folders = ensure(root)
    queue = pending(root)
    if not queue:
        return None
    name, job = queue[0]
    source = os.path.join(folders["pending"], name)
    running = os.path.join(folders["running"], name)
    os.replace(source, running)
    if job.get("state") != "pending":
        return fail_job(root, name, job, "job state is %s, not pending" % job.get("state"))
    if job.get("writes") and verify_project is not None and not verify_project(job):
        return fail_job(root, name, job, "editor project was not verified for a write job")
    out_dir = out or os.path.join(folders["done"], os.path.splitext(name)[0] + "-results")
    started = now or now_iso()
    use_slots = bool(os.environ.get("UEFN_MCP_SLOTS")) if slots is None else bool(slots)
    helper = _slot_helper(hooks or job.get("hooks")) if use_slots else None
    if use_slots and helper is None:
        return fail_job(root, name, job, "mcp_slots helper not found")
    slot_started = time.time()
    ok = True
    if helper:
        helper.acquire_slot(str(job.get("lane") or "mcpq"), timeout=300)
    try:
        summary = _battery(job, call, out_dir, bool(job.get("scratch_level")))
    except Exception as exc:
        ok = False
        summary = {"error": str(exc), "counts": {}, "chars": 0, "results": []}
    finally:
        if helper:
            helper.release_slot(ok=ok, took_ms=int((time.time() - slot_started) * 1000),
                                tool=str(job.get("lane") or "mcpq"))
    finished = now_iso()
    if not ok:
        return fail_job(root, name, job, summary["error"])
    job["state"] = "done"
    write_json(running, job)
    os.replace(running, os.path.join(folders["done"], name))
    counts = summary.get("counts") or {}
    result = {"id": job.get("id"), "state": "done", "ok": int(counts.get("ok") or 0),
              "no_answer": int(counts.get("no_answer") or 0), "rejected": int(counts.get("rejected") or 0),
              "started": started, "finished": finished, "lane": job.get("lane"),
              "package": job.get("package"), "manifest": job.get("manifest"),
              "out": os.path.abspath(out_dir), "summary": summary}
    write_json(os.path.join(folders["done"], name + ".result.json"), result)
    row = token_row(job, summary, datetime.datetime.fromisoformat(finished.replace("Z", "+00:00")))
    append_token(row, token_ledger or token_path(job, root))
    return result


def run_next(root, call, **kwargs):
    with executor_lock(root):
        return _run_next_unlocked(root, call, **kwargs)


def run_all(root, call, limit=None, **kwargs):
    results = []
    with executor_lock(root):
        while limit is None or len(results) < limit:
            result = _run_next_unlocked(root, call, **kwargs)
            if result is None:
                break
            results.append(result)
    return results


def list_results(root):
    rows = []
    for name in _files(root, "done"):
        if not name.endswith(".result.json"):
            continue
        try:
            with open(os.path.join(root, "done", name), encoding="utf-8") as handle:
                row = json.load(handle)
        except (OSError, ValueError):
            continue
        if isinstance(row, dict) and row.get("state") == "done":
            rows.append(row)
    return sorted(rows, key=lambda row: (row.get("started", ""), row.get("id", "")))


def cli(argv=None):
    parser = argparse.ArgumentParser(description="Run queued MCP manifests with one executor")
    parser.add_argument("--root", required=True)
    parser.add_argument("--runner")
    parser.add_argument("--hooks")
    parser.add_argument("--out")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--slots", action="store_true")
    args = parser.parse_args(argv)
    if B is None:
        print(_msg("mcp_queue.mcp_battery_is_unavailable"))
        return 1
    try:
        call = B.load_call(args.runner, args.hooks)
        kwargs = {"out": args.out, "slots": args.slots or None, "hooks": args.hooks}
        results = run_all(args.root, call, **kwargs) if args.all else [run_next(args.root, call, **kwargs)]
        for result in results:
            if result:
                print(json.dumps({k: result[k] for k in ("id", "state", "ok", "no_answer", "rejected")}, sort_keys=True))
        return 0
    except Exception as exc:
        print(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(cli())
