#!/usr/bin/env python3
"""Backend for the console Problems panel (T-093): summarise plan/PROBLEMS-FROM-COD.md and
plan/PENDING-TESTS.md as JSON. T-852: no manual action, clean() removes solved and old lines by itself.

Line format: "<YYYY-MM-DD HH:MM> | <id> | ... " ; '#' lines and blank lines are not entries.
An old handled line ends with " [HANDLED <YYYY-MM-DD HH:MM>]" (cleaned away). line_id is the first 8 hex chars of
the sha1 of the entry text without the marker, so it survives appends and reordering.

Usage: python tools/problems_summary.py [plan_dir]   (default: ./plan or $UEFN_PLAN_DIR)
       python tools/problems_summary.py archive <plan_dir> --until YYYY-MM-DD   (T-791: move older entries to plan/archive/)
       python tools/problems_summary.py noise <plan_dir>                         (T-791: repeated messages per source)

T-791: groups() folds lines that are equal after removing times, pids and numbers into one row (count, first, last);
archive() is append-only (every moved line is written to plan/archive/<file>-until-<date>.md before the live file shrinks).
"""
import datetime, hashlib, json, os, re, subprocess, sys, time

FILES = ("PROBLEMS-FROM-COD.md", "PENDING-TESTS.md")
MARK = re.compile(r"\s*\[HANDLED (\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?)\]\s*$")
DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}):(\d{2}))?")


_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path += [os.path.join(_HERE, *p) for p in ((), ("..", "hooks"), ("..", "Claude", "hooks"), ("..", "project-template", "Claude", "hooks"))]
import log_archive  # noqa: E402  (T-844: archived days + live file)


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
    Returns {total, counts_by_source, groups:[{key, ref, count, first, last, text, status, line_ids}]}, most events first, then newest."""
    sel = []
    for it in items:
        if not include_closed and it.get("status") != "open":
            continue
        age = it.get("age_days")
        if days is not None and age is not None and age > days and not it.get("keep"):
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
    out = sorted(by_key.values(), key=lambda g: (g["count"], g["last"]), reverse=True)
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


# ---- T-852: self-cleaning (every source of a problem line has a way to check whether it is still true) ----
RETENTION_DAYS = 7
KEEP_WHILE_TRUE = ("abandoned", "integrate")   # an owner decision / a blocked branch: never pruned by age while still true
_LEASE_GONE = re.compile(r"\blease of package none\b|\| relay-keeper \| lease of package .* was deleted", re.I)
_PARKED = re.compile(r"package (\S+) was returned .*parked in relay/abandoned/")
_TIP = re.compile(r"\(tip ([0-9a-f]{7,40})\)")
_MISSING = re.compile(r"(?:\bmissing\b|\bnot found\b|\bno such file(?: or directory)?\b)[:\s]+['\"]?([^\s'\"|,;()]+\.\w{1,5})\b", re.I)


def self_solved(text):
    """True for a line that reports something the tool already fixed by itself: it is not a problem and is never listed."""
    return bool(_LEASE_GONE.search(text))


def lab_of(plan_dir):
    """The Claude folder (relay/, logs/) that belongs to a plan folder, in both layouts."""
    parent = os.path.dirname(os.path.abspath(plan_dir))
    nested = os.path.join(parent, "Claude")
    if not os.path.isdir(os.path.join(parent, "relay")) and os.path.isdir(os.path.join(nested, "relay")):
        return nested
    return parent


def _names(lab, sub):
    try:
        return [n for n in os.listdir(os.path.join(lab, "relay", sub)) if n.endswith(".md") and n != "README.md"]
    except OSError:
        return []


def _planner():
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.join(os.path.dirname(here), "project-template", "Claude", "hooks")):
        if os.path.isfile(os.path.join(d, "relay_plan.py")) and d not in sys.path:
            sys.path.append(d)
    import relay_plan
    return relay_plan


def stuck_forever(lab, worker, now=None):
    """True only when nothing is running and no inbox package of this worker can ever start by itself. A package that only
    waits for its turn (after: a package that can start) is the normal order, and a STOP file is a wanted pause."""
    relay = os.path.join(lab, "relay")
    if _names(lab, "running") or any(os.path.isfile(os.path.join(relay, s)) for s in ("STOP", "STOP-" + worker)):
        return False
    try:
        rp = _planner()
        p = rp.plan(relay, None, worker, now)
        if p.get("run_now") or p.get("start"):
            return False
        heads = {n: rp.header(os.path.join(relay, "inbox", n)) for n in _names(lab, "inbox")}
        mine = [n for n, h in heads.items() if rp._plan_worker(h) == worker]
        if not mine:
            return False
        met = {"%03d" % rp.num(n) for n in _names(lab, "done") if rp.num(n)}
        if rp.relay_lease:
            met |= rp.relay_lease.satisfied_after(lab)
        ready, grew = set(), True
        while grew:
            grew = False
            for n, h in heads.items():
                approved = h.get("approved") == "yes"
                if n in ready or not rp.num(n) or (not approved and (h.get("risk") == "high" or h.get("needs_owner", "no").startswith("yes"))):
                    continue
                if all(x in met for x in re.findall(r"\d{3,}", h.get("after", ""))):
                    ready.add(n)
                    met.add("%03d" % rp.num(n))
                    grew = True
        return not any(n in ready for n in mine)
    except Exception:
        return True   # the planner cannot be read: that is a real problem


def _git_ok(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout.strip()


def _written_after_result(text, lab, names):
    """True when the line is newer than the result of the finished package: a new problem, not the one that got solved."""
    m = DATE.match(text.strip())
    if not m or not m.group(2):
        return False
    written = "%s %s:%s" % (m.group(1), m.group(2), m.group(3))
    done = []
    for n in names:
        try:
            t = os.path.getmtime(os.path.join(lab, "relay", "outbox", n[:-3] + ".result.md"))
        except OSError:
            continue
        done.append(datetime.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M"))
    return bool(done) and written > max(done)


def check(text, lab, repo=None, now=None):
    """(kind, verdict) of one problem line: True = still true, False = solved, None = cannot be checked (retention decides)."""
    now = now or datetime.datetime.now()
    parts = [p.strip() for p in MARK.sub("", text).split("|")]
    ref = parts[1] if len(parts) > 1 else ""
    msg = " | ".join(parts[2:])
    if self_solved(text):
        return "self", False
    parked = _PARKED.search(msg)
    if parked:
        return "abandoned", parked.group(1) + ".md" in _names(lab, "abandoned")
    if ref == "watchdog" and "relay_plan starts nothing" in msg:
        return "nostart", stuck_forever(lab, msg.split()[0], now.timestamp())
    if ref == "watchdog" and msg.startswith("opencode wake failed"):
        try:
            return "worker", bool(_planner().worker_down(os.path.join(lab, "relay")))
        except Exception:
            return "worker", None
    if ref == "watchdog" and "blocks in the last hour" in msg:
        age = _age_days(text, now)
        return "blocks", None if age is None else age <= 1.0 / 24
    if ref == "probe" and msg.startswith("worker ") and "requeued:" in msg:
        ids = msg.split("requeued:", 1)[1].split("|")[0].strip()
        waiting = _names(lab, "inbox")
        return "stall", bool(waiting) if ids == "-" else any(i.strip() in waiting for i in ids.split(","))
    if ref == "probe" and msg.startswith("component error repeated:"):
        err = msg.split(":", 1)[1].split(" | ")[0].strip()[:120]
        seen = False
        for log in ("watchdog.log", "pipeline-guardian.log"):
            seen = seen or any(err in ln for ln in log_archive.tail(os.path.join(lab, "logs", log), 40))
        return "component", seen
    if ref == "integrate":
        tip = _TIP.search(msg)
        if not (repo and tip and len(parts) > 2):
            return "integrate", None
        try:
            code, head = _git_ok(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + parts[2])
            if code != 0:
                return "integrate", False if _git_ok(repo, "rev-parse", "--git-dir")[0] == 0 else None
            return "integrate", head.startswith(tip.group(1)) and _git_ok(repo, "merge-base", "--is-ancestor", head, "HEAD")[0] != 0
        except (OSError, subprocess.SubprocessError):
            return "integrate", None
    missing = _MISSING.search(msg)
    if missing:
        path = missing.group(1)
        if any(os.path.isfile(os.path.join(base, path)) for base in (repo, lab, os.path.dirname(lab)) if base):
            return "file", False
    pkg = re.match(r"(?:pkg-)?(\d{3,})(?:$|[- ])", ref, re.I)
    task = re.match(r"(T-\d+)\b", ref, re.I)
    if pkg or task:
        def about(n):
            return n.startswith(pkg.group(1) + "-") if pkg else "-%s-" % task.group(1).lower() in n.lower()
        closed = [n for n in _names(lab, "done") if about(n)]
        if closed:
            return "package", None if _written_after_result(text, lab, closed) else False
        if any(about(n) for n in _names(lab, "abandoned")):
            return "package", True
    return "other", None


def _append(path, text):
    """Append only: whatever another writer put in the file stays."""
    if text:
        with open(path, "a", encoding="utf-8", newline="") as f:
            f.write(text if text.endswith("\n") else text + "\n")


def _recover(path, min_age=60):
    """Give back the lines of a cleaning that was interrupted (its set-aside copy is still there)."""
    folder, base = os.path.split(path)
    for n in os.listdir(folder or "."):
        stamp = n.split("-")[-2] if n.startswith(base + ".cleaning-") else ""
        if stamp.isdigit() and time.time() - int(stamp) >= min_age:
            _append(path, _read(os.path.join(folder, n)))
            os.remove(os.path.join(folder, n))


def clean(plan_dir, lab=None, repo=None, now=None, retention_days=RETENTION_DAYS, name="PROBLEMS-FROM-COD.md"):
    """Remove from the live file the lines that are solved, and the lines older than retention_days (except the ones in
    KEEP_WHILE_TRUE that are still true). Comment lines stay. The live file is never overwritten: it is renamed aside and
    the kept lines are appended to the path, so a line another writer adds meanwhile is kept. Returns the count."""
    path = os.path.join(plan_dir, name)
    if not os.path.isdir(plan_dir):
        return 0
    _recover(path)
    if not os.path.isfile(path):
        return 0
    now = now or datetime.datetime.now()
    lab = lab or lab_of(plan_dir)
    seen = {}

    def sift(text):
        keep, removed = [], 0
        lines = text.split("\n")
        for raw in (lines[:-1] if lines[-1] == "" else lines):
            t = raw.rstrip("\r")
            if t.strip() and not t.lstrip().startswith("#"):
                key = " | ".join(p.strip() for p in t.split("|")[1:])
                if MARK.search(t):
                    drop = True
                else:
                    if key not in seen:   # equal lines except for the date share one check (the planner and git are slow)
                        seen[key] = check(t, lab, repo, now)
                    kind, verdict = seen[key]
                    if kind in ("blocks", "package"):   # these two depend on the date of the line
                        kind, verdict = check(t, lab, repo, now)
                    age = _age_days(t, now)
                    old = age is not None and age > retention_days
                    drop = verdict is False or (old and not (verdict and kind in KEEP_WHILE_TRUE))
                if drop:
                    removed += 1
                    continue
            keep.append(raw)
        return "".join(k + "\n" for k in keep), removed

    if not sift(_read(path))[1]:
        return 0   # nothing to remove: the file is not touched
    held = "%s.cleaning-%d-%d" % (path, time.time(), os.getpid())
    try:
        os.rename(path, held)
    except OSError:
        return 0   # a writer has it open: next cycle
    try:
        text = _read(held)
        kept, removed = sift(text)
        _append(path, kept)
        _append(path, _read(held)[len(text):])   # a writer that still had the old file open
    except BaseException:
        _append(path, _read(held))
        os.remove(held)
        raise
    os.remove(held)
    return removed


def clean_lab(lab, repo=None, now=None, retention_days=RETENTION_DAYS):
    """clean() on both plan layouts of a project (lab = its Claude folder). `now` may be a timestamp. Returns the count."""
    if isinstance(now, (int, float)):
        now = datetime.datetime.fromtimestamp(now)
    dirs = [os.path.join(lab, "plan"), os.path.join(os.path.dirname(os.path.abspath(lab)), "plan")]
    return sum(clean(d, lab, repo, now, retention_days) for d in dirs)


def paginate(rows, page=1, page_size=20):
    """(rows of one page, page number clamped to the range, number of pages)."""
    size = max(1, page_size)
    pages = max(1, (len(rows) + size - 1) // size)
    page = min(max(1, page), pages)
    return rows[(page - 1) * size:page * size], page, pages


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
