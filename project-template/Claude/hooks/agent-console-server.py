#!/usr/bin/env python3
"""Claude/hooks/agent-console-server.py

Cross-platform equivalent of agent-console-server.ps1 (use this on macOS/Linux, or on Windows if
you'd rather use Python than PowerShell) — see that file's header comment for the full
explanation. Same endpoints (/, /stats, /log, /tokens, /mcp, /session, /active-task,
/island-metrics, /island-info), same default port, no third-party dependencies (standard library
only).

/island-metrics and /island-info (added v1.71.0) proxy the public Fortnite Ecosystem API
(api.fortnite.com/ecosystem/v1 — confirmed publicly accessible, no API key/OAuth needed for these
endpoints via a real payload capture, 2026-09-18) for the island code saved in
Claude/docs/.island-code, same pattern as .active-task. The proxy exists (rather than having the
browser call Epic's API directly) for two reasons: it keeps the island code and the fetch logic in
one place instead of duplicated in page JS, and it lets the server cache the response server-side
— Epic's API is documented to 429 under a rate limit, and daily-granularity metrics don't need a
fresh fetch on every page poll anyway. Cache TTL is 5 minutes in memory, backed by a
Claude/logs/fortnite-metrics-cache.json file so a page reload (or a 429) can still show the last
good data instead of an empty page.

Run it from a terminal and leave it running while you work:

    python3 Claude/hooks/agent-console-server.py
    python3 Claude/hooks/agent-console-server.py 9000   # custom port

Then open http://127.0.0.1:8765/ (or your custom port) in your browser.

Also serves "/whoami" -> {"project": "<absolute path to this project's folder>", "started_at":
"<ISO timestamp this server process actually started>"}. "project" is what
session-start-reminder.py/.sh use to tell "this port is already serving THIS project" apart from
"a different/stale project's server is still bound here" when a new session starts. "started_at"
is what the console page itself uses for its "Session running for" stat (v1.44 fix — that stat
used to be computed from the OLDEST line in agent-console.jsonl, which persists across restarts
by design, so it kept showing hours/days of history even seconds after a genuine restart; the
server's own real start time fixes that without touching the history file).

v1.79.3 concurrency fix: this used to run on plain http.server.HTTPServer, which — like
BaseHTTPRequestHandler in general — handles exactly one request at a time on a single thread. The
Docs & Status console page (agent-console-docs.html) fires 6-9 parallel fetch() calls on load, and
/island-metrics, /island-info and /island-rankings each call out to the external Fortnite API with
a 10s timeout; a single slow/unreachable API call therefore blocked every other pending request
from every tab for up to 10 seconds, which is the same "stuck on loading.../connecting forever"
bug documented for agent-console-server.ps1. Fixed by switching to
socketserver.ThreadingHTTPServer (stdlib, no new dependency), which serves each connection on its
own thread so a slow request never blocks the others. The small in-memory Fortnite caches above
are simple dict key assignments, which are already thread-safe enough under the GIL for this
best-effort caching (a worst case is two threads both refreshing the cache at once, not
corruption), matching the equivalent tradeoff made in the PowerShell version's synchronized
hashtable.
"""
import http.server
import socketserver
import threading
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from urllib.parse import quote, unquote, urlparse, parse_qs
import urllib.error
from datetime import datetime, timezone, timedelta
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fresh_modules  # noqa: E402  (reload updated helpers without a restart)
import log_archive  # noqa: E402  (T-844: archived days + live file)

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(ROOT, "agent-console.html")
STATS_HTML_PATH = os.path.join(ROOT, "agent-console-stats.html")
DOCS_HTML_PATH = os.path.join(ROOT, "agent-console-docs.html")
FLOW_HTML_PATH = os.path.join(ROOT, "agent-console-flow.html")
SKILLS_HTML_PATH = os.path.join(ROOT, "agent-console-skills.html")
NEWS_HTML_PATH = os.path.join(ROOT, "agent-console-news.html")
REVIEW_HTML_PATH = os.path.join(ROOT, "console-review.html")
SCORE_HTML_PATH = os.path.join(ROOT, "agent-console-score.html")
MODELS_HTML_PATH = os.path.join(ROOT, "agent-console-models.html")  # v1.124.0: free routing (Dream Router)
FAB_HTML_PATH = os.path.join(ROOT, "agent-console-fab.html")  # v1.110: the Checklist page, served only for a Fab product (UEFN_FAB_LAB set)
MANUAL_DIR = os.path.join(ROOT, "manual")  # the HTML manual (v1.100): /manual/ and /manual/<chapter>.html
MUSIC_DIR = os.path.join(os.path.dirname(ROOT), "music")  # v1.124.40: background music for the console (Claude/music)
MUSIC_EXT = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".mp4": "video/mp4", ".ogg": "audio/ogg", ".wav": "audio/wav"}
MANUAL_FILE_RE = re.compile(r"/manual/([a-z0-9-]+\.(?:html|css|png))")
def music_files():
    """Audio files of Claude/music, alphabetical (the play order)."""
    try:
        return sorted(n for n in os.listdir(MUSIC_DIR) if os.path.splitext(n)[1].lower() in MUSIC_EXT and os.path.isfile(os.path.join(MUSIC_DIR, n)))
    except OSError:
        return []


# Skill Harness (v1.81+): the Knowledge page reads/writes the genre skills under ~/.claude/skills/genre
# through skills_lib.py (same folder). If the module is missing the rest of the console still works.
try:
    sys.path.insert(0, ROOT)
    import skills_lib
except Exception:  # pragma: no cover - missing/broken module must never take the console down
    skills_lib = None
# Fab lab (v1.109.1): a Fab product holds no kit files, so its learning data lives in ~/.claude/fab-lab/<Product>/ (laid out like a project).
# fab_lab.py console starts this server with UEFN_FAB_LAB pointing at that folder.
FAB_LAB = os.environ.get("UEFN_FAB_LAB") or ""
PROJECT_DIR = FAB_LAB if FAB_LAB else os.path.dirname(os.path.dirname(ROOT))
_DATA = os.path.join(FAB_LAB, "Claude") if FAB_LAB else os.path.dirname(ROOT)


def plan_dir():
    """T-239: the live plan folder sits next to hooks/ and relay/ under this project's Claude folder."""
    claude = os.path.dirname(ROOT)
    live = os.path.join(claude, "plan")
    same_project = os.path.normcase(os.path.abspath(os.path.dirname(claude))) == os.path.normcase(os.path.abspath(PROJECT_DIR))
    return live if same_project and os.path.isdir(live) else os.path.join(PROJECT_DIR, "plan")


def _problems_result(names=None):
    """Summarize plan/ files from both layouts, keeping each problem line once."""
    import problems_summary
    wanted = names or problems_summary.FILES
    dirs = [plan_dir()]
    legacy = os.path.join(PROJECT_DIR, "plan")
    if os.path.normcase(os.path.abspath(legacy)) != os.path.normcase(os.path.abspath(dirs[0])):
        dirs.append(legacy)
    items = []
    seen = set()
    for index, directory in enumerate(dirs):
        summary = problems_summary.summarize(directory)
        for name in wanted:
            for item in summary.get("files", {}).get(name, {}).get("items", []):
                key = item.get("line_id") or item.get("text", "")
                if index and key in seen:
                    continue
                seen.add(key)
                items.append(item)
    return {"open": sum(1 for item in items if item.get("status") == "open"),
            "closed": sum(1 for item in items if item.get("status") == "closed"),
            "items": items, "files": {"PROBLEMS-FROM-COD.md": {"items": items}}}


PROBLEMS_PANEL_JS = os.path.join(ROOT, "console_problems_panel.js")
_PANEL_RE = re.compile(rb"<!-- problems-panel:begin -->.*?<!-- problems-panel:end -->", re.S)


def _inject_problems_panel(body):
    """T-791: the Problems panel has ONE source (console_problems_panel.js); every served page gets it between its markers,
    whatever older copy the page file still carries. A page without the markers, or a missing file, is served unchanged."""
    try:
        with open(PROBLEMS_PANEL_JS, "rb") as f:
            js = f.read()
    except OSError:
        return body
    block = b"<!-- problems-panel:begin -->\n<script>\n" + js.replace(b"</script", b"<\\/script") + b"\n</script>\n<!-- problems-panel:end -->"
    return _PANEL_RE.sub(lambda _m: block, body, count=1)


def _last_self_clean(lab):
    """T-862: the last line of logs/self-clean.log as {when, counts (non-zero only)}; None when it never ran."""
    try:
        lines = "".join(log_archive.tail(os.path.join(lab, "logs", "self-clean.log"), 50)).strip().splitlines()
        when, summary = lines[-1].split(" | ")[:2]
    except (OSError, IndexError, ValueError):
        return None
    if not summary.startswith("self-clean:"):
        return None
    return {"when": when, "counts": {k: int(n) for n, k in re.findall(r"(\d+) (\w+)", summary) if int(n)}}


def _problems_groups(days=None, page=1, page_size=20):
    """T-791/T-852: the Problems panel view. Open lines of the last `days` days folded into groups (equal after removing
    times, pids and numbers), most events first, ONE page of them plus the totals. A line the tool already solved is not
    listed; `days` defaults to the retention setting, and an older line that still needs action stays."""
    import problems_summary as ps
    if days is None:
        kc = _kit_config_mod()
        days = kc.get("console.problems_retention_days", PROJECT_DIR, ps.RETENTION_DAYS) if kc else ps.RETENTION_DAYS
    items = [it for it in _problems_result(("PROBLEMS-FROM-COD.md",))["items"] if not ps.self_solved(it["text"])]
    lab, checked = ps.lab_of(plan_dir()), {}
    for it in items:
        if it.get("status") == "open" and (it.get("age_days") or 0) > days:
            key = it["text"].split("|", 1)[-1]   # same line, other date: one check
            if key not in checked:
                kind, verdict = ps.check(it["text"], lab)
                # None = a blocked branch the console cannot look up: the cleaner (which can) decides, the page does not hide it
                checked[key] = verdict is not False and kind in ps.KEEP_WHILE_TRUE
            it["keep"] = checked[key]
    g = ps.groups(items, days=days)
    g["rows"] = len(g["groups"])
    g["groups"], g["page"], g["pages"] = ps.paginate(g["groups"], page, page_size)
    g["days"] = days
    g["self_clean"] = _last_self_clean(lab)
    g["open"] = sum(1 for it in items if it.get("status") == "open")
    g["closed"] = sum(1 for it in items if it.get("status") == "closed")
    return g


def _fab_mod():
    """fab_checklist.py lives in the profile (~/.claude/hooks), never in a project. Returns (module, project root, lab) or raises."""
    if not FAB_LAB:
        raise RuntimeError("not a Fab product")
    hd = os.path.join(os.path.expanduser("~"), ".claude", "hooks")
    if hd not in sys.path:
        sys.path.insert(0, hd)
    import fab_checklist
    with open(os.path.join(FAB_LAB, "product.json"), encoding="utf-8") as f:
        root = json.load(f)["project"]
    return fab_checklist, root, FAB_LAB


def _fab_lab_mod():
    """fab_lab.py (profile hooks) and the project root of this Fab lab."""
    if not FAB_LAB:
        raise RuntimeError("not a Fab product")
    hd = os.path.join(os.path.expanduser("~"), ".claude", "hooks")
    if hd not in sys.path:
        sys.path.insert(0, hd)
    import fab_lab
    with open(os.path.join(FAB_LAB, "product.json"), encoding="utf-8") as f:
        return fab_lab, json.load(f)["project"]


def _fab_product_info():
    """What the kit really knows about this Fab product (a map's genre and blueprint do not apply): Verse files of the product, approved lessons, recipes, recorded calls."""
    out = {"name": os.path.basename(FAB_LAB), "verse_files": 0, "verse_sample": [], "lessons": 0, "recipes": 0, "calls": 0, "failed": 0, "cards": 0}
    try:
        fl, root = _fab_lab_mod()
        out["name"] = os.path.basename(os.path.normpath(root))
        names = []
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("Intermediate", "Saved", "node_modules")]
            names += [os.path.relpath(os.path.join(base, f), root).replace("\\", "/") for f in files if f.endswith(".verse")]
        out["verse_files"] = len(names)
        out["verse_sample"] = sorted(names)[:6]
        out["lessons"] = len(fl._jload(fl.lessons_file(), []))
        st = fl.status(root)
        out.update(calls=st["calls"], failed=st["failed"], cards=len(st["cards"]))
        try:
            key = skills_lib._map_key(os.path.basename(FAB_LAB))
            out["recipes"] = sum(1 for sl in ("materials", "mechanics") for r in skills_lib.recipes_list(sl).get("recipes", []) if key in r.get("maps", []))
            out["recipe_list"] = skills_lib.recipes_of(os.path.basename(FAB_LAB))
        except Exception:
            pass
    except Exception:
        pass
    return out


SERVER_STARTED_AT = datetime.now(timezone.utc).isoformat()
try:
    with open(os.path.join(os.path.dirname(ROOT), "KIT-VERSION"), encoding="utf-8") as _kv:
        KIT_VERSION_AT_START = _kv.read().strip()
except OSError:
    KIT_VERSION_AT_START = ""


def _console_build_id():
    try:
        p = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short=8", "HEAD"],
                           capture_output=True, text=True, timeout=2)
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
    except Exception:
        pass
    try:
        return time.strftime("%Y%m%d-%H%M%S", time.localtime(os.path.getmtime(__file__)))
    except OSError:
        return "unknown"


BUILD_ID = _console_build_id()
# v1.124.70: the kit id of this console. /whoami returns it, so a sync can stop THIS console
# (the pid that answered) and never a foreign listener on the same port.
KIT_ID = "kit-%s-%s" % (os.path.basename(PROJECT_DIR), BUILD_ID)
SERVER_PID = os.getpid()
LOGS_DIR = os.path.join(_DATA, "logs")
LOG_FILE = os.path.join(LOGS_DIR, "agent-console.jsonl")
TOKENS_FILE = os.path.join(LOGS_DIR, "agent-console-tokens.json")
MCP_FILE = os.path.join(LOGS_DIR, "agent-console-mcp.jsonl")
SESSION_FILE = os.path.join(LOGS_DIR, "agent-console-session.json")
DOCS_DIR = os.path.join(_DATA, "docs")
ACTIVE_TASK_FILE = os.path.join(DOCS_DIR, ".active-task")
LEDGER_FILE = os.path.join(LOGS_DIR, "token-ledger.json")
ROUTER_STATE_URL = "http://127.0.0.1:8787/router/state"
LEDGER_POLL_SECONDS = 15
LEDGER_SAVE_SECONDS = 300   # the ledger file is in the project folder, where every write becomes a revision
# Whitelist of the real project docs the Docs & Status console (agent-console-docs.html) is
# allowed to read via /doc?name=<key> — deliberately NOT an arbitrary-path read. Added v1.78.0:
# that page used to show hardcoded sample markdown for every one of these regardless of what (if
# anything) actually existed in Claude/docs/, which is exactly the "still a mockup" complaint this
# release fixes. Keys are lowercase, short, and stable so the page's own JS doesn't need to know
# the real filename casing.
DOC_FILES = {
    "status": "STATUS.md",
    "roadmap": "ROADMAP.md",
    "bugs": "BUGS.md",
    "spec": "SPEC.md",
    "retention": "RETENTION-NOTES.md",
    "release": "RELEASE-READINESS.md",
    "gamespec": "GAME-SPEC.md",
    "constitution": "CONSTITUTION.md",
    "plan": "PLAN.md",
    "ownersteps": "OWNER-STEPS.md",
    "audit": "AUDIT.md",
    "performance": "PERFORMANCE.md",
    "demotimer": "DEMO-TIMER.md",
    "delivery": "DELIVERY-GATE.md",
    "genre": ".genre",
    "genreprop": "map/genre-proposal.json",
    "learnlog": "map/learn-log.json",
    "learnprogress": "map/PROGRESS.md",
    "devices": "map/DEVICES.md",
    "mapmeta": "map/meta.json",
}
GENRE_FILE = os.path.join(DOCS_DIR, ".genre")
COMMUNITY_SUMMARY_FILE = os.path.join(os.path.dirname(ROOT), "community", "community-summary.json")
ISLAND_CODE_FILE = os.path.join(DOCS_DIR, ".island-code")
METRICS_CACHE_FILE = os.path.join(LOGS_DIR, "fortnite-metrics-cache.json")
INFO_CACHE_FILE = os.path.join(LOGS_DIR, "fortnite-island-info-cache.json")
RANKINGS_CACHE_FILE = os.path.join(LOGS_DIR, "fortnite-island-rankings-cache.json")
FORTNITE_API_BASE = "https://api.fortnite.com/ecosystem/v1"
METRICS_CACHE_TTL_SECONDS = 5 * 60
INFO_CACHE_TTL_SECONDS = 60 * 60  # island title/tags change rarely — cache longer than metrics
RANKINGS_CACHE_TTL_SECONDS = 5 * 60

_metrics_mem_cache = {"at": 0, "body": None}
_info_mem_cache = {"at": 0, "body": None}
_rankings_mem_cache = {"at": 0, "body": None}


def _read_island_code():
    if not os.path.exists(ISLAND_CODE_FILE):
        return None
    with open(ISLAND_CODE_FILE, "r", encoding="utf-8") as f:
        code = f.read().strip()
    return code or None


def _http_get_json(url, timeout=10):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "UEFN-Claude-Kit/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _load_json_file(path):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return None
    return None


def _save_json_file(path, obj):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f)
    except OSError:
        pass


def _get_island_metrics():
    now = time.time()
    if _metrics_mem_cache["body"] is not None and (now - _metrics_mem_cache["at"]) < METRICS_CACHE_TTL_SECONDS:
        return _metrics_mem_cache["body"]

    code = _read_island_code()
    if not code:
        return {"error": "no-island-code"}

    to_dt = datetime.now(timezone.utc)
    from_dt = to_dt - timedelta(days=7)
    url = (f"{FORTNITE_API_BASE}/islands/{code}/metrics/day"
           f"?from={from_dt.strftime('%Y-%m-%dT%H:%M:%SZ')}&to={to_dt.strftime('%Y-%m-%dT%H:%M:%SZ')}")

    try:
        payload = _http_get_json(url)
        body = {"payload": payload, "cachedAt": datetime.now(timezone.utc).isoformat(), "rateLimited": False}
        _metrics_mem_cache["at"] = now
        _metrics_mem_cache["body"] = body
        _save_json_file(METRICS_CACHE_FILE, body)
        return body
    except urllib.error.HTTPError as e:
        stale = _load_json_file(METRICS_CACHE_FILE)
        if e.code == 429 and stale:
            stale = dict(stale)
            stale["rateLimited"] = True
            _metrics_mem_cache["at"] = now  # don't hammer the API again until TTL passes
            _metrics_mem_cache["body"] = stale
            return stale
        return {"error": f"Fortnite API error {e.code}" + (" - Epic has no public data for this island yet (not published?). The kit works without it: the genre is taken from the code." if e.code in (401, 403, 404) else "")}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        stale = _load_json_file(METRICS_CACHE_FILE)
        if stale:
            stale = dict(stale)
            stale["rateLimited"] = False
            return stale
        return {"error": f"could not reach the Fortnite API ({e})"}


def _get_island_rankings():
    # GET /islands/{code}/rankings — confirmed via real payload capture (2026-09-19): with no
    # from/to it returns only the latest single hourly snapshot; with from/to set to a 7-day
    # window it returns an HOURLY-granularity series (167 points observed for one real island),
    # each shaped {timestamp, genres:[{genreSlug, genre, rank}]}. A `to` in the future produces a
    # real 400, so `to` is always clamped to "now" here, same as _get_island_metrics.
    now = time.time()
    if _rankings_mem_cache["body"] is not None and (now - _rankings_mem_cache["at"]) < RANKINGS_CACHE_TTL_SECONDS:
        return _rankings_mem_cache["body"]

    code = _read_island_code()
    if not code:
        return {"error": "no-island-code"}

    to_dt = datetime.now(timezone.utc)
    from_dt = to_dt - timedelta(days=7)
    url = (f"{FORTNITE_API_BASE}/islands/{code}/rankings"
           f"?from={from_dt.strftime('%Y-%m-%dT%H:%M:%SZ')}&to={to_dt.strftime('%Y-%m-%dT%H:%M:%SZ')}")

    try:
        payload = _http_get_json(url)
        body = {"payload": payload, "cachedAt": datetime.now(timezone.utc).isoformat(), "rateLimited": False}
        _rankings_mem_cache["at"] = now
        _rankings_mem_cache["body"] = body
        _save_json_file(RANKINGS_CACHE_FILE, body)
        return body
    except urllib.error.HTTPError as e:
        stale = _load_json_file(RANKINGS_CACHE_FILE)
        if e.code == 429 and stale:
            stale = dict(stale)
            stale["rateLimited"] = True
            _rankings_mem_cache["at"] = now
            _rankings_mem_cache["body"] = stale
            return stale
        return {"error": f"Fortnite API error {e.code}" + (" - Epic has no public data for this island yet (not published?). The kit works without it: the genre is taken from the code." if e.code in (401, 403, 404) else "")}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        stale = _load_json_file(RANKINGS_CACHE_FILE)
        if stale:
            stale = dict(stale)
            stale["rateLimited"] = False
            return stale
        return {"error": f"could not reach the Fortnite API ({e})"}


GENRE_SKILLS_DIR = os.path.expanduser("~/.claude/skills/genre")
TAGS_KNOWN_FILE = os.path.join(GENRE_SKILLS_DIR, "fortnite-tags-known.json")


def _update_known_tags(tags, island_code):
    # Best-effort tracking of real tag usage against the official closed list shipped in
    # fortnite-tags-known.json (see that file's own header for the source). Never creates the
    # file from scratch here — it ships with the kit already populated with the official 149-tag
    # list; this only appends usage observations to its existing `observedOnIslands` array. Any
    # failure here must never break the /island-info response, hence the broad except.
    if not tags:
        return
    try:
        data = _load_json_file(TAGS_KNOWN_FILE)
        if not data:
            return
        observed = data.get("observedOnIslands", [])
        by_tag = {o.get("tag"): o for o in observed}
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        changed = False
        for tag in tags:
            entry = by_tag.get(tag)
            if entry is None:
                entry = {"tag": tag, "firstSeen": today, "lastSeen": today,
                          "timesObserved": 1, "islandsObservedOn": [island_code]}
                observed.append(entry)
                by_tag[tag] = entry
                changed = True
            else:
                if entry.get("lastSeen") != today:
                    entry["lastSeen"] = today
                    entry["timesObserved"] = entry.get("timesObserved", 0) + 1
                    changed = True
                if island_code not in entry.get("islandsObservedOn", []):
                    entry.setdefault("islandsObservedOn", []).append(island_code)
                    changed = True
        if changed:
            data["observedOnIslands"] = observed
            _save_json_file(TAGS_KNOWN_FILE, data)
    except Exception:
        pass


def _get_island_info():
    now = time.time()
    if _info_mem_cache["body"] is not None and (now - _info_mem_cache["at"]) < INFO_CACHE_TTL_SECONDS:
        return _info_mem_cache["body"]

    code = _read_island_code()
    if not code:
        return {"error": "no-island-code"}

    try:
        payload = _http_get_json(f"{FORTNITE_API_BASE}/islands/{code}")
        _info_mem_cache["at"] = now
        _info_mem_cache["body"] = payload
        _save_json_file(INFO_CACHE_FILE, payload)
        if isinstance(payload, dict) and isinstance(payload.get("tags"), list):
            _update_known_tags(payload["tags"], code)
        return payload
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
        stale = _load_json_file(INFO_CACHE_FILE)
        return stale if stale else {"error": "could not reach the Fortnite API"}


def _now_stamp():
    """Timestamp for debug bundle filenames: YYYYMMDD-HHMMSS"""
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

_JSONL_CACHE = {}  # path -> {"archives", "pos", "head", "entries"}
_JSONL_LOCK = threading.Lock()
JSONL_KEEP = 60000  # T-1046: rows kept per log, the newest ones


def _parse_jsonl(text_lines):
    entries = []
    for line in text_lines:
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def _read_jsonl(path):
    with _JSONL_LOCK:   # the server answers polls in parallel: one reader updates the cache at a time
        return _read_jsonl_locked(path)


def _read_jsonl_locked(path):
    """T-1042: a poll reads only the bytes added since the last one. A full read happens the first time, when a day is
    archived, or when the file was rewritten (shorter, or another first line)."""
    archives = list(log_archive.archives(path))
    try:
        with open(path, "rb") as f:
            head = f.readline(200)
            size = f.seek(0, os.SEEK_END)
            c = _JSONL_CACHE.get(path)
            if c and c["archives"] == archives and size >= c["pos"] and head.startswith(c["head"]):
                f.seek(c["pos"])
                data = f.read()
                end = data.rfind(b"\n") + 1  # a half written last line waits for the next poll
                if end:
                    c["entries"] += _parse_jsonl(data[:end].decode("utf-8", "replace").splitlines())
                    c["pos"] += end
                    del c["entries"][:-JSONL_KEEP]
                return list(c["entries"])
            entries = _parse_jsonl(log_archive.lines(path))
            f.seek(0)
            data = f.read()
    except OSError:
        _JSONL_CACHE.pop(path, None)
        return _parse_jsonl(log_archive.lines(path))
    end = data.rfind(b"\n") + 1
    del entries[:-JSONL_KEEP]
    if end:
        if data[end:].strip():
            entries = entries[:-1] if _parse_jsonl([data[end:].decode("utf-8", "replace")]) else entries
        _JSONL_CACHE[path] = {"archives": archives, "pos": end, "head": head[:end], "entries": entries}
    return list(entries)


def _console_runtime_settings():
    defaults = {
        "console": {"language": "en", "palette": "dark", "page_size": 20},
        "skills": {"enabled": [], "learn_mode": "gated", "second_brain": False},
    }
    try:
        kc = _kit_config_mod()
        if kc is None:
            return defaults
        cfg, _note = kc.load(PROJECT_DIR)
        c = cfg.get("console") if isinstance(cfg.get("console"), dict) else {}
        s = cfg.get("skills") if isinstance(cfg.get("skills"), dict) else {}
        lang = c.get("language") if c.get("language") in ("it", "en", "es-419", "pt-BR", "fr", "de", "ja", "ru", "zh-Hans", "ko") else "en"
        pal = c.get("palette") if c.get("palette") in ("dark", "light", "contrast") else "dark"
        ps = c.get("page_size")
        ps = ps if isinstance(ps, int) and not isinstance(ps, bool) and 5 <= ps <= 200 else 20
        enabled = s.get("enabled")
        if not isinstance(enabled, list) or any(not isinstance(x, str) for x in enabled):
            enabled = []
        enabled = [x.strip() for x in enabled if isinstance(x, str) and x.strip()]
        lm = s.get("learn_mode") if s.get("learn_mode") in ("every-change", "gated") else "gated"
        sb = s.get("second_brain") if isinstance(s.get("second_brain"), bool) else False
        return {"console": {"language": lang, "palette": pal, "page_size": ps},
                "skills": {"enabled": enabled, "learn_mode": lm, "second_brain": sb}}
    except Exception:
        return defaults


_STAMP_RE = re.compile(rb"""((?:textContent|KIT_VERSION)\s*=\s*["'])v\d+\.\d+\.\d+(?=["'])""")


def _inject_kit_version(body):
    """T-849: the number stamped in a page file can lag behind (a release or a sync that skipped that page); what is served
    always says the version in Claude/KIT-VERSION. No file, or a strange content, leaves the page unchanged."""
    try:
        with open(os.path.join(os.path.dirname(ROOT), "KIT-VERSION"), "rb") as f:
            v = f.read().strip()
    except OSError:
        return body
    if not re.fullmatch(rb"\d+\.\d+\.\d+", v):
        return body
    return _STAMP_RE.sub(lambda m: m.group(1) + b"v" + v, body)


# T-864: static page text. One token per comment, script/style block (skipped) or start tag; the .ps1 server uses the same.
_I18N_TOKEN_RE = re.compile(r"""<!--.*?-->|<(script|style)\b(?:[^>"']|"[^"]*"|'[^']*')*>.*?</\1\s*>|<([A-Za-z][\w:-]*)((?:[^>"']|"[^"]*"|'[^']*')*)>""", re.I | re.S)
_I18N_ATTR_RE = re.compile(r"""([^\s"'=<>/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?""")
_I18N_VOID = ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr")


def _i18n_escape(v):
    return v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#x27;")


# T-763: a <script type="application/json" data-i18n-json> block holds {"key": "English"}; the server replaces each value
# that the catalog has. The page script reads the block with JSON.parse. The .ps1 server does the same.
_I18N_JSON_PAIR_RE = re.compile(r'"([^"\\]+)"(\s*:\s*)"((?:[^"\\]|\\.)*)"')


def _i18n_json_pair(p, catalog):
    v = catalog.get(p.group(1))
    if not isinstance(v, str):
        return p.group(0)
    return '"%s"%s"%s"' % (p.group(1), p.group(2), json.dumps(v, ensure_ascii=False)[1:-1].replace("<", "\\u003c"))


def _translate_page(body, page_path, lang):
    """Returns the page with data-i18n text, data-i18n-title and data-i18n-placeholder taken from
    i18n/<lang>/console.<page>.json. English, no catalog or nothing to replace: the same bytes. A missing key stays
    English, and so does a data-i18n element that has child elements or comments (mark the inner elements instead)."""
    if lang == "en":
        return body
    page = os.path.splitext(os.path.basename(page_path))[0]
    page = re.sub(r"^(agent-console-|console-)", "", page)
    dirs = [os.path.join(os.path.dirname(ROOT), "i18n")]   # a project: Claude/i18n
    template = os.path.dirname(os.path.dirname(ROOT))
    if os.path.basename(template) == "project-template":   # the kit folder itself: i18n/
        dirs.append(os.path.join(os.path.dirname(template), "i18n"))
    catalog = None
    for d in dirs:
        try:
            with open(os.path.join(d, lang, "console.%s.json" % page), encoding="utf-8-sig") as f:
                catalog = json.load(f)
            break
        except (OSError, ValueError):
            continue
    if not isinstance(catalog, dict):
        return body
    try:
        html = body.decode("utf-8")
    except UnicodeDecodeError:
        return body

    def value(key):
        v = catalog.get(key)
        return _i18n_escape(v) if isinstance(v, str) else None

    edits = []   # (start, end, new text), in page order
    for m in _I18N_TOKEN_RE.finditer(html):
        tag, attrs = m.group(2), m.group(3)
        if m.group(1) and m.group(1).lower() == "script":   # T-763: a JSON block the page's script reads
            head_end = html.find(">", m.start()) + 1
            if head_end > m.start() and "data-i18n-json" in html[m.start():head_end]:
                close = html.rfind("</script", head_end, m.end())
                if close >= 0:
                    inner = html[head_end:close]
                    new_inner = _I18N_JSON_PAIR_RE.sub(lambda p: _i18n_json_pair(p, catalog), inner)
                    if new_inner != inner:
                        edits.append((head_end, close, new_inner))
            continue
        if not tag or "data-i18n" not in attrs:
            continue
        found = {a.group(1).lower(): a for a in _I18N_ATTR_RE.finditer(attrs)}
        key_of = lambda n: (found[n].group(2) or found[n].group(3) or found[n].group(4)) if n in found else None
        for name in ("title", "placeholder"):
            v = value(key_of("data-i18n-" + name))
            if v is not None and name in found:
                a = found[name]
                edits.append((m.start(3) + a.start(), m.start(3) + a.end(), '%s="%s"' % (name, v)))
        v = value(key_of("data-i18n"))
        if v is None or tag.lower() in _I18N_VOID or attrs.endswith("/"):
            continue
        end = html.find("<", m.end())
        if end < 0 or not re.compile(r"</%s[\s>]" % re.escape(tag), re.I).match(html, end):
            continue
        text = html[m.end():end]
        lead = text[:len(text) - len(text.lstrip())]
        tail = text[len(text.rstrip()):] if text.strip() else ""
        edits.append((m.end(), end, lead + v + tail))
    if not edits:
        return body
    for start, end, new in sorted(edits, reverse=True):
        html = html[:start] + new + html[end:]
    return html.encode("utf-8")


def _inject_console_settings(html_bytes):
    try:
        h = html_bytes.decode("utf-8")
    except Exception:
        return html_bytes
    cfg = _console_runtime_settings()
    cset = cfg.get("console", {})
    lang = str(cset.get("language", "en"))
    pal = str(cset.get("palette", "dark"))
    ps = str(cset.get("page_size", 20))
    payload = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    snippet = (
        "<script>window.__KIT_CONSOLE_SETTINGS=" + payload + ";"
        "(function(){var c=window.__KIT_CONSOLE_SETTINGS||{};var k=c.console||{};var d=document.documentElement;"
        "d.setAttribute('data-console-language',k.language||'en');"
        "d.setAttribute('data-console-palette',k.palette||'dark');"
        "d.setAttribute('data-console-page-size',String(k.page_size||20));"
        "d.lang=(k.language||'en');"
        "var pal=k.palette||'dark';var css='';"
        "if(pal==='light'){css=':root{--bg:#f4f7fb;--panel:#ffffff;--panel2:#eef3f8;--text:#182230;--dim:#5b6b7f;--line:#c9d7e6;--cyan:#0b7285;--green:#1f8a4c;--amber:#b7791f;--red:#c53030;--blue:#2b6cb0;--violet:#6b46c1;--magenta:#b83280;}body{background:var(--bg)!important;color:var(--text)!important;}';}"
        "if(pal==='contrast'){css=':root{--bg:#000;--panel:#000;--panel2:#111;--text:#fff;--dim:#ddd;--line:#fff;--cyan:#0ff;--green:#0f0;--amber:#ff0;--red:#f66;--blue:#7bf;--violet:#d8f;--magenta:#f8d;}body{background:#000!important;color:#fff!important;}a{color:#0ff!important;}';}"
        "if(css){var st=document.createElement('style');st.id='kit-console-palette';st.textContent=css;document.head.appendChild(st);}"
        "})();</script>"
    )
    h = re.sub(
        r'<html\b([^>]*)>',
        lambda m: '<html%s data-console-language="%s" data-console-palette="%s" data-console-page-size="%s" data-console-build="%s">' % (
            re.sub(r'\sdata-console-(language|palette|page-size|build)="[^"]*"', '', m.group(1)),
            lang, pal, ps, BUILD_ID),
        h, count=1, flags=re.I)
    if "</head>" in h:
        h = h.replace("</head>", snippet + "</head>", 1)
    else:
        h = snippet + h
    build_line = '<div id="consoleBuild" style="padding:4px 4px 0;font-size:10px;color:var(--dim);opacity:.75">build %s</div>' % BUILD_ID
    if "</body>" in h:
        h = h.replace("</body>", build_line + "</body>", 1)
    else:
        h = h + build_line
    return h.encode("utf-8")


def _filter_skills_data(d):
    cfg = _console_runtime_settings().get("skills", {})
    enabled = cfg.get("enabled") or []
    learn_mode = cfg.get("learn_mode", "gated")
    second_brain = bool(cfg.get("second_brain", False))
    d["console_settings"] = _console_runtime_settings().get("console", {})
    d["skills_settings"] = {"enabled": enabled, "learn_mode": learn_mode, "second_brain": second_brain}
    if isinstance(d.get("genres"), list) and enabled:
        allow = {str(x).strip().lower() for x in enabled}
        d["genres_all"] = len(d["genres"])
        d["genres"] = [g for g in d["genres"] if str(g.get("slug") or g.get("name") or "").strip().lower() in allow]
        d["genres_filtered_out"] = d["genres_all"] - len(d["genres"])
    if not second_brain:
        d["brain"] = {"on": False, "pages": 0, "pending": 0, "disabled_by_setting": True}
    d["learn_mode"] = learn_mode
    return d


def _kit_numbers():
    """Numbers for the Console's kit strip. agents, skills, MCP tools and proven recipes come from the copy of kit-stats.json that ships with the kit
    (Claude/community/kit-stats.json, written by tool/build_kit_stats.py); lessons are counted from the lessons this machine really has
    (the shipped ones plus yours), and fall back to the shipped number. Never raises: a missing number is None and the page leaves it out."""
    out = {"agents": None, "skills": None, "lessons": None, "recipes": None, "mcp_tools": None, "version": None, "brain": None,
           "free_tokens_today": None, "free_tokens_total": None}
    try:
        with open(os.path.join(os.path.dirname(ROOT), "community", "kit-stats.json"), encoding="utf-8") as f:
            k = json.load(f)
        out.update({"agents": k.get("agents"), "skills": k.get("skills"), "lessons": k.get("lessons"), "recipes": k.get("recipes_earlier_uefn"),
                    "mcp_tools": k.get("mcp_tools"), "version": k.get("version")})
    except (OSError, ValueError, AttributeError):
        pass
    try:  # one source of truth: agents and skills are what is really installed (the same count the Architecture page shows); kit-stats.json is only the fallback
        import architecture_data
        _reg = architecture_data.registry(os.path.dirname(ROOT))
        for _k in ("agents", "skills"):
            if _reg.get(_k):
                out[_k] = len(_reg[_k])
    except Exception:
        pass
    try:
        if skills_lib is not None:
            n = skills_lib.summary()["totals"]["patterns"]
            if isinstance(n, int) and n > 0:
                out["lessons"] = n
            br = skills_lib.second_brain_state()
            cfg = _console_runtime_settings().get("skills", {})
            if not cfg.get("second_brain", False):
                br = {"on": False, "pages": 0, "pending": 0, "disabled_by_setting": True}
            out["brain"] = br
    except Exception:
        pass
    try:
        with open(os.path.join(os.path.dirname(ROOT), "community", "free-tokens.json"), encoding="utf-8") as f:
            ft = json.load(f)
        out["free_tokens_today"] = ft.get("today")
        out["free_tokens_total"] = ft.get("total")
    except (OSError, ValueError, AttributeError):
        pass
    return out


def _read_json_object(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if content:
            return content
    return default


def _kit_status():
    """Is a newer kit installed in the user profile than this project's files? (v1.86.8)"""
    def rd(path):
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            return ""
    tpl = os.environ.get("UEFN_KIT_TEMPLATE") or os.path.join(os.path.expanduser("~"), ".claude", "kit-template")
    proj_v = rd(os.path.join(PROJECT_DIR, "Claude", "KIT-VERSION"))
    tpl_v = rd(os.path.join(tpl, "Claude", "KIT-VERSION"))
    def t(v):
        return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) or (0,)
    return {"project": proj_v, "template": tpl_v, "outdated": bool(tpl_v) and t(tpl_v) > t(proj_v)}


def ensure_router():
    """v1.124.7: start the Dream Router (free models) when it is not running or an older version is running."""
    try:
        dr = os.path.join(os.path.expanduser("~"), ".claude", "hooks", "dream_router.py")
        if not os.path.isfile(dr):
            return
        want = ""
        with open(dr, encoding="utf-8") as f:
            m = re.search(r'^VERSION = "([0-9.]+)"', f.read(), re.M)
            want = m.group(1) if m else ""
        have = ""
        try:
            with urllib.request.urlopen("http://127.0.0.1:8787/health", timeout=2) as r:
                have = json.loads(r.read().decode("utf-8")).get("version", "")
        except (OSError, ValueError):
            pass
        if have and have == want:
            return
        import subprocess
        if have:
            try:
                urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8787/router/quit", data=b"{}", method="POST", headers={"X-Router-Action": "1"}), timeout=3).close()
                time.sleep(0.8)
            except OSError:
                pass
        kw = {"creationflags": 0x08000000} if os.name == "nt" else {"start_new_session": True}
        _spawn([sys.executable, dr, "supervise"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
    except Exception:
        pass


# ---- T-105: server-side token ledger -------------------------------------------------------------
# The pages measure tokens per task only while a browser tab is open. This ledger polls the router
# every LEDGER_POLL_SECONDS and adds the positive change of each model's input+output counter to the
# active task (paid = provider "claude-plan", free = everything else). Pure functions first (tested
# in tests/test_token_ledger.py), the thread and the HTTP endpoint below use them.
def ledger_totals(models):
    """{"provider/model": input+output} for every row of the router's per-model list."""
    out = {}
    for m in models or []:
        if not isinstance(m, dict):
            continue
        try:
            out[str(m.get("provider", "")) + "/" + str(m.get("model", ""))] = int(m.get("input") or 0) + int(m.get("output") or 0)
        except (TypeError, ValueError):
            continue
    return out


def ledger_deltas(prev, cur):
    """Return (paid, free) added since prev. A counter that is new or went down (router restart,
    72 h window rollover) only re-baselines: it never yields a negative number or a bogus jump."""
    paid = free = 0
    for key, now in cur.items():
        if key not in prev or now < prev[key]:
            continue
        d = now - prev[key]
        if key.startswith("claude-plan/"):
            paid += d
        else:
            free += d
    return paid, free


def ledger_cache_totals(models):
    """{"provider/model": cache tokens} from the router's per-model list."""
    out = {}
    for m in models or []:
        if not isinstance(m, dict):
            continue
        try:
            out[str(m.get("provider", "")) + "/" + str(m.get("model", ""))] = {
                "cache_read": int(m.get("cache_read") or 0),
                "cache_creation": int(m.get("cache_creation") or 0)}
        except (TypeError, ValueError):
            continue
    return out


def ledger_cache_deltas(prev, cur):
    """Positive cache-token changes since prev, split by paid provider and by cache kind."""
    out = {"paid_read": 0, "paid_creation": 0, "free_read": 0, "free_creation": 0}
    for key, now in cur.items():
        old = prev.get(key) or {}
        for field, bucket in (("cache_read", "read"), ("cache_creation", "creation")):
            d = max(0, int(now.get(field) or 0) - int(old.get(field) or 0))
            out[("paid_" if key.startswith("claude-plan/") else "free_") + bucket] += d
    return out


def ledger_apply(ledger, models, task_id, release_id="", now_iso=None):
    """Fold one router sample into the ledger dict (in place) and return it.

    T-204: tokens go to the active task AND the active release. Release totals are never charged to
    the old catch-all task RELEASE-CLOSED. Paid tokens and both cache kinds are recorded as well.
    """
    ledger.setdefault("total", {"paid": 0, "free": 0})
    ledger.setdefault("tasks", {})
    ledger.setdefault("releases", {})
    ledger.setdefault("cache_total", {"paid": 0, "free": 0, "cache_read": 0, "cache_creation": 0})
    cur = ledger_totals(models)
    paid, free = ledger_deltas(ledger.get("last") or {}, cur)
    cache = ledger_cache_totals(models)
    prev_cache = ledger.get("last_cache")
    cd = (ledger_cache_deltas(prev_cache, cache) if isinstance(prev_cache, dict)
          else {"paid_read": 0, "paid_creation": 0, "free_read": 0, "free_creation": 0})
    paid += cd["paid_read"] + cd["paid_creation"]
    free += cd["free_read"] + cd["free_creation"]
    ledger["last"] = cur
    ledger["last_cache"] = cache
    ledger["active_task"] = task_id or ""
    ledger["active_release"] = release_id or ""
    ledger["updated"] = now_iso or datetime.now(timezone.utc).isoformat()
    ledger["total"]["paid"] += paid
    ledger["total"]["free"] += free
    ct = ledger["cache_total"]
    ct["paid"] += cd["paid_read"] + cd["paid_creation"]
    ct["free"] += cd["free_read"] + cd["free_creation"]
    ct["cache_read"] += cd["paid_read"] + cd["free_read"]
    ct["cache_creation"] += cd["paid_creation"] + cd["free_creation"]
    task_key = task_id if task_id and task_id != "RELEASE-CLOSED" else ""
    if (paid or free) and task_key:
        t = ledger["tasks"].setdefault(task_key, {"paid": 0, "free": 0})
        t["paid"] += paid
        t["free"] += free
    if release_id:
        r = ledger["releases"].setdefault(release_id, {"paid": 0, "free": 0, "cache_read": 0, "cache_creation": 0})
        r["paid"] += paid
        r["free"] += free
        r["cache_read"] += cd["paid_read"] + cd["free_read"]
        r["cache_creation"] += cd["paid_creation"] + cd["free_creation"]
    return ledger


def ledger_load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def ledger_save(path, ledger):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(ledger, f)
    os.replace(tmp, path)


def _active_task_id():
    try:
        with open(ACTIVE_TASK_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def _release_key(name):
    m = re.search(r"R(\d+)", str(name))
    return (int(m.group(1)) if m else 10 ** 6, str(name))


def _active_release(path=None):
    """Active release from ROADMAP.md: lowest-numbered release with an In progress task, else To do."""
    path = path or os.path.join(DOCS_DIR, "ROADMAP.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return ""
    hits = {"in progress": [], "planned": [], "to do": []}
    for line in text.splitlines():
        if not re.match(r"^\|\s*T-\d+\s*\|", line, re.I):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            continue
        status = cells[-6].split(" - ")[0].strip().lower()
        if status in hits and cells[-3]:
            hits[status].append(cells[-3])
    for status in ("in progress", "planned", "to do"):
        if hits[status]:
            return sorted(hits[status], key=_release_key)[0]
    return ""


def ledger_poll_once(path=None, fetch=None, task_id=None, release_id=None, min_gap=0):
    """One poll: fetch router state, update and save the ledger. Returns the ledger or None on error."""
    path = path or LEDGER_FILE
    try:
        state = (fetch or (lambda: _http_get_json(ROUTER_STATE_URL, timeout=5)))()
        ledger = ledger_load(path)
        before = json.dumps(dict(ledger, updated=None), sort_keys=True)
        ledger = ledger_apply(ledger, (state or {}).get("models"),
                              _active_task_id() if task_id is None else task_id,
                              _active_release() if release_id is None else release_id)
        # a skipped write loses nothing: the next poll counts again from the saved baseline
        changed = json.dumps(dict(ledger, updated=None), sort_keys=True) != before
        if not os.path.isfile(path) or (changed and time.time() - os.path.getmtime(path) >= min_gap):
            ledger_save(path, ledger)
        return ledger
    except Exception:
        return None  # router down or file locked: try again at the next poll


def is_kit_template(project_dir):
    """The kit's own project-template ships to every user: a console run from there must not write the owner's totals in it."""
    project_dir = os.path.abspath(project_dir)
    return (os.path.basename(project_dir) == "project-template"
            and os.path.isfile(os.path.join(os.path.dirname(project_dir), "publish.ps1")))


def _ledger_loop():
    if is_kit_template(PROJECT_DIR):
        return
    while True:
        ledger_poll_once(min_gap=LEDGER_SAVE_SECONDS)
        time.sleep(LEDGER_POLL_SECONDS)


# T-089: GET/POST /config, the kit settings (tools/kit_config.py) for the Configurazione page.
def _kit_config_mod():
    """kit_config.py: next to this file, in the project's tools/, or in the kit repo's tools/. None when missing."""
    for d in (ROOT, os.path.join(PROJECT_DIR, "tools"), os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "tools")):
        if os.path.isfile(os.path.join(d, "kit_config.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            import kit_config
            return kit_config
    return None


# T-695: GET /pipeline-status (read-only) and POST /pipeline-control (stop/start) for the automatic pipeline.
SLOW_STEP_S = 600


def _guardian_mod():
    """pipeline_guardian.py (pid_alive, lock_state): the project's tools/, or the kit repo's tools/. None when missing."""
    env = os.environ.get("PIPELINE_GUARDIAN")
    cands = [os.path.dirname(env)] if env else []
    cands += [os.path.join(PROJECT_DIR, "tools"), os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "tools")]
    for d in cands:
        if d and os.path.isfile(os.path.join(d, "pipeline_guardian.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            import pipeline_guardian
            return pipeline_guardian
    return None


def _lab_dir():
    env = os.environ.get("UEFN_LAB")
    if env:
        return os.path.abspath(env)
    claude = os.path.join(PROJECT_DIR, "Claude")
    return claude if os.path.isdir(claude) else os.path.dirname(ROOT)


def _router_up(path=None):
    path = path or os.path.join(os.path.expanduser("~"), ".dream-router", "guardian.json")
    gm = _guardian_mod()
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return False
    if isinstance(d, dict) and isinstance(d.get("pid"), int) and gm:
        return bool(gm.pid_alive(d["pid"]))
    return isinstance(d, dict)


def pipeline_status(lab=None, now=None, router_path=None):
    """Green / yellow / red for the automatic pipeline. Logic of pid_alive and lock_state stays in pipeline_guardian."""
    import time as _t
    gm = _guardian_mod()
    lab = lab or _lab_dir()
    now = _t.time() if now is None else now
    out = {"state": "red", "reason": "", "guardian": {"pid": None, "alive": False, "cycle": None, "status": None, "interval_min": None, "last_cycle_age_s": None},
           "lock": {"pid": None, "alive": False, "state": None}, "stop_file": os.path.isfile(os.path.join(lab, "STOP")),
           "components": [], "router": {"up": _router_up(router_path)}}
    if gm is None:
        out["reason"] = "The pipeline tools were not found."
        return out
    hb = gm.read_heartbeat(lab)
    interval = hb.get("interval_min") if isinstance(hb.get("interval_min"), (int, float)) and hb.get("interval_min") > 0 else 5
    ts = hb.get("ts") if isinstance(hb.get("ts"), (int, float)) else None
    age = max(0.0, now - ts) if ts is not None else None
    alive = bool(gm.pid_alive(hb.get("pid")))
    out["guardian"] = {"pid": hb.get("pid"), "alive": alive, "cycle": hb.get("cycle"), "status": hb.get("status"),
                       "interval_min": interval, "last_cycle_age_s": None if age is None else round(age, 1)}
    steps = hb.get("steps") if isinstance(hb.get("steps"), list) else []
    out["components"] = [{"name": str(s.get("name")), "result": str(s.get("result")), "elapsed_s": s.get("elapsed")}
                         for s in steps if isinstance(s, dict)]
    lock_data = gm.read_lock(lab)
    lock_pid = lock_data.get("pid") or lock_data.get("running")   # T-842: a manual lock set over a running guardian
    lstate = None
    if lock_pid is not None:
        # The console's own reading: a live pid holding a lock whose file has not been touched for 2.5 cycle intervals is "hung".
        # (The guardian's lock_state answers a different question: may a dead owner's lock be reclaimed. Its 'live'/'stale' words are not shown here.)
        try:
            lock_mtime = os.path.getmtime(gm.lock_path(lab))
        except OSError:
            lock_mtime = None
        if lock_mtime is not None and gm.pid_alive(lock_pid) and now - lock_mtime > 2.5 * max(60.0, float(interval) * 60.0):
            lstate = "hung"
    out["lock"] = {"pid": lock_pid, "alive": bool(gm.pid_alive(lock_pid)), "state": lstate}
    # T-842: what the Lock switch shows: is there a lock, was it set by hand, how old is it, and in which lab folder
    out["lab"] = lab
    try:
        age_s = max(0.0, now - os.path.getmtime(gm.lock_path(lab)))
    except OSError:
        age_s = None
    out["lock"].update({"present": age_s is not None, "manual": bool(gm.read_lock(lab).get("manual")),
                        "age_s": None if age_s is None else round(age_s)})
    iv_s = interval * 60.0
    # A guardian that has not finished its first cycle is not in the heartbeat yet: the lock tells it is there.
    if not alive and out["lock"]["alive"] and not out["stop_file"]:
        out["guardian"].update({"pid": lock_pid, "alive": True, "last_cycle_age_s": None})
        out["components"] = _pipeline_steps_since_start(lab, lock_pid)
        try:
            minutes = int(max(0.0, now - os.path.getmtime(gm.lock_path(lab))) // 60)
        except OSError:
            minutes = 0
        last = out["components"][-1]["name"] if out["components"] else "none"
        out["state"] = "yellow"
        if minutes * 60 > 2 * iv_s:
            out["reason"] = "Looks stuck: first cycle open for %d min, last finished step: %s." % (minutes, last)
        else:
            out["reason"] = "Running: first cycle in progress (%d min), last finished step: %s." % (minutes, last)
        return out
    bad = [c for c in out["components"] if c["result"] != "ok"]
    slow = [c for c in out["components"] if isinstance(c["elapsed_s"], (int, float)) and c["elapsed_s"] > SLOW_STEP_S]
    if out["stop_file"]:
        if alive or out["lock"]["alive"]:
            out["guardian"]["alive"] = True
            out["reason"] = "A stop was requested: the pipeline stops at its next cycle."
        else:
            out["reason"] = "Stopped. Turn the switch on to run it again."
    elif not alive:
        out["reason"] = "No automatic pipeline is running."
    elif age is None or age > 4 * iv_s:
        out["reason"] = "The pipeline has not reported for more than 4 cycles."
    elif lock_pid is not None and not out["lock"]["alive"]:
        out["reason"] = "The pipeline lock belongs to a process that is gone."
    elif bad:
        out["state"] = "yellow"
        out["reason"] = "Running, but %s did not finish well (%s)." % (bad[0]["name"], bad[0]["result"])
    elif slow:
        out["state"] = "yellow"
        out["reason"] = "Running, but %s is slow (%d s)." % (slow[0]["name"], int(slow[0]["elapsed_s"]))
    elif lstate == "hung":
        out["state"] = "yellow"
        out["reason"] = "Running, but the pipeline looks stuck."
    elif age > 2.5 * iv_s:
        out["state"] = "yellow"
        out["reason"] = "Running, but the last cycle is late."
    else:
        out["state"] = "green"
        out["reason"] = "The automatic pipeline is running well."
    _add_workers(out, lab)
    return out


def _add_workers(out, lab):
    """T-796: which worker programs exist (logs/workers-status.json, written by the watchdog). A missing worker is said plainly,
    never an error of the whole pipeline; with no worker at all the box turns yellow and says what to do."""
    try:
        with open(os.path.join(lab, "logs", "workers-status.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return
    lines = data.get("lines") if isinstance(data.get("lines"), dict) else {}
    out["workers"] = {"setting": data.get("setting"), "lines": lines}
    if data.get("none") and lines.get("none"):
        if out["state"] == "green":
            out["state"] = "yellow"
        out["reason"] = lines["none"]
    elif lines:
        out["reason"] = (out["reason"] + " " + "; ".join(str(v) for k, v in sorted(lines.items(), reverse=True) if k != "none") + ".").strip()


def _pipeline_steps_since_start(lab, pid):
    """Steps the guardian with this pid has finished, read from its log (the heartbeat is written only at the end of a cycle)."""
    lines = [ln.rstrip("\r\n") for ln in log_archive.tail(os.path.join(lab, "logs", "pipeline-guardian.log"), 300)]
    start = None
    for i, line in enumerate(lines):
        if " guardian v" in line and "(pid %s," % pid in line:
            start = i
    if start is None:
        return []
    steps = []
    for line in lines[start + 1:]:
        m = re.search(r"cycle \d+ \| (\w+) \| (.+)$", line)
        if m:
            steps.append({"name": m.group(1), "result": m.group(2).strip(), "elapsed_s": None})
    return steps


def pipeline_control(action, lab=None, who="console", launcher=None, wait_s=None, sleep=None, confirm=False):
    """stop = write LAB/STOP (never kills). start = remove STOP and, only when no guardian is alive, start the loop hidden."""
    import time as _t
    sleep = sleep or _t.sleep
    gm = _guardian_mod()
    lab = lab or _lab_dir()
    stop_file = os.path.join(lab, "STOP")
    log = os.path.join(lab, "logs", "pipeline-guardian.log")

    def note(msg):
        try:
            os.makedirs(os.path.dirname(log), exist_ok=True)
            with open(log, "a", encoding="utf-8", newline="\n") as f:
                f.write("%s console: %s (by %s)\n" % (_t.strftime("%Y-%m-%d %H:%M:%S"), msg, who))
        except OSError:
            pass

    if action in ("lock", "unlock"):   # T-842: the logic is in pipeline_guardian
        if not gm or not hasattr(gm, "set_manual_lock"):
            return 500, {"ok": False, "error": "The pipeline tools were not found."}
        try:
            res = gm.set_manual_lock(lab, by=who) if action == "lock" else gm.remove_lock(lab, by=who, confirm=confirm)
        except OSError as e:
            return 500, {"ok": False, "error": "could not write the lock: %s" % type(e).__name__}
        return (200 if res["ok"] else 409), res
    if action not in ("start", "stop"):
        return 400, {"ok": False, "error": "action must be start, stop, lock or unlock"}
    if action == "stop":
        try:
            os.makedirs(lab, exist_ok=True)
            with open(stop_file, "w", encoding="utf-8", newline="\n") as f:
                f.write("")
        except OSError as e:
            return 500, {"ok": False, "error": "could not write the stop file: %s" % type(e).__name__}
        note("stop requested (STOP file written)")
        return 200, {"ok": True, "message": "Stop requested: the pipeline stops at its next cycle."}
    running = None
    if gm:
        for pid in (gm.read_lock(lab).get("pid"), gm.read_heartbeat(lab).get("pid")):
            if pid and gm.pid_alive(pid):
                running = pid
                break
    if running:
        if os.path.isfile(stop_file):
            try:
                os.remove(stop_file)
            except OSError as e:
                return 500, {"ok": False, "error": "could not remove the stop file: %s" % type(e).__name__}
            note("stop request cancelled, guardian pid %s keeps running" % running)
            return 200, {"ok": True, "message": "Stop cancelled: the pipeline keeps running.", "stop_removed": True, "launched": False}
        note("start refused: a guardian is already alive (pid %s)" % running)
        return 409, {"ok": False, "error": "The pipeline is already running (pid %s)." % running}
    removed = False
    try:
        if os.path.isfile(stop_file):
            os.remove(stop_file)
            removed = True
    except OSError as e:
        return 500, {"ok": False, "error": "could not remove the stop file: %s" % type(e).__name__}
    # T-795: the command is always built here from what is known now (this Python, the guardian script found, this lab).
    # A hand-written plan/START-KIT-GUARDIAN-LOOP.cmd is never run: it held fixed paths of another machine.
    script = getattr(gm, "__file__", None) if gm else None
    if not script:
        note("start: STOP removed, pipeline_guardian.py not found")
        return 200, {"ok": True, "message": "Stop removed, but pipeline_guardian.py was not found.", "stop_removed": removed, "launched": False}
    if not os.path.isdir(lab):
        note("start failed: the lab folder does not exist: %s" % lab)
        return 500, {"ok": False, "error": "The lab folder does not exist: %s" % lab, "stop_removed": removed, "launched": False}
    if os.path.isfile(os.path.join(lab, "plan", "START-KIT-GUARDIAN-LOOP.cmd")):
        note("old launcher ignored: plan/START-KIT-GUARDIAN-LOOP.cmd (Start builds the command itself)")
    cmd = [sys.executable, script, "supervise", "--lab", lab]
    try:
        (launcher or _launch_hidden)(cmd, lab)
    except OSError as e:
        note("start failed: %s" % type(e).__name__)
        return 500, {"ok": False, "error": "could not start the pipeline: %s" % type(e).__name__}
    wait = (8.0 if launcher is None else 0.0) if wait_s is None else wait_s
    if wait > 0:
        end, alive = _t.time() + wait, False
        while True:
            for pid in (gm.read_lock(lab).get("pid"), gm.read_heartbeat(lab).get("pid")):
                if pid and gm.pid_alive(pid):
                    alive = True
            if alive or _t.time() >= end:
                break
            sleep(0.25)
        if not alive:
            last = ""
            try:
                with open(log, encoding="utf-8", errors="replace") as f:
                    rows = [x.strip() for x in f.read().splitlines()[-30:] if x.strip() and " console: " not in x]
                last = rows[-1] if rows else ""
            except OSError:
                pass
            why = "The guardian exited at once: %s" % (last or "it wrote no log line")
            note("start failed: " + why)
            return 500, {"ok": False, "error": why, "stop_removed": removed, "launched": True}
    note("start requested (STOP removed=%s, guardian started)" % removed)
    return 200, {"ok": True, "message": "Start requested.", "stop_removed": removed, "launched": True}


def _spawn(cmd, **kw):
    """T-1046: every process the console starts is waited for in the background, so no finished child stays behind."""
    import subprocess
    import threading
    p = subprocess.Popen(cmd, **kw)
    threading.Thread(target=p.wait, daemon=True).start()
    return p


def _launch_hidden(cmd, lab):
    import subprocess
    kw = {"cwd": lab, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    direct = isinstance(cmd, (list, tuple))  # the guardian command itself, or the path of a launcher file
    if os.name == "nt":
        kw["creationflags"] = 0x08000000 | 0x00000008  # CREATE_NO_WINDOW | DETACHED_PROCESS
        _spawn(list(cmd) if direct else ["cmd", "/c", cmd], **kw)  # does not block
    else:
        kw["start_new_session"] = True
        _spawn(list(cmd) if direct else ["sh", cmd], **kw)


def _config_leaves(kc, cfg):
    """{dotted key: description} of every setting the console may change: the defaults' leaves plus keys already set under a risky section."""
    out = {}
    for sec, vals in kc.defaults().items():
        if not isinstance(vals, dict):
            continue
        desc = vals.get("description", "")
        for k in vals:
            if k != "description":
                out["%s.%s" % (sec, k)] = desc

    def walk(prefix, node, desc):
        for k, v in node.items():
            key = prefix + k
            if isinstance(v, dict):
                walk(key + ".", v, desc)
            else:
                out.setdefault(key, desc)
    for r in kc.RISKY_KEYS:
        if isinstance(cfg.get(r), dict):
            walk(r + ".", cfg[r], "Risky setting (changing it needs confirm=true).")
    return out


def _config_get(kc):
    cfg, note = kc.load(PROJECT_DIR)
    items = []
    for key, desc in sorted(_config_leaves(kc, cfg).items()):
        cur = cfg
        for part in key.split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        dflt = kc.defaults()
        for part in key.split("."):
            dflt = dflt.get(part) if isinstance(dflt, dict) else None
        items.append({"key": key, "value": cur, "default": dflt, "source": kc.source(key, PROJECT_DIR), "description": desc, "risky": kc.is_risky(key)})
    return {"ok": True, "note": note, "settings": items}


def _config_history(kc, n=20):
    """GET /config/history?n= — returns last n changes via kit_config.history()."""
    try:
        n = max(1, min(int(n), 200))
    except (ValueError, TypeError):
        n = 20
    return {"ok": True, "history": kc.history(n, PROJECT_DIR)}


def _config_source(kc, key):
    """GET /config/source?key= — returns where a key's value comes from via kit_config.source()."""
    if not key:
        return {"ok": False, "error": "key required"}
    return {"ok": True, "source": kc.source(key, PROJECT_DIR)}


def _config_set(kc, body):
    """Returns (http code, answer). One key per call; unknown key 400, invalid value 400, risky key without confirm=true 403."""
    key = body.get("key")
    if not isinstance(key, str) or "value" not in body:
        return 400, {"ok": False, "error": "body must be {\"key\": ..., \"value\": ...}"}
    cfg, _note = kc.load(PROJECT_DIR)
    if key not in _config_leaves(kc, cfg):
        return 400, {"ok": False, "error": "unknown setting '%s'" % key}
    if key == "budget.weekly_used_pct":
        return 400, {"ok": False, "error": "budget.weekly_used_pct is owner-only data, the kit never writes it"}
    value = body["value"]
    dflt = kc.defaults()
    for part in key.split("."):
        dflt = dflt.get(part) if isinstance(dflt, dict) else None
    if not key.startswith("debug.") and dflt is not None and type(dflt) is not type(value):
        return 400, {"ok": False, "error": "'%s' must be of type %s" % (key, type(dflt).__name__)}
    trial = json.loads(json.dumps(cfg))
    cur = trial
    parts = key.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    probs = [x for x in kc.validate(trial) if x not in kc.validate(cfg)]
    if probs:
        return 400, {"ok": False, "error": "; ".join(probs)}
    if kc.is_risky(key) and body.get("confirm") is not True:
        return 403, {"ok": False, "error": "'%s' is a risky setting: send confirm=true to change it" % key, "needs_confirm": True}
    old = kc.get(key, PROJECT_DIR)
    kc.set(key, value, PROJECT_DIR, confirm=body.get("confirm") is True)
    return 200, {"ok": True, "key": key, "old": old, "value": kc.get(key, PROJECT_DIR)}


def _problems_data():
    kc = _kit_config_mod()
    if kc is None:
        return {"ok": False, "error": "kit_config.py not found"}
    d = _problems_result(("PROBLEMS-FROM-COD.md",))
    return {"ok": True, "open": d["open"], "closed": d["closed"], "items": d["items"]}


def _debug_bundle_data():
    kc = _kit_config_mod()
    if kc is None:
        return 503, {"ok": False, "error": "kit_config.py not found"}
    import debug_bundle
    out = os.path.join(PROJECT_DIR, "Claude", "logs", "debug-bundle-%s.zip" % datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    r = debug_bundle.build_bundle(PROJECT_DIR, out)
    if not r.get("ok"):
        return 500, {"ok": False, "error": r.get("error")}
    return 200, {"ok": True, "zip": r["path"], "files": r.get("files", [])}


def _config_history_data(qs):
    kc = _kit_config_mod()
    if kc is None:
        return {"ok": False, "error": "kit_config.py not found"}
    n = None
    if "n" in qs:
        try:
            n = max(0, int(qs["n"][0]))
        except (TypeError, ValueError):
            n = None
    return {"ok": True, "history": kc.history(n if n is not None else 10 ** 9, PROJECT_DIR)}


def _config_source_data(key):
    if not key:
        return {"ok": False, "error": "key required"}
    kc = _kit_config_mod()
    if kc is None:
        return {"ok": False, "error": "kit_config.py not found"}
    return {"ok": True, "source": kc.source(key, PROJECT_DIR)}


def _config_undo_data(kc, body):
    key = body.get("key")
    if not key:
        return 400, {"ok": False, "error": "key required"}
    try:
        entry = kc.undo(key, PROJECT_DIR, confirm=body.get("confirm") is True)
    except PermissionError as e:
        return 409, {"ok": False, "error": str(e)}
    if entry is None:
        return 404, {"ok": False, "error": "no history for key"}
    return 200, {"ok": True, "key": key, "undone": entry}


def _config_reset_data(kc, body):
    key = body.get("key")
    scope = body.get("scope", "project")
    if scope not in ("project", "global"):
        return 400, {"ok": False, "error": "scope must be project or global"}
    if not key:
        return 400, {"ok": False, "error": "key required"}
    try:
        done = kc.reset(key, PROJECT_DIR, scope=scope, confirm=body.get("confirm") is True)
    except PermissionError as e:
        return 409, {"ok": False, "error": str(e)}
    return 200, {"ok": True, "key": key, "value": kc.get(key, PROJECT_DIR), "source": kc.source(key, PROJECT_DIR), "reset": done}


def cors_origin(origin, port):
    allowed = ("http://127.0.0.1:%d" % port, "http://localhost:%d" % port)
    for a in allowed:  # hand back our own constant, never the request's string
        if origin == a:
            return a
    return None


# KEEPER-4: update-my-profile.cmd ships the model tools here; the project hooks folder no longer carries its own (old, different) copy
PROFILE_TOOLS = os.path.join(os.path.expanduser("~"), ".claude", "kit-template", "tools")


def _model_health_mod():
    """T-228: tools/model_health.py (project tools folder, kit tools folder or next to this file); None when this project does not carry it."""
    for d in (os.path.join(ROOT, "..", "..", "tools"), os.path.join(ROOT, "..", "..", "..", "tools"), PROFILE_TOOLS, ROOT):
        if os.path.isfile(os.path.join(d, "model_health.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            try:
                import model_health
                return model_health
            except Exception:  # pragma: no cover - a broken module must never take the console down
                return None
    return None


def _tool_module(name):
    """A kit/project tool, loaded next to model_health.py; never imports a network client at module load."""
    for d in (os.path.join(ROOT, "..", "..", "tools"), os.path.join(ROOT, "..", "..", "..", "tools"), PROFILE_TOOLS, ROOT):
        if os.path.isfile(os.path.join(d, name + ".py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            try:
                return __import__(name)
            except Exception:
                return None
    return None


def _keeper_module():
    """tools/model_keeper.py: next to the other tools, or where model_keeper.script (kit-settings.json) points."""
    mk = _tool_module("model_keeper")
    if mk is not None:
        return mk
    try:
        with open(os.path.join(PROJECT_DIR, "Claude", "config", "kit-settings.json"), encoding="utf-8-sig") as f:
            script = str(((json.load(f) or {}).get("model_keeper") or {}).get("script") or "")
    except (OSError, ValueError, AttributeError):
        script = ""
    # KEEPER-4: then the profile copy that update-my-profile.cmd ships (kit-template/tools)
    for d in (os.path.dirname(script) if script else "", os.path.join(os.path.expanduser("~"), ".claude", "kit-template", "tools")):
        if d and os.path.isfile(os.path.join(d, "model_keeper.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            try:
                import model_keeper
                return model_keeper
            except Exception:  # pragma: no cover
                return None
    return None


def _keeper_lab():
    return os.path.join(PROJECT_DIR, "Claude")


def _model_keeper_state():
    """KEEPER-1: what the Models page shows for the keeper. Files only; never probes."""
    mk = _keeper_module()
    if mk is None:
        return {"available": False, "enabled": False, "running": False, "text": "Keeper: not installed (set model_keeper.script in kit-settings.json)"}
    out = dict(mk.view(_keeper_lab()))
    out["available"] = True
    return out


def _model_keeper_view():
    mk = _keeper_module()
    return mk.status(lab=PROJECT_DIR)["text"] if mk else "keeper: unavailable"


def _model_health_path():
    _m = globals().get("mh") or _model_health_mod()
    return _m.health_path() if _m is not None else os.path.join(os.path.expanduser("~"), ".dream-router", "model-health.json")


def _model_health_view():
    """T-228: read-only table for the Models page: model_health.summary() plus one row per provider (working, failing by error
    class, untested, next retest as epoch seconds; 0 = due now). Never carries a key value."""
    mh = _model_health_mod()
    keeper = _model_keeper_view()
    if mh is None:
        return {"ok": True, "available": False,
                "summary": {"total": 0, "working": 0, "failing": 0, "needs_key": 0, "untested": 0},
                "providers": [], "next_retest": None, "keeper": keeper}
    store = mh.load(_model_health_path())
    try:   # KEEPER-7: with the provider's current list known, count only the models in it
        lists = mh.read_lists()
    except Exception:
        lists = {}
    # T-859: records of models that left a list, or of providers with no list, stay on disk but are not counted
    live = {k: r for k, r in store.items() if isinstance(r, dict) and "provider" in r
            and (r["provider"] not in lists or mh._norm_id(r.get("model", "")) in lists[r["provider"]])}

    def blank(name):
        return {"provider": name, "working": 0, "failing": 0, "paid": 0, "needs_key": 0, "untested": 0,
                "errors": {}, "next_retest": None, "overdue": 0}

    rows, needs, queued = {}, [], []
    now = time.time()
    for r in live.values():
        p = rows.setdefault(r["provider"], blank(r["provider"]))
        st = r.get("state") if r.get("state") in mh.STATES else "untested"
        paid = st != "working" and mh.is_paid_record(r)   # a paid model is never shown as failing
        col = "paid" if paid else "needs_key" if st == mh.NEEDS_KEY_STATE else st
        p[col] += 1
        if col == "needs_key":
            needs.append({"provider": r["provider"], "model": r.get("model", ""),
                          "key_env": r.get("key_env", ""), "keys_hint": r.get("keys_hint", "")})
        elif col == "untested":
            queued.append({"provider": r["provider"], "model": r.get("model", "")})
        if col == "failing":
            ec = r.get("error_class") or "other"
            p["errors"][ec] = p["errors"].get(ec, 0) + 1
        nt = r.get("next_test")
        if r.get("permanent") or paid or nt is None:
            continue
        if nt <= now:
            p["overdue"] += 1
        elif p["next_retest"] is None or nt < p["next_retest"]:
            p["next_retest"] = nt
    for name, ids in lists.items():
        rows.setdefault(name, blank(name)).update(mh.listed_counts(store, name, ids))
    provs = sorted(rows.values(), key=lambda x: x["provider"])
    nexts = [p["next_retest"] for p in provs if p["next_retest"] is not None]
    kinds_mod = _tool_module("model_kinds")   # T-783: what each model is for; None when this project does not carry the module
    try:
        kinds = kinds_mod.kind_view(live) if kinds_mod else None
    except Exception:
        kinds = None
    return {"ok": True, "available": True, "summary": mh.summary(store), "providers": provs, "kinds": kinds,
            "next_retest": min(nexts) if nexts else None, "keeper": keeper,
            "needs_key": needs, "queued": queued}



class _Chunked:
    """T-849: one large write over loopback can arrive cut (seen on Windows: tail lost, reset after about 19 s), 16 KB pieces do not."""

    def __init__(self, raw):
        self._raw = raw

    def write(self, data):
        view = memoryview(data).cast("B")
        for i in range(0, len(view), 16384):
            self._raw.write(view[i:i + 16384])
        return len(view)

    def __getattr__(self, name):
        return getattr(self._raw, name)


class _UnreadBody:
    """The request body of one POST. What no route read (a 403/404 refusal) is read and thrown away before the close:
    closing a Windows socket that holds unread bytes sends a TCP reset and the client never sees the status (T-850)."""

    LIMIT = 2 * 1024 * 1024

    def __init__(self, raw, length):
        self.raw = raw
        try:
            self.left = min(int(length or 0), self.LIMIT)
        except ValueError:
            self.left = 0

    def read(self, n=-1):
        data = self.raw.read(n)
        self.left -= len(data)
        return data

    def __getattr__(self, name):
        return getattr(self.raw, name)

    def discard(self, connection):
        if self.left <= 0:
            return
        try:
            old = connection.gettimeout()
            connection.settimeout(2)  # a client that sends less than it announced is cut
            while self.left > 0 and self.read(min(self.left, 65536)):
                pass
            connection.settimeout(old)
        except OSError:
            pass


class Handler(http.server.BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.wfile = _Chunked(self.wfile)

    def log_message(self, format, *args):
        pass  # keep the terminal quiet — the browser polls this every second

    def send_response(self, code, message=None):
        """An error answer reads the unread body first: answering while the client is still sending can stall it (T-850)."""
        if code >= 400 and isinstance(self.rfile, _UnreadBody):
            self.rfile.discard(self.connection)
        super().send_response(code, message)

    def _send_json_bytes(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        _cors = cors_origin(self.headers.get("Origin"), self.server.server_address[1])
        if _cors:
            self.send_header("Access-Control-Allow-Origin", _cors)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        fresh_modules.refresh()
        if self.path.split("?")[0] == "/config":
            kc = _kit_config_mod()
            if kc is None:
                return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
            return self._send_json_bytes(json.dumps(_config_get(kc)).encode("utf-8"))
        if self.path.startswith("/config/history"):
            kc = _kit_config_mod()
            if kc is None:
                return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
            qs = parse_qs(urlparse(self.path).query)
            n = (qs.get("n") or [20])[0]
            return self._send_json_bytes(json.dumps(_config_history(kc, n)).encode("utf-8"))
        if self.path.startswith("/config/source"):
            kc = _kit_config_mod()
            if kc is None:
                return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
            qs = parse_qs(urlparse(self.path).query)
            key = (qs.get("key") or [""])[0]
            return self._send_json_bytes(json.dumps(_config_source(kc, key)).encode("utf-8"))
        if self.path.split("?")[0] == "/problems":
            return self._problems_get()
        if self.path.split("?")[0] == "/model-health":
            return self._send_json_bytes(json.dumps(_model_health_view()).encode("utf-8"))
        if self.path.split("?")[0] == "/model-keeper":
            return self._send_json_bytes(json.dumps(_model_keeper_state()).encode("utf-8"))
        if self.path.split("?")[0] == "/pipeline-status":
            return self._send_json_status(200, pipeline_status())
        if self.path.startswith("/log"):
            self._send_json_bytes(json.dumps(_read_jsonl(LOG_FILE)).encode("utf-8"))
        elif self.path.split("?")[0] == "/api/robustness":
            import robustness_card
            self._send_json_bytes(json.dumps(robustness_card.build(plan_dir())).encode("utf-8"))
        elif self.path.startswith("/api/token-ledger"):
            self._send_json_bytes(json.dumps(ledger_load(LEDGER_FILE) or {"total": {"paid": 0, "free": 0}, "tasks": {}}).encode("utf-8"))
        elif self.path.startswith("/tokens"):
            self._send_json_bytes(_read_json_object(TOKENS_FILE, "{}").encode("utf-8"))
        elif self.path.startswith("/mcp"):
            self._send_json_bytes(json.dumps(_read_jsonl(MCP_FILE)).encode("utf-8"))
        elif self.path.startswith("/session"):
            self._send_json_bytes(_read_json_object(SESSION_FILE, '{"active":false}').encode("utf-8"))
        elif self.path.startswith("/active-task"):
            text = ""
            if os.path.exists(ACTIVE_TASK_FILE):
                with open(ACTIVE_TASK_FILE, "r", encoding="utf-8") as f:
                    text = f.read().strip()
            body = text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            _cors = cors_origin(self.headers.get("Origin"), self.server.server_address[1])
            if _cors:
                self.send_header("Access-Control-Allow-Origin", _cors)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/to-delete"):
            import to_delete
            self._send_json_bytes(json.dumps(to_delete.listing(PROJECT_DIR)).encode("utf-8"))
        elif self.path.startswith("/doc?") or self.path == "/doc":
            # /doc?name=<key> — see DOC_FILES above. Always returns 200 + JSON {name, exists,
            # content}, never a bare 404: a missing file is real, expected state for a fresh
            # project (no SPEC.md yet, etc.), not an error, so the response says so explicitly
            # instead of making the page's fetch() guess from an HTTP status code.
            qs = parse_qs(urlparse(self.path).query)
            key = (qs.get("name") or [""])[0]
            filename = DOC_FILES.get(key)
            if not filename:
                self._send_json_bytes(json.dumps({"error": "unknown doc key"}).encode("utf-8"))
                return
            path = os.path.join(DOCS_DIR, filename)
            exists = os.path.isfile(path)
            content = ""
            if exists:
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                except OSError:
                    exists = False
            self._send_json_bytes(json.dumps({"name": filename, "exists": exists, "content": content}).encode("utf-8"))
        elif self.path.startswith("/project-genre"):
            # Serves the raw content of Claude/docs/.genre — the genre slug the OWNER assigned to
            # this project (via CLAUDE.md's "Genre check" rule / project-bootstrap's Step 0.5).
            # Deliberately a separate source from whatever genre the live Fortnite API happens to
            # report in /island-rankings — those usually agree but aren't the same thing, and the
            # Stats page shows both labeled distinctly rather than only the API-derived one.
            text = ""
            if os.path.exists(GENRE_FILE):
                with open(GENRE_FILE, "r", encoding="utf-8") as f:
                    text = f.read().strip()
            body = text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            _cors = cors_origin(self.headers.get("Origin"), self.server.server_address[1])
            if _cors:
                self.send_header("Access-Control-Allow-Origin", _cors)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/kit-status"):
            self._send_json_bytes(json.dumps(_kit_status()).encode("utf-8"))
        elif self.path.split("?")[0] == "/health":
            self._send_json_bytes(json.dumps({"ok": True, "build_id": BUILD_ID, "started_at": SERVER_STARTED_AT, "kit_version": KIT_VERSION_AT_START}, ensure_ascii=False).encode("utf-8"))
        elif self.path.split("?")[0] == "/queue-depth":
            try:
                import queue_depth
                _qd = queue_depth.payload(_DATA)
                _qd["build_id"] = BUILD_ID
                self._send_json_bytes(json.dumps(_qd, ensure_ascii=False).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"ok": False, "error": "queue depth failed: %s" % e}, ensure_ascii=False).encode("utf-8"))
        elif self.path.split("?")[0] == "/task-counts":
            # T-877: the numbers the tasks page shows; same function as the Architecture page.
            try:
                import console_state
                _tc = dict(console_state.task_counts(_DATA), ok=True)
            except Exception as e:
                _tc = {"ok": False, "error": "task counts failed: %s" % e}
            self._send_json_bytes(json.dumps(_tc, ensure_ascii=False).encode("utf-8"))
        elif self.path.split("?")[0] == "/console-state":
            # T-603: baseline version, relay counts (running = valid lease only), progress per task, who touched what, MCP numbers; reads files only.
            try:
                import console_state
                _cs = {"ok": True, "baseline": console_state.baseline_version(_DATA), "relay": console_state.relay_counts(_DATA),
                       "progress": console_state.task_progress(_DATA), "touch_log": console_state.touch_log(_DATA, limit=40),
                       "mcp": console_state.mcp_numbers(_DATA)}
                self._send_json_bytes(json.dumps(_cs, ensure_ascii=False).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"ok": False, "error": "console state failed: %s" % e}, ensure_ascii=False).encode("utf-8"))
        elif self.path.startswith("/whoami"):
            self._send_json_bytes(json.dumps({"project": PROJECT_DIR, "started_at": SERVER_STARTED_AT, "kit_version": KIT_VERSION_AT_START, "build_id": BUILD_ID, "kit_id": KIT_ID, "pid": SERVER_PID, "fab": bool(FAB_LAB), "caps": ["quit", "fab_product"]}).encode("utf-8"))
        elif self.path.startswith("/island-metrics"):
            self._send_json_bytes(json.dumps(_get_island_metrics()).encode("utf-8"))
        elif self.path.startswith("/island-info"):
            self._send_json_bytes(json.dumps(_get_island_info()).encode("utf-8"))
        elif self.path.startswith("/island-rankings"):
            self._send_json_bytes(json.dumps(_get_island_rankings()).encode("utf-8"))
        elif self.path.startswith("/learning-data"):
            # State of the learning of THIS project (steps, blueprint state, log) + genre/type proposal. State files only.
            try:
                d = skills_lib.console_learning(PROJECT_DIR)
                if FAB_LAB:
                    d["fab_product"] = _fab_product_info()
                else:
                    d["learn_flag"] = skills_lib.map_learn_flag(PROJECT_DIR)
                    d["recipe_list"] = skills_lib.recipes_of(skills_lib.project_name(PROJECT_DIR))
                self._send_json_bytes(json.dumps(d).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "could not read the learning state: %s" % e}).encode("utf-8"))
        elif self.path.startswith("/recipe-inbox"):
            try:
                self._send_json_status(200, skills_lib.recipe_inbox() if skills_lib else {"pending": [], "decided": 0})
            except Exception as e:
                self._send_json_status(200, {"pending": [], "decided": 0, "error": "%s" % e})
        elif self.path.startswith("/free-tokens"):
            try:
                tools_dir = os.path.join(os.path.dirname(__file__), "..", "..", "tools")
                if tools_dir not in sys.path:
                    sys.path.insert(0, tools_dir)
                import free_tokens
                self._send_json_bytes(json.dumps(free_tokens.read_payload(PROJECT_DIR)).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"available": False, "reason": "could not read free tokens (%s)" % e.__class__.__name__}).encode("utf-8"))
        elif self.path.startswith("/kit-numbers"):
            self._send_json_bytes(json.dumps(_kit_numbers()).encode("utf-8"))
        elif self.path.startswith("/community-state"):
            # The switch "Contribute to the community", what was shared, and whether this project's map is published.
            try:
                self._send_json_status(200, skills_lib.community_info(PROJECT_DIR) if skills_lib else {"error": "skills_lib.py not found"})   # no CORS header: other web pages cannot read it
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "could not read the community state: %s" % e}).encode("utf-8"))
        elif self.path.startswith("/community-summary"):
            # What's new page: summary of the last release (shipped with the kit); empty object when the file is not there yet.
            self._send_json_bytes(_read_json_object(COMMUNITY_SUMMARY_FILE, "{}").encode("utf-8"))
        elif self.path.startswith("/uefn-mcp-map"):
            # UEFN MCP map in numbers for the Knowledge page (mcp_map.py); reads saved files only, never an error status.
            try:
                import mcp_map
                _mm = mcp_map.summary()
                try:   # T-603: one definition of total / proven and the last live call date, next to the map numbers
                    import console_state
                    _mm["numbers"] = console_state.mcp_numbers(_DATA)
                except Exception:
                    pass
                self._send_json_bytes(json.dumps(_mm).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"available": False, "reason": "could not read the MCP map (%s)" % e.__class__.__name__}).encode("utf-8"))
        elif self.path.startswith("/agent-costs"):
            # Tokens per sub-agent for the Console's table; counts only (agent_cost.py). Never an error status: "available": false says why.
            try:
                import agent_cost
                self._send_json_bytes(json.dumps(agent_cost.summary(PROJECT_DIR, 30, 4.0)).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"available": False, "reason": "could not read the transcripts (%s)" % e.__class__.__name__}).encode("utf-8"))
        elif self.path.startswith("/score-data"):
            # Score page data, computed live from ROADMAP / BUGS / RELEASE-READINESS (score.py); never an error status.
            try:
                import score
                self._send_json_bytes(json.dumps(score.compute(PROJECT_DIR)).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"available": False, "reason": "could not compute the score (%s)" % e.__class__.__name__}).encode("utf-8"))
        elif self.path.startswith("/fab-data"):
            try:
                fc, root, lab = _fab_mod()
                self._send_json_bytes(json.dumps(fc.build(root, lab)).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "%s" % e}).encode("utf-8"))
        elif self.path.startswith("/fab-learn"):
            try:
                fl, root = _fab_lab_mod()
                self._send_json_bytes(json.dumps(fl.learn_state(root)).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "%s" % e}).encode("utf-8"))
        elif self.path.startswith("/fab-file"):
            try:
                fc, root, lab = _fab_mod()
                key = parse_qs(urlparse(self.path).query).get("key", [""])[0]
                label, text = fc.read_product_file(root, key)
                self._send_json_bytes(json.dumps({"name": label, "text": text}).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "%s" % e}).encode("utf-8"))
        elif self.path.startswith("/checklist") or self.path.startswith("/agent-console-fab.html"):
            self._serve_html_file(FAB_HTML_PATH)
        elif self.path.startswith("/skills-data"):
            # Real data only, computed from the local genre-skill files by skills_lib.summary().
            if skills_lib is None:
                self._send_json_bytes(json.dumps({"error": "skills_lib.py not found next to the server"}).encode("utf-8"))
            else:
                try:
                    d = skills_lib.summary()
                    d["current_project"] = os.path.basename(FAB_LAB) if FAB_LAB else skills_lib.project_name(PROJECT_DIR)
                    d["current_kind"] = "fab" if FAB_LAB else "map"
                    d = _filter_skills_data(d)
                    self._send_json_bytes(json.dumps(d).encode("utf-8"))
                except Exception as e:
                    self._send_json_bytes(json.dumps({"error": "could not read skills: %s" % e}).encode("utf-8"))
        elif self.path.startswith("/console-settings"):
            self._send_json_bytes(json.dumps(_console_runtime_settings()).encode("utf-8"))
        elif self.path == "/music" or self.path.startswith("/music?"):
            self._send_json_bytes(json.dumps({"tracks": [{"name": n, "url": "/music/" + quote(n)} for n in music_files()]}).encode("utf-8"))
        elif self.path.startswith("/music/"):
            self._serve_music()
        elif self.path == "/manual" or self.path.startswith("/manual/") or self.path.startswith("/manual?"):
            self._serve_manual()
        elif self.path.startswith("/review-queue"):
            self._review_queue_get()
        elif self.path.startswith("/review") or self.path.startswith("/console-review.html"):
            self._serve_html_file(REVIEW_HTML_PATH)
        elif self.path.startswith("/news") or self.path.startswith("/agent-console-news.html"):
            self._serve_html_file(NEWS_HTML_PATH)
        elif self.path.startswith("/score") or self.path.startswith("/agent-console-score.html"):
            self._serve_html_file(SCORE_HTML_PATH)
        elif self.path.startswith("/models") or self.path.startswith("/agent-console-models.html"):
            ensure_router()
            self._serve_html_file(MODELS_HTML_PATH)
        elif self.path.startswith("/skills") or self.path.startswith("/agent-console-skills.html"):
            self._serve_html_file(SKILLS_HTML_PATH)
        elif self.path.startswith("/stats") or self.path.startswith("/agent-console-stats.html"):
            self._serve_html_file(STATS_HTML_PATH)
        elif self.path.startswith("/docs") or self.path.startswith("/agent-console-docs.html"):
            self._serve_html_file(DOCS_HTML_PATH)
        elif self.path.split("?")[0] in ("/architecture", "/architecture.json"):
            # Architecture page data: the map (architecture.json) plus the live registry and tracks.
            try:
                if ROOT not in sys.path:
                    sys.path.insert(0, ROOT)
                import architecture_data
                _q = parse_qs(urlparse(self.path).query)
                _w = int((_q.get("window") or ["21600"])[0])
                _arch = architecture_data.payload(os.path.dirname(ROOT), since=max(60, min(_w, 604800)))
                _arch["build_id"] = BUILD_ID
                self._send_json_bytes(json.dumps(_arch, ensure_ascii=False).encode("utf-8"))
            except Exception as e:
                self._send_json_bytes(json.dumps({"error": "architecture data failed: %s" % e}).encode("utf-8"))
        elif self.path.startswith("/flow") or self.path.startswith("/agent-console-flow.html"):
            self._serve_html_file(FLOW_HTML_PATH)
        elif self.path.startswith("/agent-console.html") or self.path == "/" or self.path.startswith("/?"):
            self._serve_html_file(HTML_PATH)
        else:
            # Anything else (e.g. an unrecognized path) falls back to the main console rather
            # than a bare 404, matching this server's original behavior for unknown paths.
            self._serve_html_file(HTML_PATH)

    def _origin_ok(self):
        # Browsers always send Origin on a cross-site POST; only accept our own origin (or none,
        # i.e. a local script). Together with the custom header this blocks drive-by web pages.
        origin = self.headers.get("Origin")
        if origin in (None, "http://127.0.0.1:%d" % PORT, "http://localhost:%d" % PORT):
            return self.headers.get("X-Skills-Action") == "1"
        return False

    def _send_refusal(self, code, obj):
        # A refusal sent BEFORE the request body is read (403 forbidden origin, 413): read the body off the socket first (capped).
        # Closing a Windows socket that still holds unread request bytes sends a TCP reset, and the client then fails at random
        # with ConnectionAbortedError WinError 10053 instead of seeing the status code. Reads at most min(Content-Length, 256 KB);
        # a missing, non-numeric or negative Content-Length reads nothing; a client that sends less than it announced is cut after 2 s.
        try:
            left = min(int(self.headers.get("Content-Length") or 0), 262144)
        except (ValueError, TypeError):
            left = 0
        old_timeout = None
        try:
            old_timeout = self.connection.gettimeout()
            self.connection.settimeout(2)
            while left > 0:
                chunk = self.rfile.read(min(left, 65536))
                if not chunk:
                    break
                left -= len(chunk)
        except OSError:
            pass
        finally:
            try:
                self.connection.settimeout(old_timeout)
            except OSError:
                pass
        self.close_connection = True
        return self._send_json_status(code, obj, close=True)

    def _send_json_status(self, code, obj, close=False):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        if close:
            self.send_header("Connection", "close")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _debug_bundle_post(self):
        """T-093: POST /debug-bundle — creates a debug bundle via debug_bundle.build_bundle()."""
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 65536:
            return self._send_json_status(413, {"ok": False, "error": "body too large"})
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except (ValueError, TypeError):
            return self._send_json_status(400, {"ok": False, "error": "body must be a JSON object"})
        if not isinstance(body, dict):
            return self._send_json_status(400, {"ok": False, "error": "body must be a JSON object"})
        dest = body.get("dest")
        import sys
        tools_dir = os.path.join(os.path.dirname(__file__), "..", "..", "tools")
        sys.path.insert(0, tools_dir)
        try:
            import debug_bundle
        except ImportError:
            return self._send_json_status(503, {"ok": False, "error": "debug_bundle not found"})
        result = debug_bundle.build_bundle(PROJECT_DIR, dest)
        if result.get("error"):
            self._send_json_status(500, {"ok": False, "error": result["error"]})
        else:
            self._send_json_status(200, {"ok": True, "zip": result.get("path")})

    def _problems_get(self):
        """T-093: GET /problems — returns problems from plan/ as {open, closed, items: [{id, text, age_days, handled}]} via problems_summary.summarize()."""
        import sys
        tools_dir = os.path.join(os.path.dirname(__file__), "..", "..", "tools")
        sys.path.insert(0, tools_dir)
        try:
            import problems_summary
        except ImportError:
            self._send_json_bytes(json.dumps({"open": 0, "closed": 0, "items": []}).encode("utf-8"))
            return
        qs = parse_qs(urlparse(self.path).query)

        def number(name, default, low, high):
            try:
                return max(low, min(int(qs.get(name, [default])[0]), high))
            except (ValueError, TypeError):
                return default
        kc = _kit_config_mod()
        size = number("page_size", kc.get("console.page_size", PROJECT_DIR, 20) if kc else 20, 1, 200)
        page = number("page", 1, 1, 10 ** 9)
        if qs.get("view", [""])[0] == "groups":
            days = number("days", kc.get("console.problems_retention_days", PROJECT_DIR, 7) if kc else 7, 1, 3650)
            try:
                data = _problems_groups(days=days, page=page, page_size=size)
            except (ImportError, OSError, IOError):
                data = {"total": 0, "rows": 0, "page": 1, "pages": 1, "counts_by_source": {}, "groups": [], "open": 0, "closed": 0, "days": days}
            self._send_json_bytes(json.dumps(data).encode("utf-8"))
            return
        try:
            result = _problems_result()
            items = [it for it in result["items"] if not problems_summary.self_solved(it["text"])]
        except (ImportError, OSError, IOError):
            result, items = {"open": 0, "closed": 0}, []
        rows, page, pages = problems_summary.paginate(items, page, size)
        self._send_json_bytes(json.dumps({
            "open": sum(1 for it in items if it.get("status") == "open"),
            "closed": sum(1 for it in items if it.get("status") == "closed"),
            "total": len(items),
            "page": page,
            "pages": pages,
            "items": rows
        }).encode("utf-8"))

    def _review_queue_get(self):
        """T-196: finished packages grouped by kind with the diff, the reviews so far and the numbers."""
        try:
            import review_queue
            relay = os.path.join(os.path.dirname(ROOT), "relay")
            pk = review_queue.load_packages(relay)
            self._send_json_bytes(json.dumps({"groups": review_queue.group_by_kind(pk), "stats": review_queue.stats(relay),
                                              "reason_codes": review_queue.REASON_CODES}).encode("utf-8"))
        except Exception as e:
            self._send_json_status(500, {"ok": False, "error": "could not read the review queue: %s" % e})

    def _review_decision_post(self):
        """T-196: one tap approve or reject (+ reason code); a reject lands in the lessons file through the T-193 promoter."""
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 65536:
            return self._send_json_status(413, {"ok": False, "error": "body too large"})
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            import review_queue
            relay = os.path.join(os.path.dirname(ROOT), "relay")
            row = review_queue.record_decision(relay, str(body.get("id") or ""), body.get("decision"), body.get("reason_code") or "",
                                               body.get("seconds") or 0, body.get("edit") or "")
            added = review_queue.promote(relay, os.path.join(os.path.dirname(ROOT), "docs", "RELEASE-LESSONS.md")) if row["decision"] == "reject" else []
        except (ValueError, TypeError) as e:
            return self._send_json_status(400, {"ok": False, "error": str(e)})
        self._send_json_status(200, {"ok": True, "promoted": added})

    def _model_health_record_post(self):
        """T-228: POST /model-health/record {results:[...]}: the Test keys answer goes through model_health.record_from_check."""
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 262144:
            return self._send_json_status(413, {"ok": False, "error": "body too large"})
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except (ValueError, TypeError):
            return self._send_json_status(400, {"ok": False, "error": "body must be a JSON object"})
        results = body.get("results") if isinstance(body, dict) else None
        if not isinstance(results, list) or not all(isinstance(x, dict) for x in results):
            return self._send_json_status(400, {"ok": False, "error": "results must be a list of objects"})
        mh = _model_health_mod()
        if mh is None:
            return self._send_json_status(200, {"ok": True, "recorded": 0, "available": False})
        path = _model_health_path()
        store, store_base = mh.load_tracked(path) if hasattr(mh, "load_tracked") else (mh.load(path), None)
        recorded = mh.record_from_check(store, results)
        if recorded:
            mh.save_merge(path, store, store_base) if hasattr(mh, "save_merge") else mh.save(path, store)
        self._send_json_status(200, {"ok": True, "recorded": recorded})

    def _model_keeper_post(self):
        """KEEPER-1: POST /model-keeper {enabled: true|false}: writes model_keeper.enabled, removes or creates Claude/KEEPER-STOP and, when turned on,
        starts the loop (ensure-keeper.ps1). Nothing else is touched. Same origin rule as the other Models page actions."""
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(min(n, 4096)).decode("utf-8") or "{}")
        except (ValueError, TypeError):
            return self._send_json_status(400, {"ok": False, "error": "body must be a JSON object"})
        if not isinstance(body, dict) or not isinstance(body.get("enabled"), bool):
            return self._send_json_status(400, {"ok": False, "error": "enabled must be true or false"})
        mk = _keeper_module()
        if mk is None:
            return self._send_json_status(503, {"ok": False, "error": "model_keeper.py not found (set model_keeper.script in kit-settings.json)"})
        mk.set_enabled(_keeper_lab(), body["enabled"])
        if body["enabled"]:
            try:
                ps1 = os.path.join(ROOT, "ensure-keeper.ps1")
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                _spawn(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-ProjectDir", PROJECT_DIR],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            except Exception:  # pragma: no cover - the switch is saved; the next session start launches it
                pass
        out = _model_keeper_state()
        out["ok"] = True
        self._send_json_status(200, out)

    def _config_post(self):
        # T-089: same-origin + X-Router-Action: 1 header, like the router POSTs; one key per call, written through kit_config (logs the change).
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        kc = _kit_config_mod()
        if kc is None:
            return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536:
                return self._send_json_status(413, {"ok": False, "error": "body too large"})
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if not isinstance(body, dict):
                raise ValueError("body must be a JSON object")
        except (ValueError, TypeError) as e:
            return self._send_json_status(400, {"ok": False, "error": str(e)})
        code, res = _config_set(kc, body)
        self._send_json_status(code, res)

    def _config_guard_and_body(self):
        """T-093: shared guard (origin + X-Router-Action) + JSON body parse for config POST endpoints."""
        port = self.server.server_address[1]
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port) or self.headers.get("X-Router-Action") != "1":
            return 403, {"ok": False, "error": "forbidden origin"}, None
        n = int(self.headers.get("Content-Length") or 0)
        if n > 65536:
            return 413, {"ok": False, "error": "body too large"}, None
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if not isinstance(body, dict):
                return 400, {"ok": False, "error": "body must be a JSON object"}, None
        except (ValueError, TypeError) as e:
            return 400, {"ok": False, "error": str(e)}, None
        return 200, None, body

    def _config_undo_post(self):
        """T-093: POST /config/undo body {"key": ..., "confirm": true} — kit_config.undo()."""
        code, err, body = self._config_guard_and_body()
        if err is not None:
            return self._send_json_status(code, err)
        kc = _kit_config_mod()
        if kc is None:
            return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
        key = body.get("key")
        if not key:
            return self._send_json_status(400, {"ok": False, "error": "key required"})
        confirm = bool(body.get("confirm"))
        try:
            undone = kc.undo(key, PROJECT_DIR, confirm=confirm)
        except PermissionError as e:
            return self._send_json_status(409, {"ok": False, "error": str(e)})
        except (ValueError, KeyError, TypeError, OSError) as e:
            return self._send_json_status(400, {"ok": False, "error": str(e)})
        self._send_json_status(200, {"ok": True, "undone": undone, "value": kc.get(key, PROJECT_DIR)})

    def _config_reset_post(self):
        """T-093: POST /config/reset body {"key": ..., "scope": "project"|"user"} — kit_config.reset(confirm=True)."""
        code, err, body = self._config_guard_and_body()
        if err is not None:
            return self._send_json_status(code, err)
        kc = _kit_config_mod()
        if kc is None:
            return self._send_json_status(503, {"ok": False, "error": "kit_config.py not found"})
        key = body.get("key")
        if not key:
            return self._send_json_status(400, {"ok": False, "error": "key required"})
        scope = body.get("scope") or "project"
        if scope not in ("project", "user"):
            return self._send_json_status(400, {"ok": False, "error": "scope must be 'project' or 'user'"})
        try:
            kc.reset(key, PROJECT_DIR, scope=scope, confirm=True)
        except PermissionError as e:
            return self._send_json_status(409, {"ok": False, "error": str(e)})
        except (ValueError, KeyError, TypeError, OSError) as e:
            return self._send_json_status(400, {"ok": False, "error": str(e)})
        self._send_json_status(200, {"ok": True, "value": kc.get(key, PROJECT_DIR), "source": kc.source(key, PROJECT_DIR)})

    def do_POST(self):
        fresh_modules.refresh()
        body = _UnreadBody(self.rfile, self.headers.get("Content-Length"))
        self.rfile = body
        try:
            return self._do_post()
        finally:
            body.discard(self.connection)
            self.rfile = body.raw

    def _do_post(self):
        path = self.path.split("?")[0]
        if path == "/config":
            return self._config_post()
        if self.path.split("?")[0] == "/config/undo":
            return self._config_undo_post()
        if self.path.split("?")[0] == "/config/reset":
            return self._config_reset_post()
        if self.path.split("?")[0] == "/debug-bundle":
            return self._debug_bundle_post()
        if path == "/review-decision":
            return self._review_decision_post()
        if path == "/model-health/record":
            return self._model_health_record_post()
        if path == "/model-keeper":
            return self._model_keeper_post()
        if path == "/pipeline-control":
            if not self._origin_ok():
                return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536:
                return self._send_json_status(413, {"ok": False, "error": "body too large"})
            data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            action = str(data.get("action") or "")
            code, res = pipeline_control(action, confirm=data.get("confirm") is True)
            return self._send_json_status(code, res)
        if self.path.startswith("/quit"):  # v1.110: lets a newer fab_lab.py replace an out-of-date console of the same product
            origin = self.headers.get("Origin")
            port = self.server.server_address[1]
            if (self.client_address[0] not in ("127.0.0.1", "::1")
                    or origin not in ("http://127.0.0.1:%d" % port, "http://localhost:%d" % port)
                    or self.headers.get("X-Router-Action") != "1"):
                return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
            self._send_json_status(200, {"ok": True})
            import threading
            threading.Timer(0.3, lambda: os._exit(0)).start()
            return
        # Owner decisions on the Knowledge page: approve / edit / reject a lesson, run the privacy check.
        if self.path.startswith("/fab-learn-act"):
            return self._fab_learn_act()
        if self.path.startswith("/to-delete-act"):
            return self._to_delete_act()
        if self.path.startswith("/map-learn"):
            return self._map_learn()
        if self.path.startswith("/gate-tick"):
            return self._gate_tick()
        if self.path.startswith("/fix-request"):
            return self._fix_request()
        if self.path.startswith("/fab-act"):
            return self._fab_act()
        if skills_lib is None or not (self.path.startswith("/skills-act") or self.path.startswith("/skills-check") or self.path.startswith("/genre-confirm") or self.path.startswith("/community-act") or self.path.startswith("/recipe-share") or self.path.startswith("/release-hold")):
            return self._send_json_status(404, {"ok": False, "error": "unknown endpoint"})
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536:
                return self._send_json_status(413, {"ok": False, "error": "body too large"})
            data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if self.path.startswith("/release-hold"):
                if isinstance(data.get("keys"), list):
                    res = skills_lib.hold_set_many(str(data.get("kind") or ""), data["keys"], bool(data.get("hold")))
                else:
                    res = skills_lib.hold_set(str(data.get("kind") or ""), str(data.get("key") or ""), bool(data.get("hold")))
            elif self.path.startswith("/recipe-share") and data.get("inbox"):
                res = skills_lib.recipe_inbox_act(str(data.get("id") or ""), str(data.get("decision") or ""))
            elif self.path.startswith("/recipe-share"):
                res = skills_lib.recipe_share(str(data.get("skill") or ""), str(data.get("name") or ""), str(data.get("decision") or ""))
            elif self.path.startswith("/community-act"):
                res = skills_lib.community_act(data, PROJECT_DIR)
            elif self.path.startswith("/genre-confirm"):
                res = skills_lib.confirm_genre(PROJECT_DIR, data.get("genre"), data.get("variant"))
            elif self.path.startswith("/skills-check"):
                res = skills_lib.check(data.get("genre"))
            else:
                res = skills_lib.act(data.get("genre"), data.get("proposal"), data.get("action"),
                                     data.get("statement"), data.get("exclude") or [])
            self._send_json_status(200, res)
        except (ValueError, KeyError, TypeError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _to_delete_act(self):
        # Release page: open the _to_delete folder, or clean one parked folder / all of them (the owner's click).
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            import to_delete
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(min(n, 4096)).decode("utf-8") or "{}")
            act = data.get("action")
            res = to_delete.open_folder(PROJECT_DIR) if act == "open" else to_delete.clean(PROJECT_DIR, str(data.get("name") or "")) if act == "clean" else {"ok": False, "error": "unknown action"}
            self._send_json_status(200, res)
        except (ValueError, OSError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _gate_tick(self):
        # Docs page, "Your turn": the owner's click on a box of DELIVERY-GATE.md. Same-origin only; the line is checked by a hash of its text.
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            import release_gate
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(min(n, 4096)).decode("utf-8") or "{}")
            if data.get("file") == "audit":
                res = release_gate.tick_audit(os.path.join(DOCS_DIR, "AUDIT.md"), int(data.get("line") or 0), bool(data.get("on")), str(data.get("h") or ""))
            elif data.get("file") == "owner":
                res = release_gate.tick(os.path.join(DOCS_DIR, "OWNER-STEPS.md"), int(data.get("line") or 0), bool(data.get("on")), str(data.get("h") or ""))
            elif data.get("file") == "roadmap":
                res = release_gate.tick_task(os.path.join(DOCS_DIR, "ROADMAP.md"), int(data.get("line") or 0), bool(data.get("on")), str(data.get("h") or ""))
            else:
                res = release_gate.tick(os.path.join(DOCS_DIR, "DELIVERY-GATE.md"), int(data.get("line") or 0), bool(data.get("on")), str(data.get("h") or ""))
            self._send_json_status(200, res)
        except (ValueError, OSError, ImportError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _fix_request(self):
        # Tasks tab: "Fix these". Same-origin only; fix_request.py accepts nothing but ids of open ROADMAP tasks and writes one relay command from a fixed template.
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            import fix_request
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(min(n, 65536)).decode("utf-8") or "{}")   # a whole release is a long list of ids
            if data.get("state"):   # the console asks every few seconds: scheduled / in progress / done
                return self._send_json_status(200, fix_request.state(PROJECT_DIR))
            if data.get("switch") in ("on", "off"):   # the per task switch: one validated id, nothing else from the page
                return self._send_json_status(200, fix_request.switch(PROJECT_DIR, data.get("id"), data["switch"] == "on", dry=bool(data.get("dry"))))
            if data.get("bulk") in ("on", "off", "fix"):   # a release or a section: the same switch, once per validated id
                return self._send_json_status(200, fix_request.bulk(PROJECT_DIR, data.get("ids"), data["bulk"] != "off", move=data["bulk"] == "fix", dry=bool(data.get("dry")), bugs=data["bulk"] == "fix" and bool(data.get("bugs"))))
            self._send_json_status(200, fix_request.enqueue(PROJECT_DIR, data.get("ids"), dry=bool(data.get("dry"))))
        except (ValueError, OSError, ImportError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _map_learn(self):
        # Knowledge page, map project: the Learn button (same idea as the Fab product button).
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        if FAB_LAB or skills_lib is None:
            return self._send_json_status(400, {"ok": False, "error": "not a map project"})
        try:
            self._send_json_status(200, dict(skills_lib.map_learn_request(PROJECT_DIR), ok=True))
        except (ValueError, OSError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _fab_learn_act(self):
        # Knowledge page, Fab product: press Learn, approve / edit / reject a proposed lesson.
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536:
                return self._send_json_status(413, {"ok": False, "error": "body too large"})
            data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            fl, root = _fab_lab_mod()
            a = data.get("action")
            if a == "request":
                res = fl.learn_request(root)
                return self._send_json_status(200, dict(res, ok=True))
            fl.act(root, a, str(data.get("id") or ""), data.get("text"))
            self._send_json_status(200, {"ok": True})
        except (ValueError, KeyError, TypeError, RuntimeError, OSError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _fab_act(self):
        # Checklist page actions (Fab product only): tick an item, record the UEFN validation log, rescan, make / re-read the zip.
        if not self._origin_ok():
            return self._send_refusal(403, {"ok": False, "error": "forbidden origin"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 1048576:
                return self._send_json_status(413, {"ok": False, "error": "body too large"})
            data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            fc, root, lab = _fab_mod()
            a = data.get("action")
            if a == "tick":
                fc.set_tick(lab, str(data.get("id") or ""), bool(data.get("on")))
            elif a == "validation":
                fc.save_validation(lab, str(data.get("text") or ""), bool(data.get("skip_fixup")))
            elif a == "scan":
                fc.refresh(root, lab)
            elif a == "zip":
                if not fc.build(root, lab)["can_zip"]:
                    return self._send_json_status(200, {"ok": False, "error": "stations 1 to 5 still have a block: fix them first"})
                import fab_pack
                out, probs = fab_pack.zip_package(root)
                if probs:
                    return self._send_json_status(200, {"ok": False, "error": "; ".join(probs[:3])})
                fc.scan_state(root, lab)
                return self._send_json_status(200, {"ok": True, "zip": out})
            elif a == "reread":
                fc.reread_zip(root, lab)
            else:
                return self._send_json_status(400, {"ok": False, "error": "unknown action"})
            self._send_json_status(200, {"ok": True})
        except (ValueError, KeyError, TypeError, RuntimeError, OSError) as e:
            self._send_json_status(400, {"ok": False, "error": str(e)})

    def _serve_music(self):
        # The file name comes from the folder listing, never from the request string; Range requests let the browser resume a position.
        want = unquote(self.path.split("?", 1)[0][len("/music/"):])
        name = next((n for n in music_files() if n == want), "")
        if not name:
            self.send_response(404)
            self.end_headers()
            return
        target = os.path.join(MUSIC_DIR, name)
        size = os.path.getsize(target)
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % size)
                self.end_headers()
                return
        with open(target, "rb") as f:
            f.seek(start)
            body = f.read(end - start + 1)
        self.send_response(206 if m and (m.group(1) or m.group(2)) else 200)
        self.send_header("Content-Type", MUSIC_EXT.get(os.path.splitext(name)[1].lower(), "application/octet-stream"))
        self.send_header("Accept-Ranges", "bytes")
        if m and (m.group(1) or m.group(2)):
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def _serve_manual(self):
        # Only plain chapter names (a-z, 0-9, dash) with .html, .css or .png, read from the manual folder: no path can climb out of it.
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path == "/manual":
            self.send_response(302)
            self.send_header("Location", "/manual/")
            self.end_headers()
            return
        if path == "/manual/":
            path = "/manual/index.html"
        m = MANUAL_FILE_RE.fullmatch(path)
        # The file name used below comes from the folder listing, never from the request string, so request data cannot steer the path.
        name = ""
        if m:
            for entry in os.listdir(MANUAL_DIR) if os.path.isdir(MANUAL_DIR) else ():
                if entry == m.group(1):
                    name = entry
                    break
        target = os.path.join(MANUAL_DIR, name) if name else ""
        if not name or not os.path.isfile(target):
            self.send_response(404)
            self.end_headers()
            return
        with open(target, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/css; charset=utf-8" if name.endswith(".css") else "image/png" if name.endswith(".png") else "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_html_file(self, file_path):
        # Shared by the main console and its Stats/Docs/Flow pages — both the short server routes
        # (/stats, /docs, /flow) and the pages' own plain relative <a href> filenames
        # (agent-console-stats.html etc., used so each page also works standalone via file://)
        # resolve here to the SAME file, so navigation behaves identically whichever form of the
        # link was clicked (v1.77.2 fix — the two forms used to be handled inconsistently, which
        # is why some links silently rendered the wrong page over http://).
        if not os.path.exists(file_path):
            self.send_response(404)
            self.end_headers()
            return
        with open(file_path, "rb") as f:
            body = f.read()
        body = _translate_page(body, file_path, _console_runtime_settings()["console"]["language"])   # T-864
        if FAB_LAB:  # a Fab product: the Checklist tab is added here, on the server, so it never depends on the browser cache or a script
            real = b'<a href="agent-console-fab.html">Checklist</a>'  # the REAL link: the fallback script also contains the text href="agent-console-fab.html"
            m = re.search(rb'<a\b[^>]*href="agent-console-score\.html"[^>]*>Score</a>', body)
            has = re.search(rb'<a\b[^>]*href="agent-console-fab\.html"[^>]*>Checklist</a>', body)  # the Checklist page carries its own tab (with class="on")
            if m and not has:
                body = body[:m.end()] + real + body[m.end():]
        body = _inject_kit_version(_inject_console_settings(_inject_problems_panel(body)))
        self.send_response(200)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    # ThreadingHTTPServer (not HTTPServer) — see the v1.79.3 concurrency-fix note in the module
    # docstring above. daemon_threads=True so a slow in-flight request thread doesn't keep the
    # process alive after Ctrl+C.
    class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        # T-849: on Windows SO_REUSEADDR lets a SECOND server bind the same port: loads then go to the old or the new one at
        # random and fail. Only one console per port there; elsewhere the flag only skips TIME_WAIT, so it stays.
        allow_reuse_address = os.name != "nt"

    ensure_router()
    import threading
    threading.Thread(target=_ledger_loop, daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(_msg("agent-console-server.agent_console_running_at_http").format(PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
