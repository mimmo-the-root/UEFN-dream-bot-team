#!/usr/bin/env python3
"""Merge model-health stores into the single per-machine health store (model_health.health_path()).

Dry-run by default: prints per-provider before/after counts and how many records change state.
--apply writes the merged store and creates *.before-migration-<date> backups. Sources are never deleted.

No key values are read, printed, or written.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import model_health as mh  # noqa: E402

DEFAULT_KIT = os.path.normpath(os.path.join(HERE, "..", "data", "model-health.json"))
DEFAULT_CONSOLE = r"C:\progetti-creativa\root_example_lab\Content\data\model-health.json"


def _dbg(msg):
    if os.environ.get("DREAM_DEBUG") == "1":
        print(_msg("migrate_model_health.migrate_model_health") + str(msg), file=sys.stderr)


def _load_store(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _ts(rec):
    best = 0.0
    for k in ("last_test", "last_checked", "last_success", "last_failure"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and v > best:
            best = float(v)
    return best


def _norm_state(rec):
    state = rec.get("state")
    err = rec.get("error_class") or ""
    if state == "quota_429" or err == "quota_429":
        return "failing", "quota_429"
    if state in mh.STATES:
        if state == "working":
            return "working", ""
        if state == NEEDS_KEY_STATE:
            return state, err or "auth_401_403"
        return state, err
    if state in ("ok", "success"):
        return "working", ""
    if state in ("error", "fail", "failed"):
        return "failing", err or "other"
    tests = int(rec.get("tests_count") or 0)
    if tests > 0:
        return "failing", err or "other"
    return "untested", err


NEEDS_KEY_STATE = mh.NEEDS_KEY_STATE


def normalize_record(key, rec):
    raw = dict(rec) if isinstance(rec, dict) else {}
    provider = raw.get("provider")
    model = raw.get("model")
    if not provider or not model:
        if isinstance(key, str) and "/" in key:
            provider, model = key.split("/", 1)
        else:
            provider, model = "unknown", str(key)
    provider, model = str(provider), str(model)
    base = mh._new(provider, model)
    for k in list(base.keys()):
        if k in raw and raw[k] is not None:
            base[k] = raw[k]
    for k, v in raw.items():
        if k not in base:
            base[k] = v
    state, err = _norm_state(base)
    base["state"] = state
    base["error_class"] = err
    for k in ("tests_count", "fail_streak", "gone_streak", "successes"):
        try:
            base[k] = int(base.get(k) or 0)
        except (TypeError, ValueError):
            base[k] = 0
    base["permanent"] = bool(base.get("permanent", False))
    for k in ("next_test", "paid", "tool_call_ok", "last_test", "last_checked", "median_latency_ms",
              "context_ok", "block_reason", "success_rate"):
        if k in raw:
            base[k] = raw[k]
    # preserve missing-vs-default for critical merge fields
    if "next_test" not in raw:
        base["next_test"] = None
    if raw.get("error_class") == "quota_429" or raw.get("state") == "quota_429":
        base["error_class"] = "quota_429"
        if base["state"] != "working":
            base["state"] = "failing"
    if isinstance(raw.get("latencies"), list):
        base["latencies"] = raw["latencies"]
    return mh.key_of(provider, model), base


def _prefer_field(newer, older, key):
    nv = newer.get(key)
    ov = older.get(key)
    if nv is None and ov is not None:
        return ov
    return nv


def merge_record(existing, incoming):
    """Merge two normalized records for same model. Newest wins, but preserve named critical fields."""
    newer, older = (existing, incoming) if _ts(existing) >= _ts(incoming) else (incoming, existing)
    merged = dict(older)
    merged.update(newer)
    # preserve critical fields if newest lacks them
    for k in ("next_test", "paid", "tool_call_ok"):
        v = _prefer_field(newer, older, k)
        if v is not None or k in older or k in newer:
            if v is not None:
                merged[k] = v
            elif k not in merged and (k in older or k in newer):
                merged[k] = older.get(k, newer.get(k))
    # keep quota429 state from either record
    if older.get("error_class") == "quota_429" or newer.get("error_class") == "quota_429":
        if merged.get("state") != "working":
            merged["error_class"] = "quota_429"
            merged["state"] = "failing"
    # keep gone_streak/fail_streak/successes/tests_count as max-ish sane values from newer, but never lose data
    for k in ("gone_streak", "fail_streak", "successes", "tests_count"):
        try:
            merged[k] = max(int(older.get(k) or 0), int(newer.get(k) or 0)) if _ts(newer) == _ts(older) else int(merged.get(k) or 0)
        except (TypeError, ValueError):
            merged[k] = int(merged.get(k) or 0)
    if older.get("permanent") or newer.get("permanent"):
        # keep permanent only when the record carrying it is the winner or both agree; paid/gone stays permanent
        if newer.get("permanent") or older.get("error_class") in ("paid_402", "gone_404") or newer.get("error_class") in ("paid_402", "gone_404"):
            merged["permanent"] = bool(newer.get("permanent") or older.get("permanent"))
    if "paid" in older or "paid" in newer:
        # prefer explicit paid from newer, else older
        if "paid" in newer:
            merged["paid"] = newer.get("paid")
        else:
            merged["paid"] = older.get("paid")
    return merged


def merge_stores(stores):
    out = {}
    for store in stores:
        for key, rec in (store or {}).items():
            k, norm = normalize_record(key, rec)
            if k in out:
                out[k] = merge_record(out[k], norm)
            else:
                out[k] = norm
    return out


def provider_counts(store):
    counts = {}
    for rec in (store or {}).values():
        if not isinstance(rec, dict):
            continue
        p = rec.get("provider") or "unknown"
        row = counts.setdefault(p, {"total": 0, "working": 0, "failing": 0, "untested": 0, "needs_key": 0, "paid": 0, "quota429": 0})
        row["total"] += 1
        st = rec.get("state")
        if st == "working":
            row["working"] += 1
        elif st == "failing":
            row["failing"] += 1
        elif st == NEEDS_KEY_STATE:
            row["needs_key"] += 1
        else:
            row["untested"] += 1
        if rec.get("paid") is True:
            row["paid"] += 1
        if rec.get("error_class") == "quota_429":
            row["quota429"] += 1
    return counts


def changed_state_count(target, merged):
    changed = 0
    for k, rec in merged.items():
        old = target.get(k)
        old_state = old.get("state") if isinstance(old, dict) else None
        if old_state != rec.get("state"):
            changed += 1
    return changed


def plan(sources, target_path):
    loaded = [(p, _load_store(p)) for p in sources]
    target = _load_store(target_path)
    merged = merge_stores([s for _, s in loaded] + ([] if not target else [target]))
    # but target should be merged as existing base? We want sources merged into target store location.
    # Merge order: existing target first, then sources so newer source records can win by timestamp.
    merged = merge_stores([target] + [s for _, s in loaded])
    before = provider_counts(target)
    after = provider_counts(merged)
    src_counts = [(p, provider_counts(s), len(s)) for p, s in loaded]
    return {
        "sources": src_counts,
        "target_path": target_path,
        "target_exists": os.path.exists(target_path),
        "target_total": len(target),
        "merged_total": len(merged),
        "changed_state": changed_state_count(target, merged),
        "before": before,
        "after": after,
        "merged": merged,
        "target": target,
    }


def render(plan_obj):
    lines = []
    lines.append("target: " + plan_obj["target_path"])
    lines.append("target exists: %s total=%d" % (plan_obj["target_exists"], plan_obj["target_total"]))
    for path, counts, total in plan_obj["sources"]:
        lines.append("source: %s total=%d providers=%d" % (path, total, len(counts)))
    lines.append("merged total: %d" % plan_obj["merged_total"])
    lines.append("records changing state vs target: %d" % plan_obj["changed_state"])
    providers = sorted(set(plan_obj["before"]) | set(plan_obj["after"]))
    lines.append("per-provider (before -> after) total/working/failing/untested/needs_key/paid/quota429")
    for p in providers:
        b = plan_obj["before"].get(p, {})
        a = plan_obj["after"].get(p, {})
        def fmt(x):
            return "%d/%d/%d/%d/%d/%d/%d" % (x.get("total",0),x.get("working",0),x.get("failing",0),x.get("untested",0),x.get("needs_key",0),x.get("paid",0),x.get("quota429",0))
        lines.append("- %s: %s -> %s" % (p, fmt(b), fmt(a)))
    return "\n".join(lines)


def backup_path(path, date_str):
    base = path + ".before-migration-" + date_str
    cand = base
    n = 1
    while os.path.exists(cand):
        n += 1
        cand = base + "-" + str(n)
    return cand


def apply(plan_obj, date_str=None):
    date_str = date_str or dt.date.today().isoformat()
    backups = []
    # backup target if exists
    target = plan_obj["target_path"]
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    if os.path.exists(target):
        bp = backup_path(target, date_str)
        shutil.copy2(target, bp)
        backups.append(bp)
    # backup sources
    for path, _, _ in plan_obj["sources"]:
        if os.path.exists(path):
            bp = backup_path(path, date_str)
            shutil.copy2(path, bp)
            backups.append(bp)
    mh.merge_newer(target, plan_obj["merged"])   # under the lock; a record tested more recently on disk is kept
    return backups


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--console", default=DEFAULT_CONSOLE)
    ap.add_argument("--kit", default=DEFAULT_KIT)
    ap.add_argument("--target", default=mh.health_path())
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    args = ap.parse_args(argv)

    sources = [args.console, args.kit]
    p = plan(sources, args.target)
    print(render(p))
    if args.apply:
        backups = apply(p, date_str=args.date)
        print(_msg("migrate_model_health.applied_yes"))
        for b in backups:
            print("backup:", b)
        print(_msg("migrate_model_health.target_written"), args.target)
    else:
        print(_msg("migrate_model_health.applied_no_dry_run"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
