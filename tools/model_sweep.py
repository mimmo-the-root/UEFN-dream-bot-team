#!/usr/bin/env python3
"""Model sweep (T-620): tests the long tail of FREE models of one provider in small parallel batches.

The keeper (T-217) probes one default model per provider, so hundreds of listed models stay "untested" forever.
This sweep lists the provider's models (GET <base_url>/models), keeps only the ones that are free, and probes the
untested ones first with the same three-level mini task as the keeper plus a tiny tool-call check. Results go into the
same T-216 health table (data/model-health.json) so the router can pick a model that is really healthy.

Safety: free models only (a paid or unknown-price id is never called); no key is printed or stored; a 429 stops the
run (circuit breaker); every run is bounded by --max probes. Stdlib only. Usage:
    python model_sweep.py <provider|all> --lab <lab> [--workers 8] [--max 40] [--dry-run] [--all]
--all tests every listed model (free or paid): the only rule is works / does not work.
"""
import concurrent.futures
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
import model_keeper as mk  # noqa: E402

DEFAULT_PROVIDER = "kilo"
DEFAULT_WORKERS = 8
DEFAULT_MAX = 40
TOOL_PROMPT = "Use the add tool to add 2 and 3."
TOOLS = [{"type": "function", "function": {
    "name": "add", "description": "Add two integers",
    "parameters": {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                   "required": ["a", "b"]}}}]


def _entry_for(provider, catalog_path=None):
    for row in mk.catalog_entries(catalog_path or mk._paths(None)["catalog"]):
        if row["provider"] == provider:
            return dict(row["entry"])
    return {}


def _key_env(entry):
    key_env = entry.get("key_env")
    if not key_env and isinstance(entry.get("auth"), dict):
        key_env = entry["auth"].get("key_env")
    return key_env


def _account_and_token(entry):
    """(account id, token). A Cloudflare key is ACCOUNT_ID:TOKEN, as in the router; a plain token has no account here (empty)."""
    key = mh.read_key(str(_key_env(entry) or "")) if _key_env(entry) else ""
    acct, sep, tok = key.partition(":")
    return (acct.strip(), tok.strip()) if sep else ("", key.strip())


def _needs_account(entry):
    return "{account}" in str(entry.get("base_url") or "") or "{account}" in str(entry.get("models_url") or "")


def _fill(url, entry):
    """Replace {account} like the router does (the account part of ACCOUNT_ID:TOKEN)."""
    return str(url).replace("{account}", _account_and_token(entry)[0]) if "{account}" in str(url) else str(url)


def _headers(entry):
    headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": mh.USER_AGENT}
    if _key_env(entry):
        key = _account_and_token(entry)[1] if _needs_account(entry) else mh.read_key(str(_key_env(entry)))  # env var first, then ~/.dream-router/keys.env
        if key:
            headers["Authorization"] = "Bearer " + key
    return headers


def _has_key(entry):
    """False only when the provider needs a key and none is stored (env or ~/.dream-router/keys.env)."""
    auth = entry.get("auth") if isinstance(entry.get("auth"), dict) else {}
    if str(auth.get("type") or "").lower() in ("keyless", "none", ""):
        return True
    key_env = entry.get("key_env") or auth.get("key_env")
    return True if not key_env else bool(mh.read_key(str(key_env)))


def raw_listing(entry, timeout=20):
    """The provider's own model list. Most providers answer GET <base_url>/models ({data: [{id}]}); Cloudflare answers 405 there, so its
    catalog entry has a models_url (accounts/{account}/ai/models/search) and the names are under result (T-713)."""
    base = str(entry.get("base_url") or "").rstrip("/")
    own = str(entry.get("models_url") or "")
    if not base and not own:
        return []
    url = _fill(own, entry) if own else base + "/models"
    req = urllib.request.Request(url, headers=_headers(entry), method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8", errors="replace"))
    if not isinstance(body, dict):
        return body or []
    if own:
        items = body.get("result") or body.get("models") or body.get("data") or []
        return [dict(i, id=i["name"]) if isinstance(i, dict) and i.get("name") else i for i in items]  # the model name is the id, as in the router
    return body.get("data") or []


def fetch_models(entry, timeout=20):
    """List of {id, price}. price is "free" only when the listing says every price is zero."""
    items = raw_listing(entry, timeout)
    rows = []
    for item in items or []:
        if isinstance(item, str):
            rows.append({"id": item, "price": None})
            continue
        if not isinstance(item, dict) or not item.get("id"):
            continue
        pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
        keys = [k for k in ("prompt", "completion") if k in pricing]
        zero = bool(keys) and all(str(pricing[k]).strip() in ("0", "0.0", "0.00", "0.000000") for k in keys)
        nonzero = any(str(pricing[k]).strip() not in ("0", "0.0", "0.00", "0.000000") for k in keys)
        rows.append({"id": str(item["id"]), "price": "free" if zero else None,
                     "paid": bool(item.get("isFree") is False and (nonzero or not keys)) or nonzero})
    return rows


def free_models(provider, listing, entry, paid_ids=None):
    """Keep only ids that the free rules accept. Returns (free_ids, skipped_count)."""
    out = []
    seen = set()
    for row in listing:
        model = row["id"]
        if model in seen:
            continue
        seen.add(model)
        meta = dict(entry)
        if row.get("price"):
            meta["price"] = row["price"]
        allowed, _ = mk.is_free(provider, model, meta, paid_ids or ())
        if allowed and mc.price_class(provider, model, entry, row)[0] != "paid":
            out.append(model)
    return out, len(seen) - len(out)


def explicit_paid(listing, entry):
    """Ids the listing or the catalog explicitly call paid. Worked out now, never stored (KEEPER-4): the old
    record["paid"] flag was sticky and is ignored. Unknown price is not paid, it is unknown, and the keeper does not call it."""
    return {row["id"] for row in listing if mc.price_class(None, row["id"], entry, row)[0] == "paid"}


def pick(store, provider, ids, now, limit):
    """Untested first, then failing ones whose retest time has passed (oldest first). Never a permanent one."""
    untested, retest = [], []
    for model in ids:
        rec = store.get(mh.key_of(provider, model))
        if rec is None or rec.get("state", "untested") == "untested":
            untested.append(model)
        elif rec.get("permanent"):
            continue
        else:
            nxt = rec.get("next_test")
            if nxt is None or nxt <= now:
                retest.append((nxt or 0, model))
    retest.sort()
    return (untested + [m for _, m in retest])[:max(0, int(limit))]


def tool_call_check(entry, model, timeout=20):
    """True when the model answers the tiny prompt with a tool call."""
    base = _fill(str(entry.get("base_url") or "").rstrip("/"), entry)
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": TOOL_PROMPT}], "tools": TOOLS,
                          "tool_choice": "auto", "max_tokens": 64, "temperature": 0}).encode()
    req = urllib.request.Request(base + "/chat/completions", data=payload, headers=_headers(entry), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8", errors="replace"))
    except Exception:
        return False
    choices = body.get("choices") or []
    message = (choices[0] or {}).get("message") if choices else None
    return bool(isinstance(message, dict) and message.get("tool_calls"))


def probe_one(provider, model, caller, tool_caller):
    """-> (outcome for mh.record_result, http status). Mini task first; the tool-call check only when it passed."""
    try:
        response = caller(provider, model, mk.MINI_TASK)
    except Exception as exc:  # a probe must never break the sweep
        response = {"ok": False, "error": "other", "detail": type(exc).__name__}
    if not isinstance(response, dict):
        response = {"ok": True, "text": str(response)}
    status = response.get("status")
    text = response.get("text") or response.get("content") or ""
    if not text:
        return {"ok": False, "error": status or response.get("error") or "other"}, status
    score = mk.score_answer(text)
    outcome = {"ok": score == 3, "latency_ms": response.get("latency_ms"), "context_ok": score >= 2}
    if score == 3:
        try:
            outcome["tool_call_ok"] = bool(tool_caller(provider, model))
        except Exception:
            outcome["tool_call_ok"] = False
    else:
        outcome["error"] = "other"
        outcome["tool_call_ok"] = False
    return outcome, status


def run_sweep(lab, provider=DEFAULT_PROVIDER, workers=DEFAULT_WORKERS, limit=DEFAULT_MAX, now=None,
              list_fn=None, caller=None, tool_caller=None, paths=None, entry=None, dry_run=False,
              all_models=False, deadline=None):
    now = time.time() if now is None else now
    paths = mk._paths(lab, paths)
    entry = entry if entry is not None else _entry_for(provider, paths.get("catalog"))
    summary = {"provider": provider, "listed": 0, "free": 0, "picked": 0, "probed": 0, "working": 0, "failing": 0,
               "stopped": "", "dry_run": bool(dry_run), "ts": now}
    if not _has_key(entry):
        summary["stopped"] = "no_key"
        _log(lab, summary)
        return summary
    try:
        listing = (list_fn or (lambda e: fetch_models(e)))(entry)
    except Exception as exc:
        code = getattr(exc, "code", "")
        summary["stopped"] = "list_failed:%s%s" % (type(exc).__name__, (" " + str(code)) if code else "")
        # no model listing for this provider: still test the models the catalog names for it
        listing = [{"id": str(m), "price": None} for m in (entry.get("models") or [])]
        if not listing:
            _log(lab, summary)
            return summary
    summary["listed"] = len(listing)
    store, store_base = mh.load_tracked(paths["health"])
    state = mk.load_state(paths["state"])
    free_ids, _ = free_models(provider, listing, entry, set(state.get("paid") or []))
    if not summary["stopped"] and mh.relist(store, provider, [row["id"] for row in listing], now) and not dry_run:
        mh.save_merge(paths["health"], store, store_base)   # models listed again after 404/410 come back
    paid_ids = explicit_paid(listing, entry)   # price above zero, isFree false or a paid pattern: registered as paid, never probed
    if all_models:  # every other model is probed: it works or it does not
        ids = [m for m in dict.fromkeys(row["id"] for row in listing) if m not in paid_ids]
    else:
        ids = free_ids
    summary["free"] = len(ids)
    summary["paid"] = len([m for m in dict.fromkeys(row["id"] for row in listing) if m in paid_ids])
    if not dry_run:   # every listed model not probed still has a record: paid ones marked paid, the others untested
        changed = False
        for row in listing:
            model = row["id"]
            if model in ids:
                continue
            rec = store.get(mh.key_of(provider, model))
            if rec is None:
                rec = mh.ensure(store, provider, model)
                changed = True
            if all_models and model in paid_ids and rec.get("paid") is not True:   # only --all marks paid; the free sweep leaves no sticky flag (KEEPER-4)
                rec["paid"] = True
                changed = True
        if changed:
            mh.save_merge(paths["health"], store, store_base)
            store, store_base = mh.load_tracked(paths["health"])
    todo = pick(store, provider, ids, now, limit)
    summary["picked"] = len(todo)
    if dry_run:
        _log(lab, summary)
        return summary
    if not todo:
        _log(lab, summary)
        return summary
    by_model = [{"provider": provider, "model": m, "entry": entry} for m in todo]
    caller = caller or mk.http_caller(by_model)
    tool_caller = tool_caller or (lambda p, m: tool_call_check(entry, m))
    stop = {"flag": False}

    def work(model):
        if stop["flag"] or (deadline is not None and time.monotonic() > deadline):
            return model, None, None
        outcome, status = probe_one(provider, model, caller, tool_caller)
        if status == 429:
            stop["flag"] = True
        return model, outcome, status

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        for model, outcome, status in pool.map(work, todo):
            if outcome is not None:
                results.append((model, outcome, status))
    # probing can take minutes and the keeper writes the same files: re-read right before writing so nothing is lost
    store, store_base = mh.load_tracked(paths["health"])
    state = mk.load_state(paths["state"])
    for model, outcome, status in results:
        if status == 402:  # no credit / paid after all
            ident = mh.key_of(provider, model)
            if ident not in state.setdefault("paid", []):
                state["paid"].append(ident)
        mh.record_result(store, provider, model, outcome, now)
        summary["probed"] += 1
        if outcome.get("ok"):
            summary["working"] += 1
        else:
            summary["failing"] += 1
    if stop["flag"]:
        summary["stopped"] = "quota_429"
    mh.save_merge(paths["health"], store, store_base)
    mk.save_state(paths["state"], state)
    _log(lab, summary)
    return summary


def _log(lab, summary):
    try:
        if not lab:
            return
        folder = os.path.join(lab, "logs")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "model-sweep.jsonl"), "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(summary, sort_keys=True) + "\n")
    except OSError:
        pass


def sweep_all(lab, workers, limit, budget_sec, all_models):
    """Every provider of the catalog in turn, one shared time budget so a guardian cycle is never blocked."""
    deadline = time.monotonic() + budget_sec
    out = []
    seen_providers = set()
    for row in mk.catalog_entries(mk._paths(lab)["catalog"]):
        if row["provider"] in seen_providers:  # the catalog can list a provider twice
            continue
        seen_providers.add(row["provider"])
        if time.monotonic() > deadline:
            out.append({"provider": row["provider"], "stopped": "budget"})
            continue
        try:
            res = run_sweep(lab, provider=row["provider"], workers=workers, limit=limit,
                            entry=dict(row["entry"]), all_models=all_models, deadline=deadline)
        except Exception as exc:  # one provider never stops the others
            res = {"provider": row["provider"], "stopped": "error:" + type(exc).__name__}
        out.append({k: res.get(k) for k in ("provider", "listed", "picked", "probed", "working", "failing", "stopped")})
    print(json.dumps(out, indent=1))
    return 0


def show_listing(provider):
    """Diagnostic: how many models, which are free, and the raw price fields of a few non-free ones."""
    entry = _entry_for(provider)
    items = raw_listing(entry, 30)
    rows = fetch_models(entry)
    ids, _ = free_models(provider, rows, entry)
    print("listed", len(rows), "free", len(ids))
    print("FREE:", ", ".join(ids))
    shown = 0
    for item in items or []:
        if isinstance(item, dict) and item.get("id") not in ids and shown < 6:
            print("NOT-FREE sample:", json.dumps({k: item.get(k) for k in ("id", "pricing", "isFree", "is_free", "free") if k in item}))
            shown += 1
    keys = sorted({k for i in (items or []) if isinstance(i, dict) for k in i})
    print("FIELDS:", keys)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    provider = argv[0] if not argv[0].startswith("--") else DEFAULT_PROVIDER

    def opt(flag, default):
        return argv[argv.index(flag) + 1] if flag in argv else default

    if "--list" in argv:
        return show_listing(provider)
    if provider == "all":
        return sweep_all(opt("--lab", None), int(opt("--workers", DEFAULT_WORKERS)), int(opt("--max", DEFAULT_MAX)),
                         float(opt("--budget-sec", 240)), "--all" in argv)
    result = run_sweep(opt("--lab", None), provider=provider, workers=int(opt("--workers", DEFAULT_WORKERS)),
                       limit=int(opt("--max", DEFAULT_MAX)), dry_run="--dry-run" in argv, all_models="--all" in argv)
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
