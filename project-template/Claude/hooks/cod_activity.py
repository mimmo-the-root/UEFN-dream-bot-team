#!/usr/bin/env python3
"""Cod activity hook: appends one JSON line per event to Claude/logs/cod-activity.jsonl, so the watchdog (tools/watchdog.py)
and the planner can tell from FILES whether Cod is working, idle or blocked, without reading its terminal.

Line fields: time (local ISO seconds), ts (epoch), event, tool, ok (true/false), blocked (true/false), reason (first 200 chars,
only for a permission denial or classifier block), pkg (package id from env UEFN_PACKAGE_ID / COD_PACKAGE_ID / CLAUDE_PACKAGE_ID,
else the newest file in relay/running, else "").
The file is capped at 2000 lines (the newest are kept).

Claude Code events (checked against https://code.claude.com/docs/en/hooks, 33 events listed):
  Wire these (all exist): PostToolUse, PostToolUseFailure, Stop, SubagentStart, SubagentStop, Notification, PermissionDenied.
  T-853: a row made inside a sub-agent carries agent / agent_id (payload agent_type / agent_id), so it shows up when it starts.
  Events that do NOT exist and must not be wired: none of the six requested ones is missing.
  (PermissionRequest and StopFailure exist too but are not used here.)

Never fails, never blocks: every error is swallowed and the exit code is always 0. The only thing it prints is ONE
{"systemMessage": "[HH:MM:SS] START pkg ..."} line when a package starts (new package id, or 10 minutes of silence before) and
"[HH:MM:SS] STOP pkg ..." on Stop/SubagentStop, so the owner sees on the screen whether Cod is alive (owner 2026-11-25).
Set UEFN_COD_SAY=0 to silence the screen line only, UEFN_COD_ACTIVITY=0 to switch everything off. Stdlib only.
"""
import hashlib
import json
import os
import re
import sys
import subprocess
import time

try:
    import relay_lease
except Exception:   # the hook must never fail because the lease helper is missing
    relay_lease = None

CAP = 2000
BLOCK_WORDS = ("permission", "denied", "classifier", "blocked by", "not allowed", "auto mode", "was blocked", "refused by")


def lab_dir():
    d = os.environ.get("UEFN_LAB") or os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "Claude")
    return d


def _is_opencode(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for _ in range(14):
                ln = f.readline()
                if ln.lower().startswith("worker:"):
                    return ln.split(":", 1)[1].strip().lower() == "opencode"
    except OSError:
        pass
    return False


def worker_of(lab, pkg):
    """Which worker produced this call: explicit env marker (C2: UEFN_WORKER wins for headless wake; COD_WORKER/CLAUDE_WORKER fallback),
    else the running package's header."""
    for k in ("UEFN_WORKER", "COD_WORKER", "CLAUDE_WORKER"):
        v = (os.environ.get(k) or "").strip().lower()
        if v in ("cod", "opencode"):
            return v
    if pkg:
        for d in ("running", "inbox", "later", "done"):
            path = os.path.join(lab, "relay", d, pkg + ".md")
            if os.path.isfile(path):
                if relay_lease and hasattr(relay_lease, "_header_worker"):
                    return relay_lease._header_worker(path)
                return "opencode" if _is_opencode(path) else "cod"
    return "cod"


def package_id(lab):
    for k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID"):
        if os.environ.get(k):
            return os.environ[k][:80]
    # B-007 (T-696/T-698): the package id comes ONLY from the run env. The "newest file in running/" fallback was brought back by a
    # merge of older branches; it attributed another run's package to this row, so it stays out.
    return ""


def package_worker(lab, pkg):
    """C2: who produced this row. The env var wins (headless wake); the package header is the fallback."""
    worker = (os.environ.get("UEFN_WORKER") or "").strip().lower()
    if worker:
        return worker
    if pkg:
        for d in ("running", "inbox", "later", "done"):
            path = os.path.join(lab, "relay", d, pkg + ".md")
            if os.path.isfile(path):
                if relay_lease and hasattr(relay_lease, "_header_worker"):
                    return relay_lease._header_worker(path)
                return "opencode" if _is_opencode(path) else "cod"
    return "cod"


def text_of(v):

    if v is None:
        return ""
    if isinstance(v, str):
        return v
    try:
        return json.dumps(v, ensure_ascii=False)
    except Exception:
        return str(v)


def build_row(p, lab, now=None):
    now = time.time() if now is None else now
    ev = str(p.get("hook_event_name") or p.get("event") or "")
    tool = str(p.get("tool_name") or "")
    ok, blocked, reason = True, False, ""
    if ev == "PermissionDenied":
        ok, blocked = False, True
        reason = text_of(p.get("reason") or p.get("message") or p.get("error") or "permission denied")
    elif ev == "PostToolUseFailure":
        ok = False
        err = text_of(p.get("error") or p.get("tool_response"))
        reason = err   # always keep why a call failed (the first 200 characters are written); it was empty and nobody could tell why runs ended
        if any(w in err.lower() for w in BLOCK_WORDS):
            blocked = True
    elif ev == "PostToolUse":
        resp = p.get("tool_response")
        if isinstance(resp, dict) and (resp.get("is_error") or resp.get("error")):
            ok = False
            err = text_of(resp.get("error") or resp.get("content") or resp)
            if any(w in err.lower() for w in BLOCK_WORDS):
                blocked, reason = True, err
    elif ev == "Notification":
        msg = text_of(p.get("message"))
        if "permission" in msg.lower():
            reason = msg
    pkg = package_id(lab)
    row = {"time": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)), "ts": int(now), "event": ev, "tool": tool,
           "ok": ok, "blocked": blocked, "reason": " ".join(reason.split())[:200], "pkg": pkg,
           "worker": package_worker(lab, pkg)}
    # T-234/B-007: keep session/token so only the owning run renews its lease (HEAD behaviour).
    row["session"] = os.environ.get("CLAUDE_SESSION_ID", "")[:80]
    row["token"] = os.environ.get("UEFN_RUN_TOKEN", "")[:80]
    # which sub-agent / skill was used, so the Architecture page can show them live
    ti = p.get("tool_input") if isinstance(p.get("tool_input"), dict) else {}
    if ev == "PostToolUse" and tool in ("Task", "Agent") and ti.get("subagent_type"):
        row["agent"] = str(ti["subagent_type"])[:60]
    if p.get("agent_type"):   # T-853: SubagentStart, SubagentStop and every tool call made inside a sub-agent
        row["agent"] = str(p["agent_type"])[:60]
        row["agent_id"] = str(p.get("agent_id") or "")[:60]
    if ev == "PostToolUse" and tool == "Skill" and ti.get("skill"):
        row["skill"] = str(ti["skill"])[:80]
    return row


def append_capped(path, *new_rows, cap=CAP):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new_rows))
    with open(path, "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    if len(lines) > cap:
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(b"\n".join(lines[-cap:]) + b"\n")
        os.replace(tmp, path)


def buffer_path(path):
    """T-1049: waiting rows are kept in the user folder, so the project file changes at most once a minute."""
    key = hashlib.sha1(os.path.abspath(path).lower().encode("utf-8")).hexdigest()[:16]
    return os.path.join(os.path.expanduser("~"), ".claude", "kit-buffers", key + ".jsonl")


def add_row(path, row, batch=None):
    """Append at once for a failure, a block or any event that is not a successful tool call (a Stop writes all that waits);
    otherwise only when the file has not changed for `batch` seconds (KIT_BATCH_SECONDS, default 60)."""
    batch = float(os.environ.get("KIT_BATCH_SECONDS") or 60) if batch is None else batch
    waiting = buffer_path(path)
    try:
        fresh = time.time() - os.path.getmtime(path) < batch
    except OSError:
        fresh = False
    try:
        if fresh and row.get("event") == "PostToolUse" and row.get("ok"):
            os.makedirs(os.path.dirname(waiting), exist_ok=True)
            with open(waiting, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            return
        taken = "%s.%d" % (waiting, os.getpid())
        os.replace(waiting, taken)   # one process takes the waiting rows
        with open(taken, encoding="utf-8") as f:
            rows = [json.loads(x) for x in f if x.strip()]
        os.remove(taken)
    except (OSError, ValueError):
        rows = []
    append_capped(path, *(rows + [row]))


def last_row(path):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4096))
            lines = [x for x in f.read().split(b"\n") if x.strip()]
        return json.loads(lines[-1]) if lines else {}
    except Exception:
        return {}


def kit_commit(pkg):
    """Tip of branch r1/pkg-N in the kit repo named by UEFN_KIT_REPO (optional); '' when unknown."""
    repo = os.environ.get("UEFN_KIT_REPO")
    m = pkg and re.match(r"\d+", pkg)
    if not repo or not m:
        return ""
    try:
        r = subprocess.run(["git", "-C", repo, "rev-parse", "--short", "r1/pkg-" + m.group(0)], capture_output=True, text=True, timeout=3)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def renew_leases(lab, row):
    """T-234/B-007 + pkg-494 + C2 + pkg-506: a tool call is progress only for the run that owns the row. Stop/Notification events are not progress.
    A row without a run token never renews anything, so another session cannot keep a stale lease alive. Never raises.
    Cod packages renew their leases; OpenCode renews the oc-wake cursor AND its own running packages."""
    try:
        if not relay_lease or row.get("event") not in ("PostToolUse", "PostToolUseFailure"):
            return
        worker = row.get("worker", "cod")
        commit = kit_commit(row.get("pkg", "")) or None
        # Renew running packages for this worker (with token/session from HEAD when available)
        if worker == "opencode":
            # C2: also renew running packages for opencode (not just oc-wake)
            try:
                relay_lease.renew(lab, "oc-wake", worker="opencode", commit=commit, moved=True)
            except Exception:
                pass
            try:
                relay_lease.renew_running(lab, "opencode", commit=commit, cursor_moved=True)
            except Exception:
                pass
        else:
            # Cod: prefer token/session precision when present (from integrated)
            if row.get("token"):
                try:
                    relay_lease.renew_running(lab, worker, commit=commit, cursor_moved=True,
                                              token=row["token"], session=row.get("session") or None,
                                              pkg=row.get("pkg") or "")
                except TypeError:
                    # Fallback for older relay_lease without token/session params
                    relay_lease.renew_running(lab, worker, commit=commit, cursor_moved=True)
            # B-007: a Cod row without a run token never renews anything (another session must not keep a stale lease alive).
    except Exception:
        pass


def screen_line(prev, row):
    """The one line shown on the screen, or ''."""
    hhmmss = row["time"][11:19]
    pkg = row.get("pkg") or "-"
    if row["event"] in ("Stop", "SubagentStop"):
        return "[%s] STOP %s (%s)" % (hhmmss, pkg, "idle or finished" if row["event"] == "Stop" else "sub-agent done")
    if row["event"] in ("PostToolUse", "PostToolUseFailure"):
        if not prev or prev.get("pkg") != row.get("pkg") or row["ts"] - int(prev.get("ts") or 0) > 600:
            return "[%s] START %s" % (hhmmss, pkg)
    return ""


def main():
    try:
        if os.environ.get("UEFN_COD_ACTIVITY") == "0":
            return
        raw = sys.stdin.read()
        p = json.loads(raw) if raw.strip() else {}
        if not isinstance(p, dict) or not (p.get("hook_event_name") or p.get("event")):
            return
        lab = lab_dir()
        path = os.path.join(lab, "logs", "cod-activity.jsonl")
        prev = last_row(buffer_path(path)) or last_row(path)
        row = build_row(p, lab)
        add_row(path, row)
        renew_leases(lab, row)
        if os.environ.get("UEFN_COD_SAY") != "0":
            line = screen_line(prev, row)
            if line:
                sys.stdout.write(json.dumps({"systemMessage": line}) + "\n")
    except Exception:
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
