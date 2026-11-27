#!/usr/bin/env python3
"""HOT.md cache (T-209): the one-page plan a forgetful worker reads first.

Writes Claude/plan/HOT.md (at most 40 lines) from plan.json, relay_plan.py and
Claude/logs/task-status.log: one thing to do now, blockers, the last five closed
tasks, the rules in force and open questions. Read by brain_brief.py at every
Cod turn and by OpenCode at every relay poll. No model, no network, no writes
outside the lab's plan folder.
"""
import argparse
import json
import os
import re
import subprocess
import sys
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


def scan_relay(lab):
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
        if field(name, "worker", "running") not in ("", "cod"):
            continue
        (close if name.split("-")[0] in done else active).append(name)
    for name in names("inbox"):
        if field(name, "worker", "inbox") not in ("", "cod"):
            continue
        if field(name, "parallel", "inbox") == "yes":
            start.append(name)
        elif run_now is None:
            run_now = name
    return {"close": close, "active": active, "start": start, "run_now": run_now,
            "waiting": [], "worker": "cod"}


def relay_plan(lab):
    """Prefer the installed relay_plan.py; its JSON is the source of truth for the next package."""
    script = None
    for path in (lab / "hooks" / "relay_plan.py", Path(__file__).resolve().parent / "relay_plan.py"):
        if path.is_file():
            script = path
            break
    if script:
        try:
            r = subprocess.run([sys.executable, str(script), "--worker", "cod"],
                               cwd=str(lab.parent), capture_output=True, text=True,
                               timeout=15, encoding="utf-8", errors="replace")
            payloads = [ln for ln in (r.stdout or "").splitlines() if ln.strip().startswith("{")]
            if payloads:
                data = json.loads(payloads[-1])
                if isinstance(data, dict):
                    return data
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return scan_relay(lab)


def next_action(plan):
    for key in ("close", "run_now", "start", "active"):
        value = plan.get(key)
        if isinstance(value, list) and value:
            return "%s %s" % (key, value[0])
        if isinstance(value, str) and value:
            return "%s %s" % (key, value)
    waiting = plan.get("waiting") or []
    return "waiting %s" % waiting[0] if waiting else "none (mailbox empty)"


def in_flight(plan, relay):
    items = []
    for item in plan.get("items", []):
        if str(item.get("status", "")).lower().startswith("in progress"):
            items.append(str(item.get("id", "?")))
    items += [str(n) for n in (relay.get("active") or []) if isinstance(n, str)]
    return dedupe(items)[:5] or ["none"]


def blockers(plan, relay):
    out = []
    for item in plan.get("items", []):
        status = str(item.get("status", ""))
        if status.lower().startswith("blocked"):
            out.append("%s: %s" % (item.get("id", "?"), status.split(" - ", 1)[-1]))
    out += [str(w) for w in (relay.get("waiting") or [])[:2]]
    return dedupe(out)[:3] or ["none"]


def last_closed(lab):
    closed = []
    for line in text(lab / "logs" / "task-status.log").splitlines()[-600:]:
        m = re.search(r"\b(T-\d{3,4})\s*->\s*Done\b", line)
        if m and m.group(1) not in closed:
            closed.append(m.group(1))
    return closed[-5:] or ["none"]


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


def nudge_info(lab):
    release, decision = "unknown", ""
    # Live sources first (owner 2026-11-25): the release the orchestrator works on and the last DECISION line Cod wrote.
    # plan/NUDGE.md is the old plan file nobody updates any more; it only fills what the live files do not know.
    import re
    found = re.findall(r"release=(\S+)", text(lab / "logs" / "orchestrator.log")[-20000:])
    if found:
        release = found[-1]
    decided = [ln.split("DECISION:", 1)[1].strip() for ln in text(lab / "plan" / "FEEDBACK-FROM-COD.md").splitlines() if "DECISION:" in ln]
    if decided:
        decision = decided[-1]
    for line in text(lab / "plan" / "NUDGE.md").splitlines():
        stripped = line.strip()
        if stripped.startswith("Release:") and release == "unknown":
            release = stripped.split(":", 1)[1].strip() or "unknown"
        if stripped.startswith("DECISION:") and not decision:
            decision = stripped[len("DECISION:"):].strip()
    return release, decision


def build_lines(lab):
    plan = read_json(lab)
    relay = relay_plan(lab)
    release, decision = nudge_info(lab)
    lines = [
        "# HOT.md - %s" % release,
        "DO NOW: %s" % next_action(relay),
        "Tasks in flight: %s" % ", ".join(in_flight(plan, relay)),
        "",
        "Blockers:",
    ]
    lines += ["  - " + clip(item) for item in blockers(plan, relay)]
    lines += ["", "Last 5 closed:"]
    lines += ["  - " + clip(item) for item in last_closed(lab)]
    lines += ["", "Rules in force:"]
    lines += ["  - " + clip(RULES)]
    lines += ["", "Open questions:"]
    lines += ["  - " + clip(item) for item in open_questions(lab, plan)]
    lines += ["", "Last decisions:"]
    lines += ["  - " + clip(decision) if decision else "  - none"]
    return [clip(line, 180) for line in lines][:MAX_LINES]


def write_hot(lab):
    path = lab / "plan" / "HOT.md"
    path.parent.mkdir(parents=True, exist_ok=True)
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
