#!/usr/bin/env python3
"""HOT.md cache (T-209/T-297): the one-page plan a forgetful worker reads first.

Writes Claude/plan/HOT.md (at most 40 lines) from plan.json, relay_plan.py and
Claude/logs/task-status.log: one thing to do now per worker, blockers, the last
five closed tasks, the rules in force and open questions. Read by brain_brief.py
at every Cod turn and by OpenCode at every relay poll. No model, no network, no
writes outside the lab's plan folder.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

MAX_LINES = 40
RULES = ("Work alone, no owner questions; no push/publish/bump/delete; LF endings and temp-dir tests; "
         "tests green before commit; gate stays pending until the planner.")


def lab_dir(args=None):
    """The lab's Claude folder: --lab, then CLAUDE_PROJECT_DIR, then cwd."""
    if args is not None and getattr(args, "lab", None):
        return Path(args.lab).expanduser().resolve()
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        p = Path(env).expanduser().resolve()
        return p if p.name.lower() == "claude" else p / "Claude"
    cwd = Path.cwd().resolve()
    return cwd if cwd.name.lower() == "claude" else cwd / "Claude"


def text(path, limit=400000):
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def clip(value, width=90):
    s = " ".join(str(value).split())
    return s if len(s) <= width else s[:width - 3] + "..."


def dedupe(items):
    seen, out = set(), []
    for item in items:
        key = str(item)
        if key not in seen:
            seen.add(key)
            out.append(key)
    return out


def read_json(lab):
    for path in (lab / "plan.json", lab / "plan" / "plan.json", lab.parent / "plan.json"):
        if path.is_file():
            try:
                data = json.loads(text(path, 2000000))
                if isinstance(data, dict):
                    return data
            except ValueError:
                pass
    return {}


def scan_relay(lab, worker="cod"):
    """Fallback when relay_plan.py is not installed: the same mailbox facts, read directly."""
    relay = lab / "relay"

    def names(sub):
        folder = relay / sub
        return sorted(f.name for f in folder.glob("*.md")) if folder.is_dir() else []

    def field(name, key, sub):
        m = re.search(r"^%s:\s*(.*)$" % key, text(relay / sub / name, 4000), re.M | re.I)
        return m.group(1).strip().lower() if m else ""

    done = {n.split("-")[0] for n in names("outbox") if n.endswith(".result.md")}
    close, active, start, run_now = [], [], [], None
    for name in names("running"):
        if field(name, "worker", "running") not in ("", worker):
            continue
        (close if name.split("-")[0] in done else active).append(name)
    for name in names("inbox"):
        if field(name, "worker", "inbox") not in ("", worker):
            continue
        if field(name, "parallel", "inbox") == "yes":
            start.append(name)
        elif run_now is None:
            run_now = name
    return {"close": close, "active": active, "start": start, "run_now": run_now,
            "waiting": [], "worker": worker}


def relay_plan(lab, worker="cod"):
    """Prefer the installed relay_plan.py; its JSON is the source of truth for the next package."""
    script = None
    for path in (lab / "hooks" / "relay_plan.py", Path(__file__).resolve().parent / "relay_plan.py"):
        if path.is_file():
            script = path
            break
    if script:
        try:
            r = subprocess.run([sys.executable, str(script), "--worker", worker],
                               cwd=str(lab.parent), capture_output=True, text=True,
                               timeout=15, encoding="utf-8", errors="replace")
            payloads = [ln for ln in (r.stdout or "").splitlines() if ln.strip().startswith("{")]
            if payloads:
                data = json.loads(payloads[-1])
                if isinstance(data, dict):
                    return data
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return scan_relay(lab, worker)


def _running_names(lab):
    relay = lab / "relay" / "running"
    return sorted(p.name for p in relay.glob("*.md")) if relay.is_dir() else []


def next_action(plan):
    for key in ("close", "run_now", "start", "active"):
        value = plan.get(key)
        if isinstance(value, list) and value:
            return "%s %s" % (key, value[0])
        if isinstance(value, str) and value:
            return "%s %s" % (key, value)
    waiting = plan.get("waiting") or []
    if waiting:
        return "waiting %s" % waiting[0]
    return "none"


def in_flight(lab):
    """Tasks in flight = relay/running only (never inbox)."""
    return _running_names(lab)[:8] or ["none"]


def blockers(plan, relay):
    out = []
    for item in plan.get("items", []):
        status = str(item.get("status", ""))
        if status.lower().startswith("blocked"):
            out.append("%s: %s" % (item.get("id", "?"), status.split(" - ", 1)[-1]))
    out += [str(w) for w in (relay.get("waiting") or [])[:2]]
    return dedupe(out)[:3] or ["none"]


def task_titles(lab):
    titles = {}
    path = lab / "docs" / "ROADMAP.md"
    for line in text(path).splitlines():
        if not line.startswith("| T-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and re.match(r"^T-\d+$", cells[0]):
            titles[cells[0]] = cells[1]
    return titles


def last_closed(lab):
    closed = []
    for line in text(lab / "logs" / "task-status.log").splitlines()[-600:]:
        m = re.search(r"\b(T-\d{3,4})\s*->\s*Done\b", line)
        if m and m.group(1) not in closed:
            closed.append(m.group(1))
    titles = task_titles(lab)
    out = []
    for tid in closed[-5:]:
        title = titles.get(tid)
        out.append("%s - %s" % (tid, title) if title else tid)
    return out or ["none"]


def open_questions(lab, plan):
    out = []
    for item in plan.get("items", []):
        if item.get("needs_owner") and not str(item.get("status", "")).lower().startswith("done"):
            out.append("%s: owner step pending" % item.get("id", "?"))
    for line in text(lab / "plan" / "NUDGE.md").splitlines():
        stripped = line.strip()
        if stripped.startswith(("QUESTION:", "OPEN:")):
            out.append(stripped)
    return dedupe(out)[:3] or ["none"]


def _kit_version(lab):
    for path in (lab / "KIT-VERSION", lab.parent / "KIT-VERSION", lab / "Claude" / "KIT-VERSION"):
        v = text(path).strip()
        if v:
            return v.splitlines()[0].strip()
    return ""


def _release_from_branch(lab):
    try:
        r = subprocess.run(["git", "branch", "--show-current"], cwd=str(lab.parent),
                           capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
        branch = (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        branch = ""
    m = re.search(r"(\d+\.\d+\.\d+)", branch)
    if m:
        return branch, m.group(1)
    m = re.search(r"release/([A-Za-z0-9._-]+)", branch)
    return branch, (m.group(1) if m else "")


def _roadmap_release(lab):
    """Current active release label from ROADMAP (e.g. P0-R20)."""
    roadmap = text(lab / "docs" / "ROADMAP.md")
    m = re.search(r"\|\s*(PH-\d+[^|]*?)\s*\|\s*Active\s*\|", roadmap)
    phase = m.group(1).strip() if m else ""
    # Prefer explicit release id in active task rows (P0-R20, P1-R2).
    rels = re.findall(r"\|\s*(P\d+-R\d+)\s*\|", roadmap)
    rel = rels[-1] if rels else ""
    if rel and phase:
        return "%s / %s" % (rel, phase)
    return rel or phase


def release_label(lab):
    branch, version = _release_from_branch(lab)
    kit = _kit_version(lab)
    version = version or kit
    rel = _roadmap_release(lab)
    if version and rel:
        return "%s / %s" % (version, rel)
    if version:
        return version
    if rel:
        return rel
    # Fallback to orchestrator/NUDGE only when live release info is missing.
    found = re.findall(r"release=(\S+)", text(lab / "logs" / "orchestrator.log")[-20000:])
    if found:
        return found[-1]
    for line in text(lab / "plan" / "NUDGE.md").splitlines():
        stripped = line.strip()
        if stripped.startswith("Release:"):
            v = stripped.split(":", 1)[1].strip()
            if v:
                return v
    return "unknown"


def nudge_info(lab):
    release, decision = release_label(lab), ""
    decided = [ln.split("DECISION:", 1)[1].strip() for ln in text(lab / "plan" / "FEEDBACK-FROM-COD.md").splitlines() if "DECISION:" in ln]
    if decided:
        decision = decided[-1]
    for line in text(lab / "plan" / "NUDGE.md").splitlines():
        stripped = line.strip()
        if stripped.startswith("DECISION:") and not decision:
            decision = stripped[len("DECISION:"):].strip()
    return release, decision


def worker_do_now(lab, worker, label):
    plan = relay_plan(lab, worker)
    return "DO NOW %s: %s" % (label, next_action(plan))


def hot_age_minutes(lab):
    hot = lab / "plan" / "HOT.md"
    if not hot.exists():
        return None
    try:
        return (time.time() - hot.stat().st_mtime) / 60.0
    except OSError:
        return None


def build_lines(lab):
    plan = read_json(lab)
    release, decision = nudge_info(lab)
    cod = relay_plan(lab, "cod")
    age = hot_age_minutes(lab)
    age_txt = "unknown" if age is None else "%.1f min" % age
    lines = [
        "# HOT.md - %s" % release,
        worker_do_now(lab, "cod", "Cod"),
        worker_do_now(lab, "opencode", "OpenCode"),
        "Tasks in flight: %s" % ", ".join(in_flight(lab)),
        "",
        "Blockers:",
    ]
    # blockers aggregate both workers' waiting reasons
    oc = relay_plan(lab, "opencode")
    all_waiting = list(cod.get("waiting") or []) + list(oc.get("waiting") or [])
    block_items = blockers(plan, cod)
    if block_items == ["none"] and all_waiting:
        block_items = dedupe([str(w) for w in all_waiting])[:3] or ["none"]
    lines += ["  - " + clip(item) for item in block_items]
    lines += ["", "Last 5 closed:"]
    lines += ["  - " + clip(item) for item in last_closed(lab)]
    lines += ["", "Rules in force:"]
    lines += ["  - " + clip(RULES)]
    lines += ["", "Open questions:"]
    lines += ["  - " + clip(item) for item in open_questions(lab, plan)]
    lines += ["", "Last decisions:"]
    lines += ["  - " + clip(decision) if decision else "  - none"]
    lines += ["", "Age: %s (refresh < 10 min while guardian runs)" % age_txt]
    return [clip(line, 180) for line in lines][:MAX_LINES]


def maybe_remove_stale_lab_hot(lab):
    """Remove stale lab-root HOT.md copy only if pkg 495 is not pending."""
    stale = lab / "HOT.md"
    if not stale.exists():
        return
    inbox = lab / "relay" / "inbox"
    running = lab / "relay" / "running"
    pending_495 = any(p.name.startswith("495-") for p in inbox.glob("495-*.md")) or any(p.name.startswith("495-") for p in running.glob("495-*.md"))
    if pending_495:
        return
    try:
        stale.unlink()
    except OSError:
        pass


def write_hot(lab):
    path = lab / "plan" / "HOT.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    maybe_remove_stale_lab_hot(lab)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(build_lines(lab)) + "\n")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Update HOT.md cache (max 40 lines)")
    parser.add_argument("--force", action="store_true", help="accepted for compatibility; the cache is always rebuilt")
    parser.add_argument("--lab", help="lab Claude folder (default: CLAUDE_PROJECT_DIR/Claude or cwd/Claude)")
    args = parser.parse_args(argv)
    return write_hot(lab_dir(args))


if __name__ == "__main__":
    raise SystemExit(main())
