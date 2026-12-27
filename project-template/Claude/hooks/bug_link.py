#!/usr/bin/env python3
"""Links the bugs of BUGS.md to the tasks of ROADMAP.md (T-883).
A bug is linked to a task when the task's Source cell names the bug (B-012), the bug's Status says so ("Open - task T-012",
"queued as T-012"), or the Where cell holds only the related task and release, as the BUGS.md template asks ("T-012, P0-R1").
A task id inside other text ("seen in the T-012 gate") is where the bug was seen, not the task that fixes it. A withdrawn or
out of scope task is no link.
When every linked task is Done the bug becomes "Fixed - <date>, <task ids>". Claude/logs/bug-link.json remembers it, so a bug the
owner reopens is not closed again by the same tasks. New tasks for bugs with no task are written here too ("Fix all")."""
import json, os, re, time

SPLIT = re.compile(r"(?<!\\)\|")   # "\|" is text, not a new column
OPEN_BUG = re.compile(r"^(open|in progress|aperto|in corso)\b", re.I)
DONE = re.compile(r"^(done|fatto|chiuso|closed|risolto|resolved|complet\w*)\b", re.I)
IN_STATUS = re.compile(r"(?:\b(?:task|queued as|fix(?:ed)? (?:by|in)|tracked (?:as|by))\s+|^(?:open|in progress)\s*[-:(,\u2013\u2014]\s*)(T-\d{3,})\b", re.I)


RELATED = re.compile(r"^(?:T-\d{3,}|P\d-R\d+|Later)(?:\s*[,;+]\s*(?:T-\d{3,}|P\d-R\d+|Later))*$")   # the whole Where cell
DROPPED = re.compile(r"^(withdrawn|out of scope|dropped|cancel+ed|ritirat\w*|annullat\w*|fuori scope)\b", re.I)


def _path(project, *parts):
    return os.path.join(project, "Claude", *parts)


def _read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _write(path, text):
    with open(path + ".tmp", "wb") as fh:
        fh.write(text.encode("utf-8"))
    os.replace(path + ".tmp", path)


def _cells(line):
    s = line.strip()
    return [c.strip() for c in SPLIT.split(s)[1:-1]] if s.startswith("|") and s.endswith("|") else []


def _rows(text, is_row):
    """(line number, header, cells) of every table row whose first cell matches is_row."""
    head = None
    lines = text.split("\n")
    for n, line in enumerate(lines):
        cells = _cells(line)
        if not cells:
            if line.strip():
                head = None
            continue
        if n + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[n + 1]):
            head = [c.lower() for c in cells]
        elif head and re.match(is_row, cells[0]):
            yield n, head, cells


def _cell(head, cells, name):
    """By header name, counted from the end: a stray "|" in the text before it does not shift it."""
    if name not in head:
        return ""
    i = len(cells) - (len(head) - head.index(name))
    return cells[i] if 0 <= i < len(cells) else ""


def tasks(project):
    """{task id: {"status", "source"}}"""
    out = {}
    for _n, head, cells in _rows(_read(_path(project, "docs", "ROADMAP.md")), r"T-\d{3,}$"):
        out[cells[0]] = {"status": _cell(head, cells, "status") or (cells[2] if len(cells) > 2 else ""), "source": _cell(head, cells, "source")}
    return out


def _bugs(text):
    for n, head, cells in _rows(text, r"B-\d{3,}\b"):
        if "status" in head and "(example" not in cells[0].lower():
            yield n, head, cells, re.match(r"B-\d{3,}", cells[0]).group(0)


def _linked(bid, head, cells, known):
    found = {t for t, row in known.items() if re.search(r"\b%s\b" % bid, row["source"])}
    found.update(t.upper() for t in IN_STATUS.findall(_cell(head, cells, "status")))
    found.update(re.findall(r"T-\d{3,}", _cell(head, cells, "task")))
    where = _cell(head, cells, "where")
    if RELATED.match(where):
        found.update(re.findall(r"T-\d{3,}", where))
    return sorted(t for t in found if not DROPPED.match(known.get(t, {}).get("status", "")))


def links(project):
    """{bug id: [its task ids]}, an empty list for a bug with no task."""
    known = tasks(project)
    return {bid: _linked(bid, head, cells, known) for _n, head, cells, bid in _bugs(_read(_path(project, "docs", "BUGS.md")))}


def _set_status(line, head, value):
    parts = SPLIT.split(line)
    end = max(i for i, p in enumerate(parts) if p.strip() == "" and i > 0)   # the closing pipe
    parts[end - (len(head) - head.index("status"))] = " %s " % value
    return "|".join(parts)


def _memory(project):
    try:
        data = json.loads(_read(_path(project, "logs", "bug-link.json")) or "{}")
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def _backup(project, name, text):
    """The file as it was, in Claude/backup, before it is rewritten."""
    keep = _path(project, "backup")
    os.makedirs(keep, exist_ok=True)
    _write(os.path.join(keep, "%s-%s-%d.md" % (name, time.strftime("%Y%m%d-%H%M%S"), os.getpid())), text)


def sweep(project):
    """Mark Fixed every open bug whose linked tasks are all Done. Returns the bug ids changed."""
    path = _path(project, "docs", "BUGS.md")
    text = _read(path)
    if not text:
        return []
    known, seen = tasks(project), _memory(project)
    lines, changed = text.split("\n"), []
    for n, head, cells, bid in _bugs(text):
        status = _cell(head, cells, "status")
        ids = _linked(bid, head, cells, known)
        if not OPEN_BUG.match(status) or re.search(r"reopen|riapert", status, re.I):
            continue
        if not ids or not all(DONE.match(known.get(t, {}).get("status", "")) for t in ids) or seen.get(bid) == ids:
            continue
        cr = "\r" if lines[n].endswith("\r") else ""
        note = "" if status.lower() in ("open", "in progress", "aperto", "in corso") else "; was: %s" % status   # nothing written there is lost
        lines[n] = _set_status(lines[n].rstrip("\r"), head, "Fixed - %s, %s%s" % (time.strftime("%Y-%m-%d"), ", ".join(ids), note)) + cr
        seen[bid] = ids
        changed.append(bid)
    if changed:
        _backup(project, "BUGS-before-sweep", text)
        _write(path, "\n".join(lines))
        os.makedirs(_path(project, "logs"), exist_ok=True)
        _write(_path(project, "logs", "bug-link.json"), json.dumps(seen, indent=1, sort_keys=True))
    return changed


def without_task(project):
    """[{"bug", "title", "severity"}] for the open bugs that have no task, in file order."""
    known = tasks(project)
    out = []
    for _n, head, cells, bid in _bugs(_read(_path(project, "docs", "BUGS.md"))):
        if OPEN_BUG.match(_cell(head, cells, "status")) and not _linked(bid, head, cells, known):
            title = re.sub(r"^B-\d{3,}\s*[:\-\u2014]?\s*", "", cells[0]) or bid
            out.append({"bug": bid, "title": title[:100], "severity": _cell(head, cells, "severity").lower()})
    return out


def next_ids(project, count):
    """Free task ids after the highest one written anywhere in the docs (old rows can sit in an archive file)."""
    top = 0
    for root, _dirs, files in os.walk(_path(project, "docs")):
        for f in files:
            if f.lower().endswith(".md"):
                top = max([top] + [int(x) for x in re.findall(r"\bT-(\d{3,})\b", _read(os.path.join(root, f)))])
    return ["T-%03d" % (top + i + 1) for i in range(count) if top + i + 1 <= 999]


def create_tasks(project, bugs, release):
    """One roadmap row per bug (Kind bug, Source "BUGS B-012") and "Open - task T-NNN" in the bug row. The caller holds the ROADMAP lock.
    Both files as they were go to Claude/backup first. Returns [{"bug", "id", "title"}]."""
    rp, bp = _path(project, "docs", "ROADMAP.md"), _path(project, "docs", "BUGS.md")
    road, btext = _read(rp), _read(bp)
    last = None
    for n, head, _cells_ in _rows(road, r"T-\d{3,}$"):
        last = (n, head)
    if last is None:
        raise OSError("ROADMAP.md has no task table to add to")
    made = [dict(b, id=i) for b, i in zip(bugs, next_ids(project, len(bugs)))]
    cr = "\r" if "\r\n" in road else ""
    new = []
    for m in made:
        sev = m["severity"]
        values = {"id": m["id"], "feature": "Fix %s: %s" % (m["bug"], m["title"].replace("\\|", "/").replace("|", "/")),
                  "status": "To do", "acceptance criteria": "What BUGS.md %s describes no longer happens, checked by a real run" % m["bug"],
                  "priority": "major" if re.match(r"(block|major|high|crit|alta)", sev) else "minor" if re.match(r"(minor|low|bassa|non-)", sev) else "medium",
                  "release": release or "Later", "kind": "bug", "source": "BUGS %s" % m["bug"]}
        new.append("| " + " | ".join(values.get(h, "-") for h in last[1]) + " |" + cr)
    lines = road.split("\n")
    lines[last[0] + 1:last[0] + 1] = new
    blines = btext.split("\n")
    by_bug = {m["bug"]: m["id"] for m in made}
    for n, head, cells, bid in _bugs(btext):
        if bid in by_bug and OPEN_BUG.match(_cell(head, cells, "status")):
            state = "In progress" if re.match(r"(in progress|in corso)", _cell(head, cells, "status"), re.I) else "Open"
            bcr = "\r" if blines[n].endswith("\r") else ""
            blines[n] = _set_status(blines[n].rstrip("\r"), head, "%s - task %s%s" % (state, by_bug[bid], "" if _cell(head, cells, "status").lower() in ("open", "in progress", "aperto", "in corso") else "; was: %s" % _cell(head, cells, "status"))) + bcr
    _backup(project, "ROADMAP-before-bug-tasks", road)
    _backup(project, "BUGS-before-bug-tasks", btext)
    _write(rp, "\n".join(lines))
    _write(bp, "\n".join(blines))
    return [{"bug": m["bug"], "id": m["id"], "title": m["title"]} for m in made]
