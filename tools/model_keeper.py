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
DEFAULT_SETTINGS = {"spacing_min": 2, "daily_quota": 1000, "quota_share": 0.10, "busy_min": 10}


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
    lab = lab or os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Claude"))
    root = os.path.dirname(lab) if os.path.basename(os.path.normpath(lab)).lower() == "claude" else lab
    data = os.path.join(root, "data")
    out = {
        "health": os.path.join(data, "model-health.json"),
        "state": os.path.join(data, "model-keeper.json"),
        "catalog": os.path.join(data, "provider-catalog.json"),
        "activity": os.path.join(lab, "logs", "cod-activity.jsonl"),
        "heartbeat": os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md"),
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
                pairs.append((item["provider"], item.get("model") or item.get("id"), item))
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
    if mc.is_free(provider, model):
        return True, mc.free_reason(provider, model)
    entry = entry if isinstance(entry, dict) else {}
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


def probe(store, state, catalog, caller, now=None, settings=None, lab=None, paths=None):
    now = time.time() if now is None else float(now)
    caller = caller or (lambda provider, model, prompt: {"ok": False, "error": "other"})
    entries = catalog_entries(catalog)
    diff = diff_models(state, entries, now)
    state.setdefault("paid", [])
    skipped = []
    if lab and workers_busy(lab, now, paths=paths, settings=settings):
        return {"probe": None, "reason": "workers_busy", "diff": diff, "skipped": skipped}
    paid_ids = set(state["paid"])
    free = []
    for row in entries:
        allowed, reason = is_free(row["provider"], row["model"], row["entry"], paid_ids)
        if allowed:
            free.append(row)
        else:
            skipped.append({"provider": row["provider"], "model": row["model"], "reason": reason})
    for row in free:
        mh.ensure(store, row["provider"], row["model"])
    spacing_s = _num(setting(settings, "spacing_min", 2), 2) * 60
    cap = max(0, int(_num(setting(settings, "daily_quota", 1000), 1000) * _num(setting(settings, "quota_share", 0.10), 0.10)))
    for record in mh.due(store, now):
        provider, model = record["provider"], record["model"]
        allowed, reason = is_free(provider, model, None, paid_ids)
        if not allowed:
            skipped.append({"provider": provider, "model": model, "reason": reason})
            continue
        count, last = _call_state(state, provider, now)
        if last is not None and now - last < spacing_s:
            skipped.append({"provider": provider, "model": model, "reason": "spaced: provider called less than %s minutes ago" % (spacing_s / 60)})
            continue
        if count >= cap:
            skipped.append({"provider": provider, "model": model, "reason": "quota: daily cap %s reached" % cap})
            continue
        try:
            response = caller(provider, model, MINI_TASK)
        except Exception as exc:
            response = {"ok": False, "error": type(exc).__name__, "detail": str(exc)}
        status = response.get("status") or response.get("http") if isinstance(response, dict) else None
        if status == 402:
            ident = mh.key_of(provider, model)
            if ident not in state["paid"]:
                state["paid"].append(ident)
            mh.record_result(store, provider, model, 402, now)
            state.setdefault("calls", []).append({"provider": provider, "model": model, "ts": now, "day": _day(now), "status": 402})
            return {"probe": {"provider": provider, "model": model, "score": 0, "status": 402}, "diff": diff, "skipped": skipped}
        if isinstance(response, dict):
            text = response.get("text") or response.get("content") or ""
            latency = response.get("latency_ms")
        else:
            text, latency = response, None
        score = score_answer(text)
        outcome = {"ok": score == 3, "latency_ms": latency, "tool_call_ok": score >= 1, "context_ok": score >= 2}
        if isinstance(response, dict) and response.get("ok") is False and not text:
            outcome = {"ok": False, "error": "other", "latency_ms": latency}
        mh.record_result(store, provider, model, outcome, now)
        row = {"provider": provider, "model": model, "ts": now, "day": _day(now), "score": score}
        if isinstance(response, dict) and score == 0:  # T-619: keep WHY a probe failed (it was invisible before)
            row["detail"] = str(response.get("detail") or response.get("error") or response.get("status") or "empty answer")[:160]
        state.setdefault("calls", []).append(row)
        return {"probe": {"provider": provider, "model": model, "score": score, "text": str(text)}, "diff": diff, "skipped": skipped}
    return {"probe": None, "reason": "no_due_model", "diff": diff, "skipped": skipped}


def http_caller(entries, timeout=20):
    by_model = {(row["provider"], row["model"]): row["entry"] for row in entries}

    def call(provider, model, prompt):
        entry = by_model.get((provider, model)) or {}
        base = entry.get("base_url")
        if not base:
            return {"ok": False, "error": "other", "detail": "no base_url for provider %s" % provider}
        headers = {"Content-Type": "application/json"}
        key_env = entry.get("key_env")
        if not key_env and isinstance(entry.get("auth"), dict):
            key_env = entry["auth"].get("key_env")
        if key_env:
            key = mh.read_key(str(key_env))  # env var first, then ~/.dream-router/keys.env
            if key:
                headers["Authorization"] = "Bearer " + key
        payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 64, "temperature": 0}).encode()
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


def run_once(lab=None, paths=None, settings=None, catalog=None, caller=None, now=None):
    paths = _paths(lab, paths)
    store = mh.load(paths["health"])
    state = load_state(paths["state"])
    entries = catalog_entries(catalog if catalog is not None else paths["catalog"])
    route = {}
    if mr and lab:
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
            result = probe(store, state, entries, caller, now=now, settings=settings, lab=lab, paths=paths)
            result["route_source"] = route.get("source")
            result["route_reason"] = route.get("reason")
    else:
        result = probe(store, state, entries, caller, now=now, settings=settings, lab=lab, paths=paths)
    mh.save(paths["health"], store)
    save_state(paths["state"], state)
    return result


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("-h", "--help"):
        print("usage: python tools/model_keeper.py [once] [--lab DIR] [--catalog FILE] [--health FILE] [--state FILE]")
        return 0
    lab = None
    if "--lab" in argv:
        lab = argv[argv.index("--lab") + 1]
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
    result = run_once(lab=lab, paths=paths, settings=settings, catalog=entries, caller=http_caller(entries))
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
