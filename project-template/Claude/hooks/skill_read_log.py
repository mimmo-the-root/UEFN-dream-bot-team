#!/usr/bin/env python3
"""PostToolUse hook: one local JSON line per Read of a SKILL.md, with the skill name and the track that read it."""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone


def norm_track(value):
    v = str(value or "").strip()
    if not v:
        return ""
    m = re.match(r"^(?:task-)?(T-\d+)$", v, re.I)
    if m:
        return "task-" + m.group(1).upper()
    m = re.search(r"(?:^|[^a-z0-9])(?:pkg-|cmd-)?(\d{3,}[a-z]?)(?:[^a-z0-9]|$)", v, re.I)
    return "cmd-" + m.group(1).lower() if m else ""


def track_key(claude_dir, p):
    meta = (p.get("metadata") or {}) if isinstance(p.get("metadata"), dict) else {}
    for v in (os.environ.get("CLAUDE_TRACK"), os.environ.get("CLAUDE_PACKAGE_ID"),
              os.environ.get("DREAM_PACKAGE_ID"), meta.get("track"), meta.get("package_id"),
              meta.get("task_id"), meta.get("session_id")):
        key = norm_track(v)
        if key:
            return key
    for f in glob.glob(os.path.join(claude_dir, "relay", "running", "*.md")):
        key = norm_track(os.path.basename(f))
        if key:
            return key
    return "session"


def row_from_payload(p, claude_dir=None):
    ti = p.get("tool_input") if isinstance(p.get("tool_input"), dict) else {}
    path = str(ti.get("file_path") or "").replace("\\", "/")
    parts = [x for x in path.split("/") if x]
    if not parts or parts[-1].lower() != "skill.md" or len(parts) < 2:
        return None
    if p.get("hook_event_name") not in (None, "PostToolUse"):
        return None
    claude_dir = claude_dir or os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "Claude")
    return {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "event": "skill_read", "skill": parts[-2][:80], "track": track_key(claude_dir, p)}


def main():
    try:
        p = json.loads(sys.stdin.read() or "{}")
        row = row_from_payload(p)
        if row:
            logs = os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "Claude", "logs")
            os.makedirs(logs, exist_ok=True)
            with open(os.path.join(logs, "skill-reads.jsonl"), "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n")
    except Exception:
        pass


if __name__ == "__main__":
    main()
