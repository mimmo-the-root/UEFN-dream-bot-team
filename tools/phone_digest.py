#!/usr/bin/env python3
"""Build a local phone digest: owner-only steps, with secrets and personal data removed.

Reads OWNER-STEPS.md (the Setup/Gameplay checkbox parser of owner_steps.py, lines 41-51)
and simple local JSON state files. No sending, no keys, no network: the delivery
channel stays an owner decision.

Usage:
  python tools/phone_digest.py [--project DIR]... [--state FILE]... [--out FILE]
"""
import argparse
import json
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ANON = "***anonymized***"
SECTIONS = {"setup": "Setup", "gameplay": "Gameplay"}
STATUS_ORDER = {"needs owner": 0, "blocked": 1, "done": 2}

TOKEN_RES = (
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b"),
    re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
)
ASSIGN_RE = re.compile(
    r"(?i)\b(api[_-]?key|secret|token|passw(?:or)?d|passphrase|credential|cookie|auth|bearer|private[_-]?key)\b"
    r"\s*[:=]\s*[\"']?([^\s\"',;)]+)"
)
BEARER_RE = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-+/=]{16,}")
WIN_PATH_RE = re.compile(r"[A-Za-z]:\\+[^\s\"'<>|]+")
UNIX_HOME_RE = re.compile(r"(?<![A-Za-z0-9_])(?:/Users/|/home/)[^\s\"'<>]+")  # privacy-scan: allow
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def items(text):
    out, sec = [], None
    for line in text.split("\n"):
        h = re.match(r"^##\s+(\w+)", line)
        if h:
            sec = h.group(1).lower()
            continue
        b = re.match(r"^- \[([ xX])\]\s*(.*)$", line)
        if b and sec in SECTIONS:
            out.append({"section": sec, "done": b.group(1) != " ", "text": b.group(2)})
    return out


def _plain(value):
    return " ".join(str(value or "").split())


def redact(text):
    s = _plain(text)
    for rx in TOKEN_RES:
        s = rx.sub(ANON, s)
    s = ASSIGN_RE.sub(lambda m: m.group(1) + "=" + ANON, s)
    s = BEARER_RE.sub("bearer " + ANON, s)
    s = WIN_PATH_RE.sub(ANON, s)
    s = UNIX_HOME_RE.sub(ANON, s)
    return EMAIL_RE.sub(ANON, s)


def clean_title(value):
    return _plain(value).strip("* `").rstrip(".")


def from_owner_steps(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
    except OSError:
        return []
    return [{"title": clean_title(i["text"]), "status": "done" if i["done"] else "needs owner", "note": ""}
            for i in items(text)]


def from_state(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    rows = data.get("steps", []) if isinstance(data, dict) else []
    out = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        status = " ".join(str(row.get("status", "needs owner")).lower().replace("_", " ").replace("-", " ").split())
        if status not in STATUS_ORDER:
            continue
        out.append({"title": clean_title(row.get("title", "")), "status": status, "note": _plain(row.get("note", ""))})
    return out


def build(project_dirs=(), state_files=()):
    steps = []
    for d in project_dirs:
        for rel in (("Claude", "docs", "OWNER-STEPS.md"), ("Content", "Claude", "docs", "OWNER-STEPS.md")):
            steps.extend(from_owner_steps(os.path.join(d, *rel)))
    for f in state_files:
        steps.extend(from_state(f))
    unique, seen = [], set()
    for s in reversed(steps):
        key = s["title"].lower()
        if not key or key in seen:
            continue
        seen.add(key)
        unique.append(s)
    unique.reverse()
    unique.sort(key=lambda s: (STATUS_ORDER[s["status"]], s["title"].lower()))
    counts = {k: sum(1 for s in unique if s["status"] == k) for k in STATUS_ORDER}
    lines = ["Phone digest - owner steps only",
             "Owner steps: %d (needs owner %d, blocked %d, done %d)"
             % (len(unique), counts["needs owner"], counts["blocked"], counts["done"])]
    for s in unique:
        line = "- [%s] %s" % (s["status"], redact(s["title"]))
        if s["note"]:
            line += " - " + redact(s["note"])
        lines.append(line)
    if not unique:
        lines.append("Nothing for the owner right now.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(prog="phone_digest.py", description="Build a local digest of owner-only steps.")
    p.add_argument("--project", action="append", default=[], metavar="DIR")
    p.add_argument("--state", action="append", default=[], metavar="FILE")
    p.add_argument("--out", metavar="FILE")
    a = p.parse_args(argv)
    text = build(a.project or ["."], a.state)
    if a.out:
        try:
            with open(a.out, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        except OSError:
            print(_msg("phone_digest.could_not_write_the_digest"), file=sys.stderr)
            return 1
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
