#!/usr/bin/env python3
"""Model health table (T-216/T-248): one record per provider/model in data/model-health.json. Stdlib only.

Read-only by default: `main()` only loads and prints the table. The explicit `probe` command runs one tiny
prompt per catalog-free model, with a hard free-only guard, a first-429 stop per provider and no key values in
any output. Real blocked models stay untested with a block_reason; nothing is fabricated as a pass.

Record fields: provider, model, state (untested | working | failing | untested-needs-key), error_class (quota_429, paid_402, gone_404,
server_5xx, timeout, auth_401_403, other, or "" when working), last_test, next_test, success_rate, median_latency_ms,
tool_call_ok, context_ok, tests_count, permanent, fail_streak. A missing or refused key is a real need for a key, not a failing model.

Retest rules (set by record_result):
  quota_429   next_test = the provider's next reset (per_minute / daily / monthly window, default daily; PROVIDER_WINDOWS)
  paid_402    failing, permanent=true, next_test None: never retested, never in due()
  gone_404    +7 days
  server_5xx, timeout   +1 h, doubling on every consecutive failure, capped at 24 h
  auth_401_403   untested-needs-key, +6 h, never counted as failing
  other       +1 h
  success     working, +24 h

API (what T-217 calls): record_result(store, provider, model, outcome), due(store, now), summary(store), ensure(store, provider, model),
record_from_check(store, check_results) for the router's "Test keys" results, load(path) / save(path, store).
The store is a plain dict {"provider/model": record}; tests pass temp paths, the default path is only used when none is given.
"""
import contextlib
import copy
import json
import os
import re
import statistics
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_catalog as mc  # noqa: E402

NEEDS_KEY_STATE = "untested-needs-key"
STATES = ("untested", "working", "failing", NEEDS_KEY_STATE)
ERROR_CLASSES = ("quota_429", "paid_402", "gone_404", "server_5xx", "timeout", "auth_401_403", "other")
KEYS_HINT = "~/.dream-router/keys.env"
# T-713: every HTTP call of the scan tools sends the same User-Agent style as user-level-hooks/dream_router.py; some providers
# (api.airforce, behind Cloudflare) answer 403 to the default Python-urllib one.
USER_AGENT = "DreamRouter/scan (+https://github.com/mimmo-the-root/UEFN-dream-bot-team)"
HOUR = 3600
DAY = 86400
BACKOFF_CAP = 24 * HOUR
GONE_LIMIT = 3   # 404/410 this many times in a row: permanent until the sweep lists the model again
# Provider windows: how a quota resets. Anything missing = daily at 00:00 UTC. Edit here, nothing else changes.
PROVIDER_WINDOWS = {
    "groq": {"reset": "per_minute"},
    "openrouter": {"reset": "daily"},
    "google": {"reset": "daily"},
    "cohere": {"reset": "monthly"},
}
DEFAULT_WINDOW = {"reset": "daily", "hour_utc": 0}
LATENCY_SAMPLES = 20
TINY_PROMPT = "Reply with OK."
PROBE_TIMEOUT = 20
NETWORK_BLOCK_MARKERS = ("name or service not known", "name resolution", "getaddrinfo", "gaierror",
                         "network is unreachable", "no route to host", "connection refused",
                         "tunnel connection failed", "proxy error", "unable to resolve", "nodename nor servname")
HEALTH_ENV = "DREAM_HEALTH_PATH"


def health_path():
    """Single per-machine health store: DREAM_HEALTH_PATH override, else ~/.dream-router/model-health.json.
    Parent dir is created on demand by save(). Never prints key values."""
    override = os.environ.get(HEALTH_ENV)
    if override:
        return os.path.abspath(os.path.expanduser(os.path.expandvars(override)))
    return os.path.join(os.path.expanduser("~"), ".dream-router", "model-health.json")


def default_path():
    return health_path()


def key_of(provider, model):
    return "%s/%s" % (provider, model)


def _lock_file(path):
    return (path or default_path()) + ".lock"


def _lock_pid(lock):
    try:
        with open(lock, encoding="utf-8") as handle:
            return int(handle.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def _pid_alive(pid):
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    try:
        if os.name == "nt":
            import ctypes
            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return False
            code = ctypes.c_ulong(0)
            got = ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
            ctypes.windll.kernel32.CloseHandle(handle)
            return bool(got) and code.value == 259
        os.kill(pid, 0)
        return True
    except Exception:
        return False


_TLOCKS = {}
_TLOCKS_GUARD = threading.Lock()
_TLS = threading.local()


@contextlib.contextmanager
def file_lock(path=None, timeout=30, poll=0.1):
    """Lock for health-store writers: threads of one process (a per-file RLock: the file lock below is keyed by pid, so two threads
    of the same process would both pass it and lose updates) and, on top, other processes (the lock file). Re-entrant per thread."""
    lock = _lock_file(path)
    with _TLOCKS_GUARD:
        tl = _TLOCKS.setdefault(lock, threading.RLock())
    depth = getattr(_TLS, "depth", None)
    if depth is None:
        depth = _TLS.depth = {}
    with tl:
        if depth.get(lock, 0):
            depth[lock] += 1
            try:
                yield
            finally:
                depth[lock] -= 1
            return
        depth[lock] = 1
        try:
            with _proc_lock(path, timeout, poll):
                yield
        finally:
            depth[lock] = 0


@contextlib.contextmanager
def _proc_lock(path=None, timeout=30, poll=0.1):
    """Cross-process lock for health-store writers (Windows + POSIX). Stdlib only."""
    lock = _lock_file(path)
    os.makedirs(os.path.dirname(os.path.abspath(lock)), exist_ok=True)
    deadline = time.time() + timeout
    mine = str(os.getpid())
    fd = None
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_RDWR)
            os.write(fd, mine.encode("utf-8", "ignore"))
            break
        except FileExistsError:
            other = _lock_pid(lock)
            if other and other != os.getpid() and _pid_alive(other):
                if time.time() >= deadline:
                    raise TimeoutError("health store lock timeout: %s" % lock)
                time.sleep(poll)
                continue
            try:
                os.remove(lock)
            except OSError:
                if time.time() >= deadline:
                    raise TimeoutError("health store lock timeout: %s" % lock)
                time.sleep(poll)
    try:
        yield
    finally:
        try:
            if fd is not None:
                os.close(fd)
        except OSError:
            pass
        if _lock_pid(lock) == os.getpid():
            try:
                os.remove(lock)
            except OSError:
                pass


def load(path=None):
    try:
        with open(path or default_path(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save(path, store, *, locked=True):
    path = path or default_path()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    def _write():
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                json.dump(store, f, indent=1, sort_keys=True)
                f.flush()
                os.fsync(f.fileno())
            # Windows: os.replace fails with PermissionError while a lock-free reader (console, router) has the file open for a
            # moment. Retry for up to ~5 s; never fall back to a non-atomic write.
            for attempt in range(50):
                try:
                    os.replace(tmp, path)
                    break
                except PermissionError:
                    if attempt == 49:
                        raise
                    time.sleep(0.1)
        except Exception:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise

    if locked:
        with file_lock(path):
            _write()
    else:
        _write()


def load_tracked(path=None):
    """(store, base): the store a writer will change and a frozen copy of what it read, so save_merge writes only this writer's changes."""
    store = load(path)
    return store, copy.deepcopy(store)


def save_merge(path, store, base=None):
    """Write a store without losing another writer's changes: under the cross-process lock the file is read again, only the records
    this writer added or changed (store != base) and the ones it removed are applied on top of it, then one atomic write.
    The caller's `store` is updated to the merged result."""
    path = path or default_path()
    base = base if isinstance(base, dict) else {}
    with file_lock(path):
        current = load(path)
        for key, record in store.items():
            if base.get(key) != record:
                current[key] = record
        for key in list(current):
            if key in base and key not in store:
                del current[key]
        save(path, current, locked=False)
        store.clear()
        store.update(current)
    return store


def merge_newer(path, incoming):
    """Write `incoming` records (migration) under the lock without overwriting a record on disk that was tested more recently."""
    path = path or default_path()
    with file_lock(path):
        current = load(path)
        for key, record in (incoming or {}).items():
            have = current.get(key)
            if not isinstance(have, dict) or float((record or {}).get("last_test") or 0) >= float(have.get("last_test") or 0):
                current[key] = record
        save(path, current, locked=False)
    return current


def update_locked(path, mutate):
    """Atomic read-modify-write under cross-process lock. mutate(store) -> result."""
    path = path or default_path()
    with file_lock(path):
        store = load(path)
        result = mutate(store)
        save(path, store, locked=False)
        return result, store


def _router_module():
    """The real router provider table, loaded only when asked; no process is started on import."""
    hooks = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "user-level-hooks")
    if hooks not in sys.path:
        sys.path.insert(0, hooks)
    try:
        import dream_router
        return dream_router
    except Exception:
        return None


def _norm_id(model):
    return str(model)[7:] if str(model).startswith("models/") else str(model)


def router_home():
    return os.environ.get("DREAM_ROUTER_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")


def read_lists(directory=None):
    """KEEPER-7: {provider: set(model ids)} from the router's lists.json: the models each provider lists NOW. {} when the router never wrote it."""
    try:
        with open(os.path.join(directory or router_home(), "lists.json"), encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    out = {}
    for name, row in (data.items() if isinstance(data, dict) else []):
        ids = row.get("ids") if isinstance(row, dict) else None
        if isinstance(ids, list):
            out[name] = {_norm_id(i) for i in ids if i}
    return out


def is_paid_record(record):
    """A model with an explicit paid signal. Paid is never treated as untested."""
    if not isinstance(record, dict):
        return False
    if record.get("paid") is True:
        return True
    if record.get("error_class") == "paid_402":
        return True
    return False


def listed_counts(store, provider, ids):
    """Working / failing / paid / needs_key / untested over the models in `ids` only (the provider's current list). A listed model with
    no record counts as untested; records that left the list are not counted.

    A model that is explicitly paid (paid flag or paid_402) and not working is counted in its own `paid` counter, never as untested.
    The five add up to len(ids)."""
    working = failing = paid = needs_key = 0
    seen = set()
    for record in store.values():
        if not isinstance(record, dict) or record.get("provider") != provider:
            continue
        model = _norm_id(record.get("model", ""))
        if model not in ids or model in seen:
            continue
        seen.add(model)
        state = record.get("state")
        if state == "working":
            working += 1
        elif is_paid_record(record):
            paid += 1   # an explicit paid model is never "untested" and never probed: its own counter
        elif state == "failing":
            failing += 1
        elif state == NEEDS_KEY_STATE:
            needs_key += 1
    return {"listed": len(ids), "working": working, "failing": failing, "paid": paid, "needs_key": needs_key,
            "untested": len(ids) - working - failing - paid - needs_key}


def router_table(providers=None):
    """The router provider table: injected in tests, real providers() otherwise."""
    if providers is not None:
        return providers if isinstance(providers, dict) else {}
    dr = _router_module()
    return dr.providers() if dr else {}


def router_keys(keys=None):
    """Key *names and values* for internal use only; callers must never print or store the values."""
    if keys is not None:
        return keys if isinstance(keys, dict) else {}
    dr = _router_module()
    return dr.keys() if dr else {}


def router_key_status(provider, providers=None, keys=None):
    """Check the provider's real key lookup. Returns names/hints only, never a key value."""
    pv = router_table(providers).get(provider) or {}
    out = {"provider": provider, "keyless": bool(pv.get("keyless")),
           "key_env": str(pv.get("key") or ""), "keys_hint": KEYS_HINT,
           "ok": False, "reason": "no_key"}
    if out["keyless"]:
        out.update(ok=True, reason="")
        return out
    if not out["key_env"]:
        out["reason"] = "no_provider"
        return out
    out["ok"] = bool(router_keys(keys).get(out["key_env"]))
    out["reason"] = "" if out["ok"] else "no_key"
    return out


def router_key_value(provider, providers=None, keys=None):
    """The bearer token for the HTTP header only. Never log, print or store what this returns."""
    info = router_key_status(provider, providers, keys)
    if info["keyless"]:
        return "anonymous"
    return str(router_keys(keys).get(info["key_env"]) or "") if info["ok"] else ""


def _new(provider, model):
    return {"provider": provider, "model": model, "state": "untested", "error_class": "", "last_test": None, "next_test": 0,
            "success_rate": 0.0, "median_latency_ms": None, "tool_call_ok": None, "context_ok": None, "tests_count": 0,
            "permanent": False, "fail_streak": 0, "successes": 0, "latencies": []}


def ensure(store, provider, model):
    """Add a model as untested (due at once) when it is not in the table yet."""
    return store.setdefault(key_of(provider, model), _new(provider, model))


def classify(outcome):
    """-> (ok, error_class, extras). outcome: True/False, an HTTP status int, a string, or a dict {ok, status, error, latency_ms,
    tool_call_ok, context_ok}."""
    extras = {}
    if isinstance(outcome, dict):
        extras = {k: outcome[k] for k in ("latency_ms", "tool_call_ok", "context_ok") if k in outcome}
        if outcome.get("ok"):
            return True, "", extras
        err = outcome.get("error") or outcome.get("status") or outcome.get("error_class")
    elif outcome is True or outcome == "success":
        return True, "", extras
    else:
        err = outcome
    s = str(err).lower() if err is not None else ""
    if s in ERROR_CLASSES:
        return False, s, extras
    if (re.match(r"^(http\s*)?(401|403)\b", s) or s in ("unauthorized", "forbidden", "invalid key", "bad key",
                                                       "key refused", "key was refused", "authentication failed")):
        return False, "auth_401_403", extras
    if s.startswith("5") and s[:3].isdigit():
        return False, "server_5xx", extras
    return False, {"429": "quota_429", "402": "paid_402", "404": "gone_404", "410": "gone_404", "timeout": "timeout", "timed out": "timeout"}.get(s, "other"), extras


def next_reset(provider, now):
    """The provider's next quota reset after `now` (epoch seconds, UTC)."""
    w = dict(DEFAULT_WINDOW, **PROVIDER_WINDOWS.get(provider, {}))
    t = datetime.fromtimestamp(now, tz=timezone.utc)
    if w["reset"] == "per_minute":
        nxt = t.replace(second=0, microsecond=0) + timedelta(minutes=1)
    elif w["reset"] == "monthly":
        first = t.replace(day=1, hour=int(w.get("hour_utc", 0)), minute=0, second=0, microsecond=0)
        nxt = (first.replace(year=first.year + 1, month=1) if first.month == 12 else first.replace(month=first.month + 1))
    else:
        nxt = t.replace(hour=int(w.get("hour_utc", 0)), minute=0, second=0, microsecond=0)
        if nxt <= t:
            nxt += timedelta(days=1)
    return nxt.timestamp()


def record_result(store, provider, model, outcome, now=None):
    """Record one test. Returns the record. Does not save (call save(path, store))."""
    now = time.time() if now is None else now
    r = ensure(store, provider, model)
    ok, err, extras = classify(outcome)
    r["tests_count"] += 1
    r["last_test"] = now
    if "latency_ms" in extras and extras["latency_ms"] is not None:
        r["latencies"] = (r.get("latencies") or [])[-(LATENCY_SAMPLES - 1):] + [float(extras["latency_ms"])]
        r["median_latency_ms"] = statistics.median(r["latencies"])
    for k in ("tool_call_ok", "context_ok"):
        if k in extras:
            r[k] = extras[k]
    if ok:
        r["successes"] = int(r.get("successes", 0)) + 1
        r.update(state="working", error_class="", fail_streak=0, permanent=False, next_test=now + DAY)
    elif err == "auth_401_403":
        r.update(state=NEEDS_KEY_STATE, error_class=err, permanent=False,
                 next_test=now + 6 * HOUR, block_reason="auth_401_403")
        r["fail_streak"] = int(r.get("fail_streak", 0)) + 1
    else:
        previous = r.get("error_class") if r.get("state") == "failing" else ""
        r["state"], r["error_class"] = "failing", err
        r["fail_streak"] = int(r.get("fail_streak", 0)) + 1
        r["gone_streak"] = (int(r.get("gone_streak", 0)) + 1) if (err == "gone_404" and previous == "gone_404") else (1 if err == "gone_404" else 0)
        r["permanent"] = err == "paid_402" or (err == "gone_404" and r["gone_streak"] >= GONE_LIMIT)
        if r["permanent"]:
            r["next_test"] = None   # paid, or gone (404/410) three times in a row: only a new listing from the sweep brings it back
        elif err == "quota_429":
            r["next_test"] = next_reset(provider, now)
        else:   # KEEPER-4: 1 h, doubled at every failure in a row, up to 24 h (404/410, 5xx, timeouts and everything else)
            r["next_test"] = now + min(HOUR * (2 ** (r["fail_streak"] - 1)), BACKOFF_CAP)
    r["success_rate"] = round(r["successes"] / r["tests_count"], 3)
    return r


def _due_group(record):
    state = record.get("state")
    if state == "untested":
        return 0   # never tested (news from the sweep)
    if state == "working":
        return 1   # working, to refresh: the oldest first
    if state == "failing":
        return 2   # failed, with a growing delay (only those whose delay has passed are here)
    return 3       # needs a key


def due(store, now=None):
    """Records whose next_test has passed. Order (KEEPER-4): never tested, then working to refresh (oldest first),
    then failed ones (their delay grows at every failure). Permanent failures never."""
    now = time.time() if now is None else now
    rows = [r for r in store.values() if not r.get("permanent") and r.get("next_test") is not None and r["next_test"] <= now]
    rows.sort(key=lambda r: (_due_group(r), r.get("last_test") or 0, r["provider"], r["model"]))
    return rows


def relist(store, provider, ids, now=None):
    """The sweep listed these models again: a model that was made permanent because it was gone (404/410) gets a new chance.
    A paid (402) permanent record stays. Returns how many records came back."""
    now = time.time() if now is None else now
    wanted = set(ids)
    back = 0
    for r in store.values():
        if (isinstance(r, dict) and r.get("provider") == provider and r.get("model") in wanted and r.get("permanent")
                and r.get("error_class") == "gone_404"):
            r.update(permanent=False, gone_streak=0, fail_streak=0, state="untested", error_class="", next_test=now)
            back += 1
    return back


def summary(store):
    """Counts for the console: working / failing / untested, plus needs-key kept out of failing."""
    out = {"total": len(store), "working": 0, "failing": 0, "untested": 0, "needs_key": 0,
           "permanent": 0, "by_provider": {}, "by_error_class": {}}
    for r in store.values():
        st = r.get("state") if r.get("state") in STATES else "untested"
        if st == NEEDS_KEY_STATE:
            out["needs_key"] += 1
        else:
            out[st] += 1
        out["permanent"] += 1 if r.get("permanent") else 0
        p = out["by_provider"].setdefault(r["provider"], {"working": 0, "failing": 0, "untested": 0})
        if st == NEEDS_KEY_STATE:
            p["needs_key"] = p.get("needs_key", 0) + 1
        else:
            p[st] += 1
        if st == "failing":
            out["by_error_class"][r.get("error_class") or "other"] = out["by_error_class"].get(r.get("error_class") or "other", 0) + 1
    return out


def record_from_check(store, results, now=None):
    """Feed the router's 'Test keys' answer (POST /router/check -> results[{provider, ok, model?, why?, detail?}]) into the table.
    A provider with no key is skipped; the model is the one the router picked, or '(key)' when none. Returns how many were recorded."""
    n = 0
    for x in results or []:
        if x.get("why") == "no key":
            continue
        model = x.get("model") or "(key)"
        if x.get("ok"):
            outcome = {"ok": True}
        else:
            text = " ".join(str(x.get(k, "")) for k in ("why", "detail")).lower()
            if "401" in text or "403" in text or "unauthor" in text or "forbidden" in text or "key was refused" in text:
                outcome = "auth_401_403"
            elif "limit" in text or "429" in text:
                outcome = "quota_429"
            elif "402" in text or "payment" in text or "billing" in text:
                outcome = "paid_402"
            elif "404" in text:
                outcome = "gone_404"
            elif "timeout" in text or "timed out" in text:
                outcome = "timeout"
            elif "http 5" in text:
                outcome = "server_5xx"
            else:
                outcome = "other"
        record_result(store, x.get("provider", "?"), model, outcome, now)
        n += 1
    return n


def catalog_data(catalog=None):
    """Accept a dict, a catalog path or None (the shipped catalog). Never includes key values in output."""
    if isinstance(catalog, dict):
        return catalog
    if catalog is None:
        return mc.load()
    try:
        with open(os.fspath(catalog), encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError, TypeError):
        return {}
    return data if isinstance(data, dict) else {}


def is_free_target(provider, model, catalog=None):
    name = str(model or "").strip()
    return bool(name) and bool(mc.is_free(provider, name, catalog_data(catalog)))


def assert_free(provider, model, catalog=None):
    """Hard guard before any network call: paid and unknown-price ids are refused."""
    if not is_free_target(provider, model, catalog):
        raise ValueError("refusing non-free model %s/%s" % (provider, model))


def free_targets(catalog=None):
    data = catalog_data(catalog)
    rows = []
    for provider, meta in data.items():
        entry = meta if isinstance(meta, dict) else {}
        models = entry.get("models")
        if not isinstance(models, list):
            continue
        auth = entry.get("auth") if isinstance(entry.get("auth"), dict) else {}
        for model in models:
            name = str(model)
            if is_free_target(provider, name, data):
                rows.append({"provider": str(provider), "model": name, "entry": entry,
                             "base_url": str(entry.get("base_url") or ""),
                             "key_env": str(auth.get("key_env") or entry.get("key_env") or ""),
                             "auth": str(auth.get("type") or "bearer_env")})
    return rows


def read_key(key_env, key_reader=None):
    """Read one key only into an HTTP header; the value is never printed, logged or stored."""
    name = str(key_env or "")
    if not name:
        return ""
    if key_reader is not None:
        return str(key_reader(name) or "")
    value = os.environ.get(name, "")
    if value:
        return value
    path = os.path.join(os.path.expanduser("~"), ".dream-router", "keys.env")
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.strip().startswith(name + "="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


def mark_blocked(store, provider, model, reason, now=None, info=None):
    """A missing or refused key needs a key; a network block stays untested. Neither is a failing model."""
    record = ensure(store, provider, model)
    key_problem = reason == "no_key" or str(reason).startswith("auth_401_403")
    record.update(state=NEEDS_KEY_STATE if key_problem else "untested",
                  error_class="auth_401_403" if key_problem else "",
                  block_reason=str(reason), last_checked=now)
    if key_problem:
        record["next_test"] = (time.time() if now is None else float(now)) + 6 * HOUR
        record.setdefault("block_reason", "no_key")
    for k, v in (info or {}).items():
        record[k] = v
    return record


def http_probe(target, prompt=TINY_PROMPT, timeout=PROBE_TIMEOUT, key_reader=None):
    """One tiny chat prompt to one catalog-free model. Never returns or prints key material."""
    base = str(target.get("base_url") or "")
    if not base:
        return {"ok": False, "error": "other", "detail": "no base_url"}
    headers = {"Content-Type": "application/json", "User-Agent": USER_AGENT}
    key_env = target.get("key_env") or ""
    if str(target.get("auth") or "") != "keyless" and key_env:
        key = read_key(key_env, key_reader)
        if key:
            headers["Authorization"] = "Bearer " + key
    payload = json.dumps({"model": target["model"],
                          "messages": [{"role": "user", "content": prompt}],
                          "max_tokens": 8, "temperature": 0}).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=payload,
                                 headers=headers, method="POST")
    started = time.monotonic()

    def elapsed():
        return round((time.monotonic() - started) * 1000, 1)

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": int(exc.code), "latency_ms": elapsed()}
    except Exception as exc:
        detail = str(exc).lower()
        if type(exc).__name__ in ("TimeoutError", "socket.timeout") or "timed out" in detail or "timeout" in detail:
            return {"ok": False, "error": "timeout", "latency_ms": elapsed()}
        if any(marker in detail for marker in NETWORK_BLOCK_MARKERS):
            return {"ok": False, "blocked": "network_unreachable", "detail": type(exc).__name__}
        return {"ok": False, "error": "other", "detail": type(exc).__name__}
    text = ""
    if isinstance(body, dict):
        choices = body.get("choices") or []
        if choices and isinstance(choices[0], dict):
            first = choices[0]
            message = first.get("message")
            text = (message.get("content") if isinstance(message, dict) else None) or first.get("text") or ""
    return {"ok": True, "text": str(text), "latency_ms": elapsed()}


def keeper_plan(store, catalog=None, now=None):
    """Report only: what the keeper would do. It is not enabled and writes no keeper state."""
    allowed = {(row["provider"], row["model"]) for row in free_targets(catalog)}
    waiting = [row for row in due(store, now) if (row["provider"], row["model"]) in allowed]
    return {"enabled": False, "due_count": len(waiting),
            "due": ["%s/%s" % (row["provider"], row["model"]) for row in waiting[:10]],
            "spacing_min": 2, "daily_calls_cap": 100, "busy_min": 10}


def _write_json(path, payload):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=1, sort_keys=True)


def store_view(store, targets, calls=None):
    """The report rows and the four counts, taken only from real records."""
    counts = {"total": len(targets), "working": 0, "failing": 0, "needs_key": 0, "untested": 0}
    rows = []
    latency_by_model = {"%s/%s" % (c["provider"], c["model"]): c.get("latency_ms") for c in (calls or [])}
    for row in targets:
        record = store[key_of(row["provider"], row["model"])]
        state = record.get("state") if record.get("state") in STATES else "untested"
        if state == NEEDS_KEY_STATE:
            counts["needs_key"] += 1
        else:
            counts[state] += 1
        ident = key_of(row["provider"], row["model"])
        rows.append({"provider": row["provider"], "model": row["model"],
                     "state": "needs key" if state == NEEDS_KEY_STATE else state,
                     "error_class": record.get("error_class") or record.get("block_reason") or "",
                     "latency_ms": record.get("median_latency_ms") or latency_by_model.get(ident),
                     "block_reason": record.get("block_reason") or "",
                     "key_env": record.get("key_env") or "", "keys_hint": record.get("keys_hint") or ""})
    return {"counts": counts, "rows": rows}


def reclassify_log(log, store):
    """Re-derive classes from HTTP statuses already recorded. No new call, no change to test counts."""
    changed = []
    for call in log.get("calls") or []:
        status = call.get("http")
        if not call.get("free") or call.get("blocked") or not status:
            continue
        ok, err, _ = classify({"ok": False, "status": status})
        if ok or err == "other" or call.get("error_class") == err:
            continue
        call["error_class"] = err
        record = store.get(key_of(call["provider"], call["model"]))
        if record and (record.get("state") == "failing" or err == "auth_401_403"):
            last = record.get("last_test") or 0
            if err == "paid_402":
                record.update(state="failing", error_class=err, permanent=True, next_test=None)
            elif err == "gone_404":
                record.update(state="failing", error_class=err, permanent=False, next_test=last + 7 * DAY)
            elif err == "quota_429":
                record.update(state="failing", error_class=err, permanent=False, next_test=next_reset(call["provider"], last))
            elif err in ("server_5xx", "timeout"):
                streak = max(1, int(record.get("fail_streak") or 1))
                record.update(state="failing", error_class=err, permanent=False,
                              next_test=last + min(HOUR * (2 ** (streak - 1)), BACKOFF_CAP))
            elif err == "auth_401_403":
                record.update(state=NEEDS_KEY_STATE, error_class=err, permanent=False,
                              next_test=last + 6 * HOUR, block_reason="auth_401_403")
        changed.append("%s/%s:%s" % (call["provider"], call["model"], err))
    return changed


def probe_catalog(catalog=None, store=None, caller=None, log=None, path=None, log_path=None,
                  now=None, prompt=TINY_PROMPT, key_present=None, key_reader=None, timeout=PROBE_TIMEOUT,
                  providers=None, keys=None):
    """One tiny prompt per catalog-free model. First 429 stops that provider. Real states only."""
    now = time.time() if now is None else float(now)
    data = catalog_data(catalog)
    targets = free_targets(data)
    by_provider = {}
    for row in targets:
        by_provider.setdefault(row["provider"], []).append(row)
    store = store if store is not None else {}
    log = log if log is not None else {}
    calls, blocked, stops = [], [], []
    log.update(date=time.strftime("%Y-%m-%d", time.gmtime(now)), prompt=prompt, free_only=True,
               paid_calls=0, calls=calls, blocked=blocked, provider_stops=stops)
    for provider in sorted(by_provider):
        for index, row in enumerate(by_provider[provider]):
            model = row["model"]
            assert_free(provider, model, data)
            ensure(store, provider, model)
            if re.search(r"\{[^}]+\}", row["base_url"]):
                reason = "unresolved_base_url"
                mark_blocked(store, provider, model, reason, now)
                audit = {"provider": provider, "model": model, "free": True, "blocked": reason}
                blocked.append(audit)
                calls.append(audit)
                continue
            info = router_key_status(provider, providers, keys)
            need_key = str(row["auth"]) != "keyless" and (bool(row["key_env"]) or not info["keyless"])
            if need_key:
                key_env = info["key_env"] or row["key_env"]
                present = key_present(key_env) if key_present is not None else info["ok"]
                if not present:
                    reason = "no_key"
                    mark_blocked(store, provider, model, reason, now,
                                 {"provider": provider, "key_env": key_env, "keys_hint": KEYS_HINT})
                    audit = {"provider": provider, "model": model, "free": True, "blocked": reason,
                             "auth_env": key_env}
                    blocked.append(audit)
                    calls.append(audit)
                    continue
            audit = {"provider": provider, "model": model, "free": True,
                     "auth_env": info["key_env"] or row["key_env"] if need_key else "",
                     "auth": "present" if need_key else "keyless"}
            try:
                response = caller(provider, model, prompt) if caller is not None else http_probe(row, prompt, timeout, key_reader)
            except Exception as exc:
                response = {"ok": False, "error": type(exc).__name__}
            latency = response.get("latency_ms") if isinstance(response, dict) else None
            audit["latency_ms"] = latency
            if isinstance(response, dict) and response.get("blocked"):
                reason = str(response["blocked"])
                mark_blocked(store, provider, model, reason, now)
                audit["blocked"] = reason
                blocked.append(audit)
                calls.append(audit)
                continue
            status = response.get("status") if isinstance(response, dict) else None
            if status in (429, 402):
                reason = "quota_429" if status == 429 else "paid_402"
                record_result(store, provider, model, {"ok": False, "status": int(status), "latency_ms": latency}, now)
                stops.append({"provider": provider, "reason": reason, "after": model})
                audit.update(http=status, state="failing", error_class=reason)
                calls.append(audit)
                for rest in by_provider[provider][index + 1:]:
                    ident = key_of(provider, rest["model"])
                    previous = store.get(ident)
                    if not previous or previous.get("state") == "untested":
                        mark_blocked(store, provider, rest["model"], "provider_stopped:" + reason, now)
                break
            if isinstance(response, dict) and response.get("ok") is True:
                outcome = {"ok": True, "latency_ms": latency}
            elif status is not None:
                outcome = {"ok": False, "status": status, "latency_ms": latency}
            else:
                err = response.get("error") if isinstance(response, dict) else None
                outcome = {"ok": False, "error": str(err or "other"), "latency_ms": latency}
            record = record_result(store, provider, model, outcome, now)
            audit.update(state=record["state"], error_class=record["error_class"], http=status or "")
            calls.append(audit)
    result = {"calls": calls, "blocked": blocked, "provider_stops": stops, "paid_calls": 0,
              "keeper": keeper_plan(store, data, now), "log": log}
    result.update(store_view(store, targets, calls))
    log["counts"] = result["counts"]
    log["keeper"] = result["keeper"]
    if path:
        save(path, store)
    if log_path:
        _write_json(log_path, log)
    return result


def write_report(path, result, catalog=None):
    """Short markdown table: model, state, error class, latency, plus real counts and the keeper plan."""
    date = result.get("log", {}).get("date") or time.strftime("%Y-%m-%d", time.gmtime())
    counts = result["counts"]
    lines = ["# Free models pass — %s" % date, "",
             "Only catalog-free ids were called, one tiny prompt each. Paid calls: 0.", "",
             "| Model | State | Error class | Latency (ms) |",
             "|---|---|---|---|"]
    for row in result["rows"]:
        latency = row.get("latency_ms")
        shown = ("%.1f" % latency) if isinstance(latency, (int, float)) else "—"
        lines.append("| %s/%s | %s | %s | %s |" % (row["provider"], row["model"], row["state"],
                                                   row["error_class"] or "—", shown))
    lines += ["", "Counts: working %d, failing %d, needs key %d, untested %d (total %d)." %
              (counts["working"], counts["failing"], counts["needs_key"], counts["untested"], counts["total"]), ""]
    if result["provider_stops"]:
        lines.append("Provider stops: " + "; ".join("%s after %s (%s)" %
                     (s["provider"], s["after"], s["reason"]) for s in result["provider_stops"]))
        lines.append("")
    if result["blocked"]:
        lines.append("Blocked (not tested): " + "; ".join("%s/%s (%s)" %
                     (b["provider"], b["model"], b.get("blocked") or b.get("reason")) for b in result["blocked"]))
        lines.append("")
    keeper = result["keeper"]
    due = ", ".join(keeper["due"]) or "none"
    lines += ["## Keeper", "",
              "Not enabled by default; nothing is switched on here. It probes one due free model per run "
              "(%d due now: %s), spaces providers by %d minutes and caps at %d calls a day; it skips "
              "paid, permanent, non-free and needs-key ids." % (keeper["due_count"], due, keeper["spacing_min"],
                                                                keeper["daily_calls_cap"]), ""]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "refresh":
        def flag(name, default):
            return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default

        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        catalog = flag("--catalog", None)
        health = flag("--health", default_path())
        log_path = flag("--log", os.path.join(root, "data", "model-health-pass.json"))
        report = flag("--report", os.path.join(root, "plan", "FREE-MODELS-PASS-2026-11-26.md"))
        store, log = load(health), load(log_path)
        changed = reclassify_log(log, store)
        result = {"calls": log.get("calls") or [], "blocked": log.get("blocked") or [],
                  "provider_stops": log.get("provider_stops") or [], "paid_calls": 0,
                  "keeper": keeper_plan(store, catalog), "log": log}
        result.update(store_view(store, free_targets(catalog), log.get("calls")))
        save(health, store)
        _write_json(log_path, log)
        write_report(report, result, catalog)
        print(json.dumps({"reclassified": changed, "counts": result["counts"], "paid_calls": 0}, indent=1))
        return 0
    if argv and argv[0] == "probe":
        def flag(name, default):
            return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default

        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        catalog = flag("--catalog", None)
        health = flag("--health", default_path())
        log_path = flag("--log", os.path.join(root, "data", "model-health-pass.json"))
        report = flag("--report", os.path.join(root, "plan", "FREE-MODELS-PASS-2026-11-26.md"))
        store = load(health)
        result = probe_catalog(catalog, store=store, path=health, log_path=log_path)
        write_report(report, result, catalog)
        print(json.dumps({"counts": result["counts"], "paid_calls": 0,
                          "provider_stops": result["provider_stops"], "keeper": result["keeper"],
                          "health": health, "log": log_path, "report": report}, indent=1))
        return 0
    path = argv[1] if len(argv) > 1 else None
    store = load(path)
    if argv and argv[0] == "due":
        for r in due(store):
            print("%s/%s %s" % (r["provider"], r["model"], r["state"]))
        return 0
    print(json.dumps(summary(store), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
