#!/usr/bin/env python3
"""T-196: review queue behind the console Review page.

Finished relay packages (Claude/relay/outbox/*.result.md) are listed grouped by kind with their diff
(<id>.diff next to the result, else the commit via git). Each review is one tap: approve, or reject
with a reason code. Everything lands under Claude/relay/review/:
  decisions.jsonl   one row per review (id, decision, reason_code, seconds, ts)
  rejections.jsonl  one row per reject with the reason text: the input of tools/promote_lessons.py (T-193)
  examples.jsonl    a human edit given with a decision, kept as an example
promote() appends a reason seen twice to docs/RELEASE-LESSONS.md through the T-193 promoter.
"""
import json
import os
import re
import subprocess
import sys
import time

REASON_CODES = {
    "wrong-scope": "The change goes beyond or misses what the task asked for",
    "bad-command": "python -c is not an allowed acceptance command",
    "tests-red": "The tests are red or were not run",
    "no-evidence": "The result has no evidence for the acceptance text",
    "personal-path": "A personal path or name was left in a text",
    "other": "Other reason, see the note",
}


def _dir(relay):
    d = os.path.join(relay, "review")
    os.makedirs(d, exist_ok=True)
    return d


def _rows(path):
    out = []
    try:
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out


def _append(path, row):
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _read(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read().replace("\r\n", "\n")
    except OSError:
        return ""


def _field(text, name):
    m = re.search(r"^%s:\s*(.*)$" % re.escape(name), text, re.M)
    return m.group(1).strip() if m else ""


def _git_diff(repo, sha):
    try:
        r = subprocess.run(["git", "-C", repo, "show", "--stat", "--patch", "--format=%h %s", sha],
                           capture_output=True, text=True, timeout=20, encoding="utf-8", errors="replace")
        return r.stdout[:20000] if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def load_packages(relay, repo=None):
    """Finished packages with kind, title, result lines, diff and the review so far (None when not reviewed)."""
    done = {}
    dd = os.path.join(relay, "done")
    for n in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        t = _read(os.path.join(dd, n))
        if _field(t, "id"):
            done[_field(t, "id")] = t
    reviews = {r.get("id"): r for r in _rows(os.path.join(_dir(relay), "decisions.jsonl"))}
    out = []
    od = os.path.join(relay, "outbox")
    for n in sorted(os.listdir(od)) if os.path.isdir(od) else []:
        if not n.endswith(".result.md"):
            continue
        base = n[:-len(".result.md")]
        cmd = None
        text = _read(os.path.join(od, n))
        pid = None
        m = re.match(r"(\d+)-", base)
        for k, v in done.items():
            if m and k == "pkg-" + m.group(1):
                pid, cmd = k, v
        pid = pid or ("pkg-" + m.group(1) if m else base)
        diff = _read(os.path.join(od, base + ".diff"))
        sha = re.search(r"sha\s+([0-9a-f]{6,40})", text)
        if not diff and repo and sha:
            diff = _git_diff(repo, sha.group(1))
        out.append({"id": pid, "file": base, "kind": (_field(cmd or "", "kind") or "other"),
                    "title": _field(cmd or "", "title") or base, "status": text.splitlines()[0] if text else "",
                    "result": text, "diff": diff, "review": reviews.get(pid)})
    return out


def group_by_kind(packages):
    g = {}
    for p in packages:
        g.setdefault(p["kind"], []).append(p)
    return g


def record_decision(relay, pid, decision, reason_code="", seconds=0, edit=""):
    if decision not in ("approve", "reject"):
        raise ValueError("decision must be approve or reject")
    if decision == "reject" and reason_code not in REASON_CODES:
        raise ValueError("a reject needs a reason code")
    d = _dir(relay)
    row = {"id": pid, "decision": decision, "reason_code": reason_code if decision == "reject" else "",
           "seconds": float(seconds or 0), "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
    _append(os.path.join(d, "decisions.jsonl"), row)
    if decision == "reject":
        _append(os.path.join(d, "rejections.jsonl"), {"id": pid, "code": reason_code, "reason": REASON_CODES[reason_code]})
    if edit and edit.strip():
        _append(os.path.join(d, "examples.jsonl"), {"id": pid, "decision": decision, "reason_code": row["reason_code"], "edit": edit.strip()[:4000]})
    return row


def stats(relay):
    rows = _rows(os.path.join(_dir(relay), "decisions.jsonl"))
    rej = [r for r in rows if r["decision"] == "reject"]
    with_reason = [r for r in rej if r.get("reason_code") and r["reason_code"] != "other"]
    n = len(rows)
    return {"reviewed": n, "approved": n - len(rej), "rejected": len(rej),
            "avg_seconds": round(sum(r.get("seconds", 0) for r in rows) / n, 2) if n else 0,
            "reject_with_reason_share": round(len(with_reason) / len(rej), 3) if rej else 0}


def promote(relay, lessons_path):
    """Append a reason seen twice to the lessons file through tools/promote_lessons.py (T-193). Returns the added lines."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "..", "..", "tools"), os.path.join(here, "..", "..", "tools"), here):
        if os.path.isfile(os.path.join(cand, "promote_lessons.py")):
            sys.path.insert(0, cand)
            break
    try:
        import promote_lessons as P
    except ImportError:
        return []
    path = os.path.join(_dir(relay), "rejections.jsonl")
    reasons = [r for r in P.read_rejections(path)
               if r != REASON_CODES["other"]]
    added = P.promote(reasons, P.read_lessons(lessons_path))
    if added:
        P.append_lessons(lessons_path, added)
    return added


if __name__ == "__main__":
    rel = sys.argv[1] if len(sys.argv) > 1 else os.path.join("Claude", "relay")
    print(json.dumps(stats(rel)))
