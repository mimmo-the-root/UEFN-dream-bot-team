#!/usr/bin/env python3
"""Backend for the console Problems panel (T-093): summarise plan/PROBLEMS-FROM-COD.md and
plan/PENDING-TESTS.md as JSON, and mark one line as handled (append-only, never deletes a line).

Line format: "<YYYY-MM-DD HH:MM> | <id> | ... " ; '#' lines and blank lines are not entries.
A handled line ends with " [HANDLED <YYYY-MM-DD HH:MM>]". line_id is the first 8 hex chars of
the sha1 of the entry text without the marker, so it survives appends and reordering.

Usage: python tools/problems_summary.py [plan_dir]   (default: ./plan or $UEFN_PLAN_DIR)
       python tools/problems_summary.py archive <plan_dir> --until YYYY-MM-DD   (T-791: move older entries to plan/archive/)
       python tools/problems_summary.py noise <plan_dir>                         (T-791: repeated messages per source)

T-791: groups() folds lines that are equal after removing times, pids and numbers into one row (count, first, last);
archive() is append-only (every moved line is written to plan/archive/<file>-until-<date>.md before the live file shrinks).
"""
import datetime, hashlib, json, os, re, sys

FILES = ("PROBLEMS-FROM-COD.md", "PENDING-TESTS.md")
MARK = re.compile(r"\s*\[HANDLED (\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?)\]\s*$")
DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}):(\d{2}))?")


def line_id(text):
    return hashlib.sha1(MARK.sub("", text).strip().encode("utf-8")).hexdigest()[:8]


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def _entries(path):
    """Yield (index, raw_line, text) for entry lines of a file."""
    for i, raw in enumerate(_read(path).split("\n")):
        t = raw.rstrip("\r")
        if t.strip() and not t.lstrip().startswith("#"):
            yield i, raw, t


def _age_days(text, now):
    m = DATE.match(text.strip())
    if not m:
        return None
    try:
        d = datetime.datetime(int(m.group(1)[:4]), int(m.group(1)[5:7]), int(m.group(1)[8:10]),
                              int(m.group(2) or 0), int(m.group(3) or 0))
    except ValueError:
        return None
    return round(max((now - d).total_seconds(), 0) / 86400.0, 2)


def load_items(path, now=None):
    """Entry items of one file (same shape as summarize()); [] if the file is missing."""
    now = now or datetime.datetime.now()
    items = []
    if os.path.isfile(path):
        for i, _raw, t in _entries(path):
            handled = MARK.search(t) is not None
            parts = [p.strip() for p in MARK.sub("", t).split("|")]
            items.append({"line_id": line_id(t), "line_no": i + 1, "status": "closed" if handled else "open",
                          "age_days": _age_days(t, now), "date": parts[0], "ref": parts[1] if len(parts) > 1 else "",
                          "text": MARK.sub("", t).strip()})
    return items


def summarize(plan_dir, now=None):
    now = now or datetime.datetime.now()
    out = {"files": {}, "open": 0, "closed": 0}
    for name in FILES:
        items = load_items(os.path.join(plan_dir, name), now)
        o = sum(1 for it in items if it["status"] == "open")
        c = len(items) - o
        out["files"][name] = {"open": o, "closed": c, "items": items}
        out["open"] += o
        out["closed"] += c
    return out


# ---- T-791: grouping (same line after removing times, pids and numbers = one row) ----
_TIME = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")
_NUM = re.compile(r"\d+")


def normalize(text):
    """Key of a line: the date field and the handled marker removed, times, pids and numbers replaced by '#'."""
    body = MARK.sub("", text).strip()
    parts = [p.strip() for p in body.split("|")]
    if parts and DATE.match(parts[0]) and len(parts) > 1:
        parts = parts[1:]
    key = " | ".join(parts)
    key = _TIME.sub("#", key)
    key = _NUM.sub("#", key)
    return re.sub(r"\s+", " ", key).strip().lower()


def groups(items, days=7, include_closed=False, now=None):
    """Group items (summarize() items): only open ones of the last `days` days unless include_closed / days is None.
    Returns {total, counts_by_source, groups:[{key, ref, count, first, last, text, status, line_ids}]}, newest group first."""
    sel = []
    for it in items:
        if not include_closed and it.get("status") != "open":
            continue
        age = it.get("age_days")
        if days is not None and age is not None and age > days:
            continue
        sel.append(it)
    by_key, src = {}, {}
    for it in sel:
        k = normalize(it["text"])
        g = by_key.get(k)
        stamp = it.get("date") or ""
        if g is None:
            g = by_key[k] = {"key": k, "ref": it.get("ref", ""), "count": 0, "first": stamp, "last": stamp,
                             "text": it["text"], "status": "open", "line_ids": []}
        g["count"] += 1
        g["line_ids"].append(it["line_id"])
        if stamp and (not g["first"] or stamp < g["first"]):
            g["first"] = stamp
        if stamp and stamp > g["last"]:
            g["last"] = stamp
            g["text"] = it["text"]
        if it.get("status") == "open":
            g["status"] = "open"
        elif g["count"] == 1:
            g["status"] = "closed"
        src[it.get("ref", "")] = src.get(it.get("ref", ""), 0) + 1
    out = sorted(by_key.values(), key=lambda g: g["last"], reverse=True)
    return {"total": len(sel), "counts_by_source": dict(sorted(src.items(), key=lambda kv: -kv[1])), "groups": out}


def archive_items(plan_dir, name="PROBLEMS-FROM-COD.md", now=None):
    """Items of every plan/archive/<name minus .md>-until-*.md file."""
    stem = name[:-3] if name.endswith(".md") else name
    adir = os.path.join(plan_dir, "archive")
    items = []
    if os.path.isdir(adir):
        for f in sorted(os.listdir(adir)):
            if f.startswith(stem + "-until-") and f.endswith(".md"):
                items.extend(load_items(os.path.join(adir, f), now))
    return items


def mark_many(path, ids, now=None):
    """mark_handled() for several line ids (a whole group). Returns how many lines were marked."""
    return sum(1 for i in dict.fromkeys(ids) if mark_handled(path, i, now))


# ---- T-791: archive (append-only) ----
def _entry_date(text):
    m = DATE.match(text.strip())
    return m.group(1) if m else None


def archive(plan_dir, until, files=FILES, now=None):
    """Move the entries dated BEFORE `until` (YYYY-MM-DD) from each live file to plan/archive/<file>-until-<until>.md.
    The moved lines are appended to the archive first (byte for byte); then the live file is replaced atomically by the
    remaining text plus ONE '# ARCHIVED ...' header line; a line a writer appended meanwhile is carried over.
    Returns {file: {before, archived, after, archive}}."""
    now = now or datetime.datetime.now()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", until):
        raise ValueError("until must be YYYY-MM-DD")
    res = {}
    for name in files:
        path = os.path.join(plan_dir, name)
        if not os.path.isfile(path):
            continue
        orig = _read(path)
        lines = orig.split("\n")
        keep, moved, before = [], [], 0
        for raw in lines:
            t = raw.rstrip("\r")
            is_entry = bool(t.strip()) and not t.lstrip().startswith("#")
            before += is_entry
            d = _entry_date(t) if is_entry else None
            (moved if d and d < until else keep).append(raw)
        if not moved:
            res[name] = {"before": before, "archived": 0, "after": before, "archive": None}
            continue
        stem = name[:-3] if name.endswith(".md") else name
        adir = os.path.join(plan_dir, "archive")
        os.makedirs(adir, exist_ok=True)
        apath = os.path.join(adir, "%s-until-%s.md" % (stem, until))
        rel = "archive/%s-until-%s.md" % (stem, until)
        nl = "\r\n" if "\r\n" in orig else "\n"
        new_file = not os.path.isfile(apath)
        with open(apath, "a", encoding="utf-8", newline="") as f:
            if new_file:
                f.write("# ARCHIVE of %s: entries dated before %s (moved %s; append-only)%s" % (name, until, now.strftime("%Y-%m-%d %H:%M"), nl))
            for raw in moved:
                f.write(raw.rstrip("\r") + nl)
        header = "# ARCHIVED %s: %d entries older than %s moved to %s" % (now.strftime("%Y-%m-%d %H:%M"), len(moved), until, rel)
        # insert the header after the leading comment/blank block, before the first remaining entry
        pos = 0
        while pos < len(keep) and (not keep[pos].strip() or keep[pos].lstrip().startswith("#")):
            pos += 1
        keep.insert(pos, header + ("\r" if nl == "\r\n" else ""))
        for _attempt in range(5):
            cur = _read(path)
            tail = cur[len(orig):] if cur.startswith(orig) else None
            if tail is None:
                raise RuntimeError("%s was rewritten while archiving; nothing was changed in the live file" % name)
            body = "\n".join(keep)
            body += tail
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="") as f:
                f.write(body)
            if _read(path) == cur:
                os.replace(tmp, path)
                break
            os.unlink(tmp)
        else:
            raise RuntimeError("%s kept changing; live file not replaced (archive already holds the moved lines)" % name)
        after = sum(1 for _ in _entries(path))
        res[name] = {"before": before, "archived": len(moved), "after": after, "archive": rel}
    return res


# ---- T-791: noise report (which messages repeat, per source) ----
def noise(plan_dir, name="PROBLEMS-FROM-COD.md", top=5, min_count=3, now=None):
    """{source: {total, repeated:[(count, sample)]}} for the messages that repeat >= min_count times."""
    items = load_items(os.path.join(plan_dir, name), now) + archive_items(plan_dir, name, now)
    by_src = {}
    for it in items:
        s = by_src.setdefault(it["ref"], {"total": 0, "keys": {}})
        s["total"] += 1
        k = normalize(it["text"])
        e = s["keys"].setdefault(k, [0, it["text"]])
        e[0] += 1
    out = {}
    for ref, s in by_src.items():
        rep = sorted(((c, t) for c, t in s["keys"].values() if c >= min_count), reverse=True)[:top]
        out[ref] = {"total": s["total"], "distinct": len(s["keys"]), "repeated": rep}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["total"]))


def mark_handled(path, line_id_, now=None):
    """Append ' [HANDLED <date time>]' to the entry with this line_id. Returns True if marked,
    False if not found or already handled. No line is ever removed."""
    now = now or datetime.datetime.now()
    text = _read(path)
    lines = text.split("\n")
    for i, raw, t in _entries(path):
        if line_id(t) == line_id_:
            if MARK.search(t):
                return False
            cr = "\r" if raw.endswith("\r") else ""
            lines[i] = t + " [HANDLED %s]" % now.strftime("%Y-%m-%d %H:%M") + cr
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="") as f:
                f.write("\n".join(lines))
            os.replace(tmp, path)
            return True
    return False


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("archive", "noise"):
    cmd, pd = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else os.environ.get("UEFN_PLAN_DIR", "plan"))
    if cmd == "archive":
        un = sys.argv[sys.argv.index("--until") + 1] if "--until" in sys.argv else ""
        print(json.dumps(archive(pd, un), indent=2))
    else:
        print(json.dumps(noise(pd), indent=2, ensure_ascii=False))
elif __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("UEFN_PLAN_DIR", "plan")
    print(json.dumps(summarize(d), indent=2, ensure_ascii=False))
