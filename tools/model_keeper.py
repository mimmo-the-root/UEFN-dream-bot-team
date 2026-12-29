#!/usr/bin/env python3
"""Model keeper (T-217): slow, free-only, rule-scored probes into data/model-health.json.

One probe per run. The next model comes from model_health.due(); providers are spaced, capped
per UTC day and checked for busy workers. A paid or unknown-price model is refused before a
network call. No LLM judge: the fixed three-level mini task is scored by rules. Stdlib only.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_catalog as mc  # noqa: E402
import model_health as mh  # noqa: E402
import model_kinds as mk_kinds  # noqa: E402
import model_translate as mt  # noqa: E402
try:
    import model_route as mr  # noqa: E402
except ImportError:
    mr = None

KEYLESS_PROVIDERS = {"pollinations"}
PAID_PROVIDERS = {"claude-plan", "anthropic", "deepseek", "zenmux"}  # T-238: same paid set as the router catalog
MINI_TASK = (
    "Reply on three lines, nothing else.\n"
    "1) Say OK.\n"
    "2) What is 2+3? Give only the number.\n"
    "3) Sort 3,1,2 ascending as comma-separated digits.\n"
)
DEFAULT_SETTINGS = {"spacing_min": 2, "daily_quota": 1000, "quota_share": 0.10, "busy_min": 10, "interval_min": 10}
MAX_DAILY_CALLS = 100


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def setting(settings, key, default=None):
    settings = settings or {}
    nested = settings.get("model_keeper")
    if isinstance(nested, dict) and key in nested:
        return nested[key]
    dotted = "model_keeper." + key
    if dotted in settings:
        return settings[dotted]
    if key in settings:
        return settings[key]
    return DEFAULT_SETTINGS.get(key) if default is None else default


def _paths(lab=None, paths=None):
    # T-831: keeper data and logs live in the Lab (UEFN_LAB or CLAUDE_PROJECT_DIR/Claude), not in the kit repo
    env_lab = os.environ.get("UEFN_LAB") or (os.path.join(os.environ["CLAUDE_PROJECT_DIR"], "Claude") if os.environ.get("CLAUDE_PROJECT_DIR") else "")
    lab = lab or env_lab or os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Claude"))
    root = os.path.dirname(lab) if os.path.basename(os.path.normpath(lab)).lower() == "claude" else lab
    # T-1052: in a project the data stays inside Claude/; only the kit repo's own run uses <kit>/data
    data = os.path.join(root if os.path.isfile(os.path.join(root, "tools", "model_keeper.py")) else lab, "data")
    out = {
        "health": mh.health_path(),
        "state": os.path.join(data, "model-keeper.json"),
        "catalog": os.path.join(data, "provider-catalog.json"),
        "activity": os.path.join(lab, "logs", "cod-activity.jsonl"),
        "heartbeat": os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md"),
        "decision": os.path.join(lab, "logs", "model-keeper.jsonl"),
        "meta": os.path.join(data, "model-listing-meta.json"),
    }
    if not os.path.isfile(out["catalog"]):
        # T-619: a lab without its own catalog used to give 0 entries -> every probe failed with "no base_url"
        kit = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "provider-catalog.json")
        if os.path.isfile(kit):
            out["catalog"] = kit
    if paths:
        out.update({k: v for k, v in paths.items() if v is not None})
    return out


def load_state(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(path, state):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(state, handle, indent=1, sort_keys=True)


def catalog_entries(catalog):
    if callable(catalog):
        catalog = catalog()
    if isinstance(catalog, (str, bytes, os.PathLike)):
        try:
            with open(os.fspath(catalog), encoding="utf-8") as handle:
                catalog = json.load(handle)
        except (OSError, ValueError):
            return []
    rows = []
    pairs = []
    if isinstance(catalog, dict):
        for provider, value in catalog.items():
            meta = value if isinstance(value, dict) else {}
            models = value.get("models") if isinstance(value, dict) and isinstance(value.get("models"), list) else value
            if isinstance(models, list):
                pairs.extend((provider, model, meta) for model in models)
    elif isinstance(catalog, list):
        for item in catalog:
            if isinstance(item, dict) and item.get("provider") and (item.get("model") or item.get("id")):
                meta = item.get("entry") if isinstance(item.get("entry"), dict) else item
                pairs.append((item["provider"], item.get("model") or item.get("id"), meta))
    for provider, model, meta in pairs:
        entry = dict(meta) if isinstance(meta, dict) else {}
        if isinstance(model, dict):
            entry.update(model)
            name = model.get("model") or model.get("id")
        else:
            name = model
        if not provider or not name:
            continue
        rows.append({"provider": str(provider), "model": str(name), "entry": entry})
    return rows


class _ProviderEntries(dict):
    """(provider, model) -> catalog entry; a model the sweep found (not in the catalog) gets its provider's entry (base_url, auth, patterns).
    KEEPER-4: without this the keeper called such a model with no address and recorded a false failure."""
    def __init__(self, entries):
        super().__init__(((row["provider"], row["model"]), row["entry"]) for row in entries)
        self.by_provider = {}
        for row in entries:
            self.by_provider.setdefault(row["provider"], row["entry"])

    def get(self, key, default=None):
        found = super().get(key)
        return found if found is not None else self.by_provider.get(key[0], default)


def is_free(provider, model, entry=None, paid_ids=None):
    paid_ids = paid_ids or ()
    ident = mh.key_of(provider, model)
    if ident in paid_ids or model in paid_ids:
        return False, "paid: marked paid by a previous 402"
    if str(provider).lower() in PAID_PROVIDERS:  # T-238: a paid provider is never free, whatever the model name says
        return False, "paid: paid provider"
    if str(model).lower().endswith(":free"):
        return True, ":free suffix"
    if str(provider).lower() in KEYLESS_PROVIDERS:
        return True, "keyless provider"
    entry = entry if isinstance(entry, dict) else {}
    for pattern in entry.get("paid_patterns") or ():
        try:
            if re.search(str(pattern), str(model), re.I):
                return False, "paid: catalog paid pattern"
        except re.error:
            continue
    if mc.is_free(provider, model) or mc.is_free(provider, model, {provider: entry}):
        reason = mc.free_reason(provider, model)
        if reason.startswith("unknown"):
            reason = mc.free_reason(provider, model, {provider: entry})
        return True, reason
    if entry.get("free") is True:
        return True, "catalog: known free tier"
    price = entry.get("price")
    if isinstance(price, str) and price.strip().lower() in ("free", "0", "0.0"):
        return True, "catalog: free price"
    if isinstance(price, (int, float)) and price == 0:
        return True, "catalog: free price"
    if entry.get("free") is False:
        return False, "paid: catalog says paid"
    if price not in (None, ""):
        return False, "paid: catalog price is not free"
    return False, "unknown: price not in the free allowlist"


def key_status(provider, entry, providers=None, keys=None):
    """Check the real router provider table; a catalog entry is only a fallback for test/fake providers."""
    if provider in mh.router_table(providers):
        return mh.router_key_status(provider, providers, keys)
    meta = entry if isinstance(entry, dict) else {}
    auth = meta.get("auth") if isinstance(meta.get("auth"), dict) else {}
    env = str(meta.get("key_env") or auth.get("key_env") or "")
    keyless = (meta.get("keyless") is True or str(auth.get("type") or meta.get("auth") or "").lower() == "keyless"
               or not env)
    ok = True if keyless else bool(mh.router_keys(keys).get(env) or mh.read_key(env))
    return {"provider": provider, "keyless": keyless, "key_env": env, "keys_hint": mh.KEYS_HINT,
            "ok": ok, "reason": "" if ok else "no_key"}


def score_answer(text):
    lines = [re.sub(r"^\s*\d+[.)]\s*", "", line).strip() for line in str(text or "").splitlines() if line.strip()]
    joined = " ".join(lines).lower()
    score = 0
    if "ok" in joined:
        score += 1
    if re.search(r"(^|\D)5($|\D)", joined):
        score += 1
    if "1,2,3" in re.sub(r"\s+", "", joined):
        score += 1
    return score


def _parse_time(value):
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return datetime.datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.datetime.strptime(text, fmt).timestamp()
        except ValueError:
            continue
    return None


def workers_busy(lab, now, paths=None, settings=None, activity_path=None, heartbeat_path=None):
    paths = paths or {}
    activity = activity_path or paths.get("activity")
    heartbeat = heartbeat_path or paths.get("heartbeat")
    busy_s = _num(setting(settings, "busy_min", 10), 10) * 60
    if activity and os.path.isfile(activity):
        try:
            with open(activity, encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    stamp = _parse_time(row.get("ts") or row.get("time") or row.get("timestamp"))
                    if stamp is not None and 0 <= now - stamp <= busy_s:
                        return True
        except OSError:
            pass
    if heartbeat and os.path.isfile(heartbeat):
        try:
            with open(heartbeat, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            state = re.search(r"(?im)^state:\s*(\S+)", text)
            current = re.search(r"(?im)^current:\s*(\S+)", text)
            poll = re.search(r"(?im)^last_poll:\s*(.+)$", text)
            stamp = _parse_time(poll.group(1)) if poll else None
            if state and state.group(1).lower() == "working" and current and current.group(1).lower() not in ("none", ""):
                if stamp is not None and 0 <= now - stamp <= busy_s:
                    return True
        except OSError:
            pass
    return False


def diff_models(state, entries, now=None):
    fresh = {}
    for row in entries:
        fresh.setdefault(row["provider"], set()).add(row["model"])
    fresh = {provider: sorted(models) for provider, models in fresh.items()}
    old = state.get("snapshots") or {}
    diff = {}
    for provider, models in fresh.items():
        before = set(old.get(provider) or [])
        added = sorted(set(models) - before)
        removed = sorted(before - set(models))
        if added or removed:
            diff[provider] = {"added": added, "removed": removed}
    for provider in old:
        if provider not in fresh:
            diff[provider] = {"added": [], "removed": sorted(old[provider])}
    state["snapshots"] = fresh
    state["last_diff"] = {"ts": now, "providers": diff}
    return diff


def _day(now):
    return time.strftime("%Y-%m-%d", time.gmtime(now))


def _call_state(state, provider, now):
    calls = state.setdefault("calls", [])
    day = _day(now)
    todays = [c for c in calls if c.get("provider") == provider and c.get("day") == day]
    last = max((_num(c.get("ts"), 0) for c in calls if c.get("provider") == provider), default=None)
    return len(todays), last


def probe(store, state, catalog, caller, now=None, settings=None, lab=None, paths=None,
          providers=None, keys=None, cap_limit=None):
    now = time.time() if now is None else float(now)
    caller = caller or (lambda provider, model, prompt: {"ok": False, "error": "other"})
    entries = catalog_entries(catalog)
    diff = diff_models(state, entries, now)
    state.setdefault("paid", [])
    skipped = []
    if lab and workers_busy(lab, now, paths=paths, settings=settings):
        return {"probe": None, "reason": "workers_busy", "diff": diff, "skipped": skipped}
    paid_ids = set(state["paid"])
    by_model = _ProviderEntries(entries)
    free = []
    for row in entries:
        allowed, reason = is_free(row["provider"], row["model"], row["entry"], paid_ids)
        if not allowed:
            skipped.append({"provider": row["provider"], "model": row["model"], "reason": reason})
            continue
        info = key_status(row["provider"], row["entry"], providers, keys)
        if not info["ok"]:
            mh.mark_blocked(store, row["provider"], row["model"], info["reason"] or "no_key", now,
                            {"provider": row["provider"], "key_env": info["key_env"], "keys_hint": info["keys_hint"]})
            skipped.append({"provider": row["provider"], "model": row["model"],
                            "reason": "needs key: %s in %s" % (info["key_env"] or "provider key", info["keys_hint"])})
            continue
        free.append(row)
        mh.ensure(store, row["provider"], row["model"])
    spacing_s = _num(setting(settings, "spacing_min", 2), 2) * 60
    cap = min(MAX_DAILY_CALLS, max(0, int(_num(setting(settings, "daily_quota", 1000), 1000)
                                          * _num(setting(settings, "quota_share", 0.10), 0.10))))
    if cap_limit is not None:   # KEEPER-1: the loop command may only LOWER the cap (a test run), never raise it
        cap = min(cap, max(0, int(cap_limit)))
    day = _day(now)
    day_calls = sum(1 for c in state.get("calls", []) if c.get("day") == day)
    stops = state.setdefault("provider_stops", {})
    for provider in list(stops):
        if _num(stops[provider].get("until"), 0) <= now:
            stops.pop(provider, None)
    for record in mh.due(store, now):
        provider, model = record["provider"], record["model"]
        if record.get("non_text") or (record.get("kinds") and "chat" not in record["kinds"]):
            continue   # T-783: image, audio, embedding and other kinds are registered but never called by the text probe
        entry = by_model.get((provider, model))
        allowed, reason = is_free(provider, model, entry, paid_ids)
        if not allowed:
            skipped.append({"provider": provider, "model": model, "reason": reason})
            continue
        info = key_status(provider, entry, providers, keys)
        if not info["ok"]:
            mh.mark_blocked(store, provider, model, info["reason"] or "no_key", now,
                            {"provider": provider, "key_env": info["key_env"], "keys_hint": info["keys_hint"]})
            skipped.append({"provider": provider, "model": model,
                            "reason": "needs key: %s in %s" % (info["key_env"] or "provider key", info["keys_hint"])})
            continue
        stop = stops.get(provider)
        if stop:
            skipped.append({"provider": provider, "model": model,
                            "reason": "provider stopped after %s until reset %s" % (stop.get("reason"), int(_num(stop.get("until"))))})
            continue
        count, last = _call_state(state, provider, now)
        if last is not None and now - last < spacing_s:
            skipped.append({"provider": provider, "model": model, "reason": "spaced: provider called less than %s minutes ago" % (spacing_s / 60)})
            continue
        if count >= cap or day_calls >= cap:
            skipped.append({"provider": provider, "model": model, "reason": "quota: daily cap %s reached" % cap})
            continue
        try:
            response = caller(provider, model, MINI_TASK)
        except Exception as exc:
            response = {"ok": False, "error": type(exc).__name__, "detail": str(exc)}
        status = response.get("status") or response.get("http") if isinstance(response, dict) else None
        latency = response.get("latency_ms") if isinstance(response, dict) else None
        if status == 402:
            ident = mh.key_of(provider, model)
            if ident not in state["paid"]:
                state["paid"].append(ident)
            mh.record_result(store, provider, model, 402, now)
            state.setdefault("calls", []).append({"provider": provider, "model": model, "ts": now, "day": day, "status": 402})
            return {"probe": {"provider": provider, "model": model, "score": 0, "status": 402}, "diff": diff, "skipped": skipped}
        if status == 429:
            stops[provider] = {"reason": "quota_429", "until": mh.next_reset(provider, now)}
            mh.record_result(store, provider, model, 429, now)
            state.setdefault("calls", []).append({"provider": provider, "model": model, "ts": now, "day": day, "status": 429})
            return {"probe": {"provider": provider, "model": model, "score": 0, "status": 429}, "diff": diff, "skipped": skipped}
        if isinstance(response, dict):
            text = response.get("text") or response.get("content") or ""
        else:
            text = response
        score = score_answer(text)
        # T-783: the keeper never sets tool_call_ok (the word OK is not a tool call); only model_sweep's real test does
        outcome = {"ok": score == 3, "latency_ms": latency, "context_ok": score >= 2}
        if isinstance(response, dict) and not text and (response.get("ok") is False or (status and status != 200)):
            # KEEPER-4: the HTTP status used to be dropped here (404/410/400 all became "other", retried every hour)
            outcome = {"ok": False, "status": status or response.get("error") or "other", "latency_ms": latency}
        mh.record_result(store, provider, model, outcome, now)
        row = {"provider": provider, "model": model, "ts": now, "day": day, "score": score}
        if isinstance(response, dict) and score == 0:  # T-619: keep WHY a probe failed (it was invisible before)
            row["detail"] = str(response.get("detail") or response.get("error") or response.get("status") or "empty answer")[:160]
        state.setdefault("calls", []).append(row)
        return {"probe": {"provider": provider, "model": model, "score": score, "text": str(text)}, "diff": diff, "skipped": skipped}
    return {"probe": None, "reason": "no_due_model", "diff": diff, "skipped": skipped}


def translate_probe(store, state, entries, caller, now, settings=None, providers=None, keys=None, cap_limit=None):
    """T-783: one translation probe per run, only when the instruct probe had nothing due. Same free-only rule, spacing per provider,
    provider stops and daily cap as probe(). Picks the working text model/language pair tested longest ago (never tested first), so the
    languages rotate and the cap holds. Stores lang_scores (0 to 4 per language) on the model's record."""
    caller = caller or (lambda provider, model, prompt: {"ok": False, "error": "other"})
    by_model = _ProviderEntries(entries)
    paid_ids = set(state.setdefault("paid", []))
    spacing_s = _num(setting(settings, "spacing_min", 2), 2) * 60
    cap = min(MAX_DAILY_CALLS, max(0, int(_num(setting(settings, "daily_quota", 1000), 1000) * _num(setting(settings, "quota_share", 0.10), 0.10))))
    if cap_limit is not None:
        cap = min(cap, max(0, int(cap_limit)))
    day = _day(now)
    day_calls = sum(1 for c in state.get("calls", []) if c.get("day") == day)
    stops = state.setdefault("provider_stops", {})
    pairs = []
    for record in store.values():
        if not isinstance(record, dict) or record.get("state") != "working" or record.get("permanent") or record.get("non_text"):
            continue
        if record.get("kinds") and "chat" not in record["kinds"]:
            continue
        hint = 0 if "translation" in (record.get("kind_hints") or []) else 1
        for lang in mt.LANGS:
            pairs.append(((_num((record.get("lang_ts") or {}).get(lang), 0), hint, record["provider"], record["model"], lang), record, lang))
    pairs.sort(key=lambda x: x[0])
    for _key, record, lang in pairs:
        provider, model = record["provider"], record["model"]
        entry = by_model.get((provider, model))
        if entry is None or not is_free(provider, model, entry, paid_ids)[0] or not key_status(provider, entry, providers, keys)["ok"]:
            continue
        stop = stops.get(provider)
        if stop and _num(stop.get("until"), 0) > now:
            continue
        count, last = _call_state(state, provider, now)
        if (last is not None and now - last < spacing_s) or count >= cap or day_calls >= cap:
            continue
        try:
            response = caller(provider, model, mt.build_prompt(lang))
        except Exception as exc:
            response = {"ok": False, "error": type(exc).__name__}
        status = (response.get("status") or response.get("http")) if isinstance(response, dict) else None
        row = {"provider": provider, "model": model, "ts": now, "day": day, "probe": "translation", "lang": lang}
        if status in (402, 429):
            row["status"] = status
            state.setdefault("calls", []).append(row)
            if status == 402 and mh.key_of(provider, model) not in state["paid"]:
                state["paid"].append(mh.key_of(provider, model))
            if status == 429:
                stops[provider] = {"reason": "quota_429", "until": mh.next_reset(provider, now)}
            return {"probe": {"provider": provider, "model": model, "lang": lang, "status": status}, "diff": {}, "skipped": []}
        text = (response.get("text") or response.get("content") or "") if isinstance(response, dict) else response
        score = mt.lang_score(lang, text) if text else 0
        row["score"] = score
        state.setdefault("calls", []).append(row)
        record.setdefault("lang_scores", {})[lang] = score
        record.setdefault("lang_ts", {})[lang] = now
        return {"probe": {"provider": provider, "model": model, "lang": lang, "score": score, "kind": "translation"}, "diff": {}, "skipped": []}
    return {"probe": None, "reason": "no_due_translation", "diff": {}, "skipped": []}


def http_caller(entries, timeout=20, providers=None, keys=None):
    by_model = _ProviderEntries(entries)

    def call(provider, model, prompt):
        entry = by_model.get((provider, model)) or {}
        base = entry.get("base_url")
        if not base:
            return {"ok": False, "error": "other", "detail": "no base_url for provider %s" % provider}
        info = key_status(provider, entry, providers, keys)
        if not info["ok"]:
            return {"ok": False, "error": "auth_401_403", "detail": "needs key: %s" % info["key_env"]}
        headers = {"Content-Type": "application/json", "User-Agent": mh.USER_AGENT}
        key = mh.router_key_value(provider, providers, keys)
        if key and not info["keyless"]:
            headers["Authorization"] = "Bearer " + key
        payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 600 if str(prompt).startswith("Translate") else 64, "temperature": 0}).encode()
        req = urllib.request.Request(str(base).rstrip("/") + "/chat/completions", data=payload, headers=headers, method="POST")
        started = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                body = json.loads(response.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            return {"status": exc.code}
        except Exception as exc:
            return {"ok": False, "error": "other", "detail": type(exc).__name__}
        text = ""
        choices = body.get("choices") or []
        if choices:
            first = choices[0] or {}
            text = (first.get("message") or {}).get("content") or first.get("text") or ""
        return {"ok": True, "text": text, "latency_ms": round((time.monotonic() - started) * 1000, 1)}

    return call


def decision_line(paths, decision):
    path = paths["decision"]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(decision, ensure_ascii=False, sort_keys=True) + "\n")


def run_once(lab=None, paths=None, settings=None, catalog=None, caller=None, now=None,
             providers=None, keys=None, standalone=False, cap_limit=None):
    """standalone=True (the loop command): no route table and no "workers busy" gate; only the free-only filter, the daily cap, the
    spacing per provider and the provider stops of probe() decide."""
    paths = _paths(lab, paths)
    now = time.time() if now is None else float(now)
    store, store_base = mh.load_tracked(paths["health"])
    state = load_state(paths["state"])
    state["last_run"] = now
    entries = catalog_entries(catalog if catalog is not None else paths["catalog"])
    route = {}
    if standalone:
        result = probe(store, state, entries, caller, now=now, settings=settings, lab=None, paths=paths,
                       providers=providers, keys=keys, cap_limit=cap_limit)
        result["route_source"] = "standalone"
    elif mr and lab:
        route = mr.current_route(lab, "keeper", None, now=now, health_path=paths["health"], require_cli=False)
        if str(route.get("status") or "") in ("parked", "held"):
            result = {"probe": None, "reason": "route_%s" % route["status"], "route_source": route.get("source"),
                      "route_reason": route.get("reason"), "diff": {}}
        elif str(route.get("status") or "") == "unrouted" and not (route.get("provider") or route.get("free_names")):
            # T-619: the route is paid ONLY because no free model is healthy. Probing is the only way the table can
            # ever recover, so probe the whole free catalog; no busy gate (a probe is one small free call, Cod runs paid).
            result = probe(store, state, entries, caller, now=now, settings=settings, lab=None, paths=paths)
            result["route_source"] = route.get("source")
            result["route_reason"] = route.get("reason")
        elif str(route.get("mode") or "") != "free" and str(route.get("route_tier") or "") != "free":
            result = {"probe": None, "reason": "route_not_free", "route_source": route.get("source"),
                      "route_reason": route.get("reason"), "diff": {}}
        else:
            provider = str(route.get("provider") or "")
            model = str(route.get("model") or "")
            names = set(route.get("free_names") or [])
            if provider and model:
                entries = [row for row in entries if row["provider"] == provider and row["model"] == model]
            elif names:
                entries = [row for row in entries if row["provider"] in names]
            else:
                entries = []
            result = probe(store, state, entries, caller, now=now, settings=settings, lab=lab, paths=paths,
                           providers=providers, keys=keys)
            result["route_source"] = route.get("source")
            result["route_reason"] = route.get("reason")
    else:
        result = probe(store, state, entries, caller, now=now, settings=settings, lab=lab, paths=paths,
                       providers=providers, keys=keys)
    if result.get("probe") is None and result.get("reason") == "no_due_model":
        result = dict(translate_probe(store, state, entries, caller, now, settings=settings, providers=providers, keys=keys,
                                      cap_limit=cap_limit), route_source=result.get("route_source"), route_reason=result.get("route_reason"))
        if result.get("probe") is None:
            result["reason"] = "no_due_model"
    mh.save_merge(paths["health"], store, store_base)   # T-health: another writer's records on disk are kept
    save_state(paths["state"], state)
    picked = result.get("probe") or {}
    calls_today = sum(1 for c in state.get("calls", []) if c.get("day") == _day(now))
    decision_line(paths, {"ts": now, "event": "model_keeper_decision",
                          "decision": "probe" if picked else "skip",
                          "reason": result.get("reason") or ("status %s" % picked["status"] if picked.get("status") else "probed"),
                          "provider": picked.get("provider", ""), "model": picked.get("model", ""),
                          "calls_today": calls_today, "cap": MAX_DAILY_CALLS, "mode": "loop" if standalone else "once"})
    return result


# ---- KEEPER-1: the keeper runs by itself (loop), free models only, independent of the pipeline -------------------------------------
LOOP_DEFAULT_MIN = 10
# The keeper runs in every router mode (auto, plan, free, safe, paid): it only ever calls free models, so the mode does not matter to it.
STOP_NAME = "KEEPER-STOP"


def _lab_dir(lab):
    return os.path.abspath(lab)


def stop_path(lab):
    return os.path.join(_lab_dir(lab), STOP_NAME)


def lock_path(lab):
    return os.path.join(_lab_dir(lab), "logs", "model-keeper.lock")


def beat_path(lab):
    return os.path.join(_lab_dir(lab), "logs", "model-keeper-loop.json")


def settings_path(lab):
    return os.path.join(_lab_dir(lab), "config", "kit-settings.json")


def read_keeper_settings(lab):
    """{"enabled", "interval_min", "script"} from Claude/config/kit-settings.json -> model_keeper; ON by default (KEEPER-4):
    a missing block or value means on; only an explicit false turns it off."""
    out = {"enabled": True, "interval_min": LOOP_DEFAULT_MIN, "script": ""}
    try:
        with open(settings_path(lab), encoding="utf-8-sig") as handle:
            block = (json.load(handle) or {}).get("model_keeper")
    except (OSError, ValueError, AttributeError):
        block = None
    if isinstance(block, dict):
        out["enabled"] = block.get("enabled") is not False
        try:
            out["interval_min"] = min(60, max(1, int(block.get("interval_min", LOOP_DEFAULT_MIN))))
        except (TypeError, ValueError):
            pass
        out["script"] = str(block.get("script") or "")
    return out


def set_enabled(lab, on):
    """The Models page switch: writes model_keeper.enabled and creates (off) or removes (on) Claude/KEEPER-STOP. Nothing else changes."""
    path = settings_path(lab)
    try:
        with open(path, encoding="utf-8-sig") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    block = data.get("model_keeper") if isinstance(data.get("model_keeper"), dict) else {}
    block.setdefault("description", "Model keeper (KEEPER-1): a separate process that probes free models only, every interval_min minutes, with no pipeline. "
                                    "enabled = true starts it at session start (ensure-keeper.ps1); the Models page switch writes it. script = full path of tools/model_keeper.py.")
    block.setdefault("interval_min", LOOP_DEFAULT_MIN)
    block.setdefault("script", "")
    block["enabled"] = bool(on)
    data["model_keeper"] = block
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    os.replace(tmp, path)
    stop = stop_path(lab)
    if on:
        try:
            os.remove(stop)
        except OSError:
            pass
    else:
        os.makedirs(os.path.dirname(stop), exist_ok=True)
        with open(stop, "w", encoding="utf-8") as handle:
            handle.write("Created by the Models page switch (Keeper off). Delete it, or switch Keeper on, to let the keeper run.\n")
    return {"enabled": bool(on), "stopped": os.path.isfile(stop)}


def router_dir():
    return os.environ.get("DREAM_ROUTER_DIR") or os.path.join(os.path.expanduser("~"), ".dream-router")


def router_mode(directory=None):
    """The router mode, read by model_route (the one tool that reads the mode files); "auto" when unknown."""
    return mr.router_mode(directory or router_dir()) if mr and hasattr(mr, "router_mode") else "auto"


def prune_router_files(directory=None, now=None):
    """Drop the entries of lockout.json and pauses.json whose time has passed. {"lockout": n, "pauses": n} removed."""
    directory = directory or router_dir()
    now = time.time() if now is None else float(now)
    removed = {}
    for name in ("lockout", "pauses"):
        path = os.path.join(directory, name + ".json")
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        keep = {k: v for k, v in data.items() if not (isinstance(v, (int, float)) and not isinstance(v, bool) and v <= now)}
        removed[name] = len(data) - len(keep)
        if removed[name]:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(keep, handle)
            os.replace(tmp, path)
    return removed


def pid_alive(pid):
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


def acquire_lock(lab, pid=None):
    """One keeper process per project: an exclusive lock file holding the pid. A lock whose process is dead is replaced. -> True when taken."""
    path = lock_path(lab)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pid = os.getpid() if pid is None else pid
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(str(pid))
            return True
        except FileExistsError:
            try:
                other = int(open(path, encoding="utf-8").read().strip() or 0)
            except (OSError, ValueError):
                other = 0
            if other and other != pid and pid_alive(other):
                return False
            try:
                os.remove(path)
            except OSError:
                return False
    return False


def release_lock(lab, pid=None):
    path = lock_path(lab)
    try:
        if int(open(path, encoding="utf-8").read().strip() or 0) == (os.getpid() if pid is None else pid):
            os.remove(path)
    except (OSError, ValueError):
        pass


def write_beat(lab, interval_min, next_ts, now):
    path = beat_path(lab)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"pid": os.getpid(), "ts": now, "interval_min": interval_min, "next_run": next_ts}, handle)
    except OSError:
        pass


def loop_running(lab, now=None):
    """True when a keeper loop of this project is alive: the lock holds a live pid and the heartbeat is not older than two intervals."""
    now = time.time() if now is None else float(now)
    try:
        pid = int(open(lock_path(lab), encoding="utf-8").read().strip() or 0)
    except (OSError, ValueError):
        return False
    if not pid_alive(pid):
        return False
    try:
        beat = json.load(open(beat_path(lab), encoding="utf-8"))
        return now - float(beat.get("ts", 0)) <= 2 * 60 * max(1, int(beat.get("interval_min") or LOOP_DEFAULT_MIN)) + 60
    except (OSError, ValueError, TypeError):
        return False


# ---- KEEPER-5: free-model discovery. Reads provider model LISTS (never a model call), registers new free text models as untested ----
DISCOVERY_EVERY_S = 24 * 3600
DISCOVERY_RETRY_S = 3600
MAX_REGISTER_PER_PROVIDER = 200


def _listing_row(item):
    """{"price": "free"|None, "paid": bool} from one listing item, the same rule as model_sweep.fetch_models."""
    pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
    keys = [k for k in ("prompt", "completion") if k in pricing]
    zeros = ("0", "0.0", "0.00", "0.000000")
    zero = bool(keys) and all(str(pricing[k]).strip() in zeros for k in keys)
    nonzero = any(str(pricing[k]).strip() not in zeros for k in keys)
    return {"price": "free" if zero else None, "paid": bool(item.get("isFree") is False and (nonzero or not keys)) or nonzero}


def listing_is_text(item):
    """True only when the listing itself says the model answers with text and nothing else: architecture.output_modalities == ["text"]
    (or the older architecture.modality "...->text"). No such field: not text-proven, so False (never guessed from the name)."""
    arch = item.get("architecture") if isinstance(item, dict) and isinstance(item.get("architecture"), dict) else {}
    out = arch.get("output_modalities")
    if isinstance(out, list) and out:
        return [str(x).lower() for x in out] == ["text"]
    modality = arch.get("modality")
    if isinstance(modality, str) and "->" in modality:
        return modality.split("->")[-1].strip().lower() == "text"
    return False


def _signals_conflict(item, row):
    """True when the listing's own signals disagree: a price of zero with isFree false, or isFree true with a price above zero."""
    is_free_flag = item.get("isFree")
    pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
    nonzero = any(str(pricing[k]).strip() not in ("0", "0.0", "0.00", "0.000000") for k in ("prompt", "completion") if k in pricing)
    return (row["price"] == "free" and is_free_flag is False) or (is_free_flag is True and nonzero)


def _catalog_says_free(model, entry):
    """The :free suffix or a free_patterns rule of the catalog: the one signal that settles a conflict."""
    return str(model).lower().endswith(":free") or mc._matches(entry if isinstance(entry, dict) else {}, "free_patterns", str(model))


def discover_provider(provider, entry, items, store, now, meta_out=None):
    """Register the free models of one listing as untested (T-783: also the non-text ones, with their kinds; only chat models are ever probed
    or routed). Returns (listed, free_text, registered). Doubt about the price means not registered. meta_out collects the raw metadata."""
    listed = free_text = registered = 0
    for item in items or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        listed += 1
        model = str(item["id"])
        row = _listing_row(item)
        if row["paid"] or mc.price_class(provider, model, entry, row)[0] != "free":
            continue
        if _signals_conflict(item, row) and not _catalog_says_free(model, entry):
            continue   # KEEPER-6: price zero but isFree false (or the other way round): the listing contradicts itself, so not registered
        meta = dict(entry, price="free") if row["price"] == "free" else entry
        if not is_free(provider, model, meta)[0]:
            continue
        lmeta = mk_kinds.listing_meta(item)
        kinds = mk_kinds.classify(model, lmeta)
        text_only = listing_is_text(item)
        if text_only:
            free_text += 1
        key = mh.key_of(provider, model)
        if meta_out is not None:
            meta_out[key] = dict(lmeta, kinds=kinds["kinds"], hints=kinds["hints"])
        if key in store:   # already known: only its kinds are refreshed
            store[key]["kinds"], store[key]["kind_hints"] = kinds["kinds"], kinds["hints"]
            continue
        if registered >= MAX_REGISTER_PER_PROVIDER:
            continue
        record = mh.ensure(store, provider, model)
        record["kinds"], record["kind_hints"] = kinds["kinds"], kinds["hints"]
        record["non_text"] = not text_only
        record["discovered"] = True
        record["discovered_at"] = now
        registered += 1
    return listed, free_text, registered


def _save_meta(path, fresh, now):
    """data/model-listing-meta.json: the raw listing metadata per model (kept between runs; a provider not read today keeps its old rows)."""
    try:
        with open(path, encoding="utf-8") as handle:
            old = (json.load(handle) or {}).get("models") or {}
    except (OSError, ValueError, AttributeError):
        old = {}
    old.update(fresh)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"generated": now, "models": old}, handle, indent=1, sort_keys=True)


def discover(lab, paths=None, entries=None, providers=None, keys=None, now=None, list_fn=None, startup=False, log=None):
    """Once a day per usable provider (no key needed, or a key that is present), and at start when no model works. A provider whose key
    was added since is read on the next round (it has no entry yet). Only the list is read; no model is called, so the cap is untouched."""
    now = time.time() if now is None else float(now)
    paths = _paths(lab, paths)
    entries = entries if entries is not None else catalog_entries(paths["catalog"])
    state = load_state(paths["state"])
    done = state.setdefault("discovery", {})
    store, store_base = mh.load_tracked(paths["health"])
    nothing_works = not any(r.get("state") == "working" for r in store.values() if isinstance(r, dict))
    by_provider = {}
    for row in entries:
        by_provider.setdefault(row["provider"], row["entry"])
    out = {}
    meta_all = {}
    for provider, entry in by_provider.items():
        if provider.lower() in PAID_PROVIDERS or not (entry.get("base_url") or entry.get("models_url")):
            continue
        if not key_status(provider, entry, providers, keys)["ok"]:
            continue
        seen = done.get(provider)
        due_at = _num((seen or {}).get("retry_at"), 0) or (_num((seen or {}).get("last"), 0) + DISCOVERY_EVERY_S)
        if seen is not None and now < due_at and not (startup and nothing_works and not seen.get("registered")):
            continue
        try:
            if list_fn is not None:
                items = list_fn(provider, entry)
            else:
                import model_sweep as ms   # imported here: model_sweep imports this module
                items = ms.raw_listing(entry)
        except Exception as exc:   # a list that fails (403, offline) is tried again in an hour
            done[provider] = {"last": now, "retry_at": now + DISCOVERY_RETRY_S, "error": type(exc).__name__, "listed": 0, "free_text": 0, "registered": 0}
            if log:
                log("keeper: model list of %s not read (%s)" % (provider, type(exc).__name__))
            continue
        listed, free_text, registered = discover_provider(provider, entry, items if isinstance(items, list) else [], store, now, meta_all)
        done[provider] = {"last": now, "listed": listed, "free_text": free_text, "registered": registered}
        out[provider] = done[provider]
        if log:
            log("keeper: %s lists %d models, %d free text, %d new" % (provider, listed, free_text, registered))
    if out:
        mh.save_merge(paths["health"], store, store_base)
        _save_meta(paths["meta"], meta_all, now)
    save_state(paths["state"], state)
    return out


def discovery_view(lab, now=None):
    """The status line of the Models page: how many discovered free models were checked and how many work."""
    paths = _paths(lab)
    store = mh.load(paths["health"])
    found = [r for r in store.values() if isinstance(r, dict) and r.get("discovered") and not r.get("non_text")]   # non-text models are never probed: they are not part of "X of Y checked"
    checked = sum(1 for r in found if int(r.get("tests_count") or 0) > 0)
    working = sum(1 for r in found if r.get("state") == "working")
    state = load_state(paths["state"])
    read_any = bool(state.get("discovery"))
    add_key = True
    try:
        providers, keys = mh.router_table(), mh.router_keys()
        for row in catalog_entries(paths["catalog"]):
            info = key_status(row["provider"], row["entry"], providers, keys)
            if info["ok"] and not info["keyless"] and row["provider"].lower() not in PAID_PROVIDERS:
                add_key = False
                break
    except Exception:
        pass
    if not read_any:
        text = "Discovering free models: waiting for the first list"
    else:
        text = "Discovering free models: %d of %d checked, %d working" % (checked, len(found), working)
    if add_key:
        text += ". Add a provider key to find more"
    return {"text": text, "checked": checked, "total": len(found), "working": working, "add_key": add_key}


def loop(lab, interval_min=None, max_cycles=None, cap=None, caller=None, sleep=time.sleep, clock=time.time,
         router=None, log=print, slice_s=5.0, paths=None, list_fn=None):
    """The keeper by itself. Every interval_min minutes one run_once(standalone): nothing else (no package, no pipeline, no work).
    Returns an exit code: 0 stopped, 3 another keeper of this project is running. The router mode never stops it: only free models are called."""
    lab = _lab_dir(lab)
    cfg = read_keeper_settings(lab)
    minutes = cfg["interval_min"] if interval_min is None else min(60, max(1, interval_min))
    if os.path.isfile(stop_path(lab)):
        log("keeper: %s is present, not starting" % STOP_NAME)
        return 0
    if not acquire_lock(lab):
        log("keeper: already running for this project")
        return 3
    try:
        log("keeper: expired entries removed from the router files: %s" % json.dumps(prune_router_files(router, clock())))
        cycles = 0
        while True:
            if os.path.isfile(stop_path(lab)):
                log("keeper: %s found, stopping" % STOP_NAME)
                return 0
            now = clock()
            settings = dict(DEFAULT_SETTINGS)
            providers = keys = None
            try:
                providers, keys = mh.router_table(), mh.router_keys()
            except Exception:
                pass
            entries = catalog_entries(_paths(lab, paths)["catalog"])
            try:   # KEEPER-5: new free text models from the provider lists (once a day, at start if nothing works, when a key is new)
                discover(lab, paths, entries, providers, keys, now, list_fn=list_fn, startup=(cycles == 0), log=log)
            except Exception as exc:
                log("keeper: model discovery failed (%s)" % type(exc).__name__)
            try:
                run_once(lab=lab, paths=paths, settings=settings, catalog=entries,
                         caller=caller or http_caller(entries, providers=providers, keys=keys),
                         now=now, providers=providers, keys=keys, standalone=True, cap_limit=cap)
            except Exception as exc:   # one bad cycle never ends the keeper
                log("keeper: cycle failed (%s)" % type(exc).__name__)
            cycles += 1
            if max_cycles is not None and cycles >= max_cycles:
                return 0
            due = now + minutes * 60
            write_beat(lab, minutes, due, clock())
            while clock() < due:
                if os.path.isfile(stop_path(lab)):
                    break
                sleep(min(slice_s, max(0.0, due - clock())))   # no write here: once per cycle is enough (loop_running allows two)
    finally:
        release_lock(lab)


def view(lab, now=None):
    """What the Models page shows: switch, running, last and next run, calls today. Reads files only; never probes, never a key."""
    now = time.time() if now is None else float(now)
    cfg = read_keeper_settings(lab)
    state = load_state(_paths(lab)["state"])
    last = _num(state.get("last_run"), 0)
    calls = sum(1 for c in state.get("calls", []) if c.get("day") == _day(now))
    running = loop_running(lab, now)
    stopped = os.path.isfile(stop_path(lab))
    nxt = None
    try:
        nxt = float(json.load(open(beat_path(lab), encoding="utf-8")).get("next_run")) if running else None
    except (OSError, ValueError, TypeError):
        nxt = None
    fmt = lambda t: time.strftime("%Y-%m-%d %H:%M", time.localtime(t)) if t else "never"
    text = "Keeper %s: last run %s, next %s, calls today %d of %d" % (
        "running" if running else ("off" if (stopped or not cfg["enabled"]) else "on, not running yet"), fmt(last), fmt(nxt) if nxt else "-", calls, MAX_DAILY_CALLS)
    return {"enabled": cfg["enabled"] and not stopped, "stopped": stopped, "running": running, "last_run": last or None, "next_run": nxt,
            "calls_today": calls, "cap": MAX_DAILY_CALLS, "interval_min": cfg["interval_min"], "router_mode": router_mode(), "text": text,
            "discovery": discovery_view(lab, now)}


def status(lab=None, paths=None, settings=None, now=None):
    """One plain line for the Models and Architecture pages; reads files only, never probes."""
    paths = _paths(lab, paths)
    now = time.time() if now is None else float(now)
    state = load_state(paths["state"])
    last = _num(state.get("last_run"), 0)
    interval = max(1, _num(setting(settings, "interval_min", 10), 10))
    calls = sum(1 for c in state.get("calls", []) if c.get("day") == _day(now))
    fmt = lambda t: time.strftime("%H:%M", time.localtime(t)) if t else "never"
    nxt = last + interval * 60 if last else now
    return {"text": "keeper: last run %s, next %s, calls today %d/%d" %
            (fmt(last), fmt(nxt), calls, MAX_DAILY_CALLS),
            "last_run": last or None, "next_run": nxt, "calls_today": calls, "cap": MAX_DAILY_CALLS}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("-h", "--help"):
        print("usage: python tools/model_keeper.py [once] [--lab DIR] [--catalog FILE] [--health FILE] [--state FILE]")
        return 0
    lab = None
    if "--lab" in argv:
        lab = argv[argv.index("--lab") + 1]
    if argv and argv[0] == "loop":
        if not lab:
            print("usage: python tools/model_keeper.py loop --lab <Claude folder> [--cap N] [--interval-min N] [--max-cycles N]")
            return 1

        def num(flag):
            return int(argv[argv.index(flag) + 1]) if flag in argv else None
        return loop(lab, interval_min=num("--interval-min"), max_cycles=num("--max-cycles"), cap=num("--cap"))
    paths = {}
    for flag, key in (("--catalog", "catalog"), ("--health", "health"), ("--state", "state")):
        if flag in argv:
            paths[key] = argv[argv.index(flag) + 1]
    settings = DEFAULT_SETTINGS
    if lab:
        try:
            import kit_config
            settings, _ = kit_config.load(os.path.dirname(lab))
        except Exception:
            pass
    entries = catalog_entries(paths.get("catalog") or _paths(lab)["catalog"])
    providers = mh.router_table()
    keys = mh.router_keys()
    result = run_once(lab=lab, paths=paths, settings=settings, catalog=entries,
                      caller=http_caller(entries, providers=providers, keys=keys),
                      providers=providers, keys=keys)
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
