#!/usr/bin/env python3
"""debug_log_rotate.py - the one log rotator of the kit: a line cap for the debug files and a daily rotation of the logs.

Line cap (T-092): older lines beyond debug.max_lines are moved to Claude/logs/archive/<file>-<YYYY-MM-DD>.txt (appended,
with a summary header). A leading header block of a plan file (lines up to the first blank line) is kept.
Daily (T-844): lines of the days before today are moved from LAB/logs, the kit's Claude/logs and the router home into
<logs>/archive/<file>-<day>.gz; archives older than logs.keep_days are deleted. Only *.log and the jsonl files named
below are logs: everything else is data and is never touched. The totals files (router-calls, explore-ledger) are copied
and summarised per day (<file>-summary.json) but never trimmed, so the console numbers do not change. A locked file is
retried, then left for the next run: the day is marked done only when nothing was skipped.
API: rotate(project=None, max_lines=None, today=None) -> list of result strings.
     daily(lab, today=None, extra=None, if_missed=False, wait=0.5) -> {"done": [...], "skipped": [...], "deleted": [...]}.
CLI: python tools/debug_log_rotate.py [--project DIR] [--max-lines N]
     python tools/debug_log_rotate.py --daily --lab LAB [--if-missed]
Stdlib only.
"""
import datetime, gzip, json, os, re, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_config  # noqa: E402

FILES = [
    os.path.join("Claude", "plan", "FEEDBACK-FROM-COD.md"),
    os.path.join("Claude", "plan", "PROBLEMS-FROM-COD.md"),
    os.path.join("Claude", "plan", "PENDING-TESTS.md"),
    os.path.join("Claude", "logs", "task-status.log"),
]

KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOTALS = {"router-calls.jsonl": "model", "explore-ledger.jsonl": "tool"}   # file -> field counted in the summary
JSONL_LOGS = ("agent-console.jsonl", "agent-console-mcp.jsonl", "cod-activity.jsonl", "guardian-watch.jsonl",
              "hook-nudges.jsonl", "model-keeper.jsonl", "progress.jsonl", "watchdog-decisions.jsonl")
NOT_DAILY = ("task-status.log", "config-changes.log")   # history the self-clean and the settings undo read back
STATE = "rotation-state.json"
DAY = re.compile(r"(?<!\d)(20\d\d-\d\d-\d\d)(?!\d)")
ARCHIVE_NAME = re.compile(r"\.(?:log|jsonl)-(\d{4}-\d\d-\d\d)\.(?:gz|txt)$")


def rotate_file(fp, archive_dir, max_lines, today):
    if not os.path.isfile(fp):
        return None
    with open(fp, encoding="utf-8", errors="replace", newline="") as f:
        lines = f.read().split("\n")
    trailing = lines and lines[-1] == ""
    if trailing:
        lines = lines[:-1]
    head = []
    if fp.endswith(".md"):
        for i, ln in enumerate(lines):
            if not ln.strip():
                head = lines[:i + 1]
                break
    body = lines[len(head):]
    if len(body) <= max_lines:
        return None
    cut = len(body) - max_lines
    old, keep = body[:cut], body[cut:]
    os.makedirs(archive_dir, exist_ok=True)
    name = os.path.basename(fp)
    ap = os.path.join(archive_dir, "%s-%s.txt" % (name, today))
    with open(ap, "a", encoding="utf-8", newline="\n") as f:
        f.write("# %s: %d older lines rolled on %s (first: %s | last: %s)\n"
                % (name, len(old), today, old[0][:60], old[-1][:60]))
        f.write("\n".join(old) + "\n")
    tmp = fp + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(head + keep) + "\n")
    os.replace(tmp, fp)
    return "%s: kept %d, rolled %d to %s" % (name, len(keep), len(old), ap)


def rotate(project=None, max_lines=None, today=None):
    proj = kit_config.project_dir(project)
    if max_lines is None:
        max_lines = kit_config.get("debug.max_lines", proj, 2000)
    if isinstance(max_lines, bool) or not isinstance(max_lines, int) or max_lines < 1:
        max_lines = 2000
    today = today or datetime.date.today().isoformat()
    ad = os.path.join(proj, "Claude", "logs", "archive")
    out = []
    for rel in FILES:
        r = rotate_file(os.path.join(proj, rel), ad, max_lines, today)
        if r:
            out.append(r)
    return out


def _yesterday(today):
    return (datetime.date.fromisoformat(today) - datetime.timedelta(days=1)).isoformat()


def _split(data, today):
    """(bytes per past day, bytes that stay). A line with no date follows the line before it."""
    lines = data.splitlines(True)
    found = [DAY.search(ln[:80].decode("utf-8", "replace")) for ln in lines]
    day = next((m.group(1) for m in found if m), _yesterday(today))
    old, keep = {}, []
    for ln, m in zip(lines, found):
        day = m.group(1) if m else day
        if day < today:
            old.setdefault(day, []).append(ln)
        else:
            keep.append(ln)
    return {d: b"".join(v) for d, v in old.items()}, b"".join(keep)


def _gz_read(path):
    if not os.path.isfile(path):
        return b""
    with gzip.open(path, "rb") as f:
        return f.read()


def _gz_temp(path, data):
    tmp = path + ".tmp"
    with gzip.open(tmp, "wb") as f:
        f.write(data)
    return tmp


def _copy_totals(fp, ad, today):
    """Summary first, then one compressed copy per past day. The live file is only read."""
    name = os.path.basename(fp)
    with open(fp, "rb") as f:
        old = _split(f.read(), today)[0]
    if not old:
        return
    os.makedirs(ad, exist_ok=True)
    sp = os.path.join(ad, name + "-summary.json")
    try:
        with open(sp, encoding="utf-8") as f:
            summary = json.load(f)
    except (OSError, ValueError):
        summary = {}
    for day, blob in old.items():
        rows, by = 0, {}
        for ln in blob.decode("utf-8", "replace").splitlines():
            try:
                r = json.loads(ln)
                key = str(r.get(TOTALS[name]))
            except (ValueError, AttributeError):
                continue
            rows += 1
            by[key] = by.get(key, 0) + 1
        summary[day] = {"rows": rows, "by": by}
    with open(sp + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    os.replace(sp + ".tmp", sp)
    for day, blob in old.items():
        ap = os.path.join(ad, "%s-%s.gz" % (name, day))
        os.replace(_gz_temp(ap, blob), ap)   # the live file holds every row: the copy is rewritten, not appended


def _move_old(fp, ad, today):
    """Past days of one log into the archive. Raises OSError (locked file) leaving the log and the archives as they were."""
    with open(fp, "rb") as f:
        data = f.read()
    old, keep = _split(data, today)
    if not old:
        return False
    os.makedirs(ad, exist_ok=True)
    temps = []
    live = fp + ".tmp"
    try:
        for day, blob in old.items():
            ap = os.path.join(ad, "%s-%s.gz" % (os.path.basename(fp), day))
            temps.append((_gz_temp(ap, _gz_read(ap) + blob), ap))
        with open(fp, "rb") as f:
            f.seek(len(data))
            keep += f.read()   # lines written while we were working
        with open(live, "wb") as f:
            f.write(keep)
        os.replace(live, fp)   # fails while another program holds the file
        for tmp, ap in temps:
            os.replace(tmp, ap)
    finally:
        for p in [live] + [t for t, _ in temps]:
            if os.path.exists(p):
                os.remove(p)
    return True


def log_dirs(lab, extra=None):
    """LAB/logs plus, unless the caller says which, the kit's own logs and the router home.
    A throwaway lab (under the temp folder, as in the tests) never reaches the user's real logs."""
    temp = os.path.normcase(os.path.realpath(tempfile.gettempdir())) + os.sep
    if extra is None and os.path.normcase(os.path.realpath(lab)).startswith(temp) and not os.environ.get("DREAM_ROUTER_HOME"):
        extra = []
    if extra is None:
        extra = [os.path.join(KIT_ROOT, "Claude", "logs"),
                 os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")]
    out, seen = [], set()
    for d in [os.path.join(lab, "logs")] + list(extra):
        k = os.path.normcase(os.path.abspath(d))
        if k not in seen and os.path.isdir(d):
            seen.add(k)
            out.append(d)
    return out


def _read_state(lab):
    try:
        with open(os.path.join(lab, "logs", "archive", STATE), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def done_today(lab, today=None):
    return _read_state(lab).get("day") == (today or datetime.date.today().isoformat())


def daily(lab, today=None, extra=None, if_missed=False, wait=0.5):
    today = today or datetime.date.today().isoformat()
    res = {"done": [], "skipped": [], "deleted": []}
    if if_missed and done_today(lab, today):
        return res
    project = os.path.dirname(os.path.abspath(lab))
    keep_days = kit_config.get("logs.keep_days", project, 7)
    if isinstance(keep_days, bool) or not isinstance(keep_days, int) or keep_days < 1:
        keep_days = 7
    limit = (datetime.date.fromisoformat(today) - datetime.timedelta(days=keep_days)).isoformat()
    state = _read_state(lab)
    # a retry for a locked file must not rotate the others again (a log with no dates would be emptied every cycle)
    handled = set(state.get("files") or []) if if_missed and state.get("for") == today else set()
    for d in log_dirs(lab, extra):
        ad = os.path.join(d, "archive")
        for name in sorted(os.listdir(d)):
            fp = os.path.join(d, name)
            is_log = name.endswith(".log") and name not in NOT_DAILY or name in JSONL_LOGS
            if not (is_log or name in TOTALS) or not os.path.isfile(fp) or fp in handled:
                continue
            for attempt in range(3):
                try:
                    if name in TOTALS:
                        _copy_totals(fp, ad, today)
                    elif _move_old(fp, ad, today):
                        res["done"].append(fp)
                    handled.add(fp)
                    break
                except OSError:
                    if attempt == 2:
                        res["skipped"].append(fp)
                    else:
                        time.sleep(wait)
        if os.path.isdir(ad):
            for name in os.listdir(ad):
                m = ARCHIVE_NAME.search(name)
                if m and m.group(1) < limit:
                    try:
                        os.remove(os.path.join(ad, name))
                        res["deleted"].append(name)
                    except OSError:
                        pass
    try:
        rotate(project, today=today)
    except OSError:
        res["skipped"].append("line cap")
    ad = os.path.join(lab, "logs", "archive")
    os.makedirs(ad, exist_ok=True)
    with open(os.path.join(ad, STATE), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"day": "" if res["skipped"] else today, "for": today, "files": sorted(handled), "skipped": res["skipped"]}, f)
    return res


def main(argv):
    def opt(flag):
        return argv[argv.index(flag) + 1] if flag in argv else None

    if "--daily" in argv:
        lab = opt("--lab") or os.path.join(kit_config.project_dir(opt("--project")), "Claude")
        if not os.path.isdir(lab):
            print("no lab folder: %s" % lab)
            return 2
        r = daily(lab, if_missed="--if-missed" in argv)
        print("log rotation: %d rotated, %d old archives deleted, %d locked (retried next run)"
              % (len(r["done"]), len(r["deleted"]), len(r["skipped"])))
        return 0
    ml = opt("--max-lines")
    res = rotate(opt("--project"), int(ml) if ml else None)
    print("\n".join(res) if res else "nothing to rotate")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
