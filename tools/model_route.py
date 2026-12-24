#!/usr/bin/env python3
"""pkg-472 / T-274: the single place that decides the model route for a worker and writes logs/current-route.json."""
import json
import os
import shlex
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import budget_governor  # noqa: E402
import budget_read  # noqa: E402
import plan_state  # noqa: E402
import model_health  # noqa: E402
import router_select  # noqa: E402

ROUTE_FILE = "current-route.json"
MODE_FILES = ("routing.json", "router-mode.json", "router-state.json")
PAID_PROVIDERS = frozenset(router_select.PAID_PROVIDERS) | {"openai", "claude-plan"}
PAID_IDS = frozenset(PAID_PROVIDERS)


def route_path(lab):
    return os.path.join(lab, "logs", ROUTE_FILE)


def _json(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def read_route(lab):
    return _json(route_path(lab))


def router_mode(directory=None):
    """The mode the Dream Router runs in (its routing.json); "auto" when it cannot be read. KEEPER-1: the keeper loop refuses plan and paid."""
    base = directory or os.environ.get("DREAM_ROUTER_DIR") or os.path.join(os.path.expanduser("~"), ".dream-router")
    try:
        with open(os.path.join(base, "routing.json"), encoding="utf-8-sig") as handle:
            return str((json.load(handle) or {}).get("mode") or "auto")
    except (OSError, ValueError, AttributeError):
        return "auto"


def mode_from_lab(lab):
    for name in MODE_FILES:
        d = _json(os.path.join(lab, "logs", name))
        mode = str(d.get("mode") or "").strip().lower()
        if mode:
            return mode
    try:
        with open(os.path.join(lab, "logs", "router-mode.txt"), encoding="utf-8") as f:
            line = f.readline().strip()
        if line:
            return line[:40].lower()
    except OSError:
        pass
    saved = _json(os.path.join(plan_state.home(), "routing.json"))   # T-857: the mode the router is in now
    return str(saved.get("mode") or "").strip().lower()


def governor(view, project, now, func=None):
    limit = view.get("limit") or {}
    state = dict(view)
    if str(limit.get("state") or "").lower() == "waiting":
        state["limit"] = dict(limit, state="hit")
        limit = state["limit"]
    d = (func or budget_governor.decision)(state, project, now)
    reset = limit.get("resets_at") if str(limit.get("state") or "").lower() == "hit" else None
    detail = "used_pct=%s window=%s block_pct=%s action=%s" % (d.get("weekly_used_pct"), d.get("window") or "unknown", d.get("block_pct"), d.get("action"))
    return str(d.get("mode") or "plan").lower(), str(d.get("reason") or ""), reset, detail


def _busy(lab, assignments_path):
    saved = router_select.load_assignments(assignments_path)
    ids = set()
    try:
        for name in os.listdir(os.path.join(lab, "relay", "running")):
            if name.lower().endswith(".md"):
                ids.add(os.path.splitext(name)[0])
    except OSError:
        pass
    return sorted({str(v.get("provider") or "") for k, v in saved["packages"].items()
                   if k in ids and isinstance(v, dict)} - {""})


def _first_word(cmd):
    """First word of a command. On Windows backslashes are path characters, not escapes (same rule as watchdog.start_run)."""
    word = shlex.split(cmd, posix=(os.name != "nt"))[0]
    return word[1:-1] if len(word) > 1 and word[0] == word[-1] == '"' else word


def _exe_name(cmd):
    try:
        return os.path.basename(_first_word(cmd).replace("\\", "/"))
    except (ValueError, IndexError):
        return ""


def _usable(cmd):
    if not cmd:
        return False
    try:
        exe = _first_word(cmd)
    except (ValueError, IndexError):
        return False
    return bool(shutil.which(exe))


def _stamp(now):
    return datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="seconds")


def write_route(lab, route):
    path = route_path(lab)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(route, f, indent=1, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _fallback(lab, error, now):
    previous = read_route(lab)
    out = dict(previous) if previous else {}
    out.update({"mode": out.get("mode", "free"), "provider": out.get("provider", ""),
                "model": out.get("model", ""), "cli": out.get("cli", ""),
                "cli_model": out.get("cli_model", ""), "status": out.get("status", "held"),
                "source": "model_route", "reason": "stale: %s" % str(error)[:120],
                "detail": out.get("detail", ""), "resets": out.get("resets"),
                "tier": out.get("tier", ""), "route_tier": out.get("route_tier", ""), "worker": out.get("worker", ""),
                "package": out.get("package", ""), "stale": True, "at": _stamp(now)})
    if out["provider"] in PAID_PROVIDERS or out["model"] in PAID_IDS:
        out["cli"] = ""
        out["cli_model"] = ""
    write_route(lab, out)
    return out


def free_only_tagged(lab):
    """Lab opt-in (config/route-policy.json), off by default."""
    return bool(_json(os.path.join(lab, "config", "route-policy.json")).get("free_only_for_tagged"))


def package_lane(pkg):
    """Value of the `route:` header line of a package file ("" = none or unreadable)."""
    try:
        with open(str(pkg), encoding="utf-8-sig") as f:
            for line in f.read().splitlines()[:20]:
                key, sep, value = line.partition(":")
                if sep and key.strip().lower() == "route":
                    return value.strip().lower()
    except OSError:
        pass
    return ""


def current_route(lab, worker, pkg=None, now=None, health_path=None, tiers_path=None, assign_path=None,
                  run_cmd=None, free_cmd=None, governor_func=None, require_cli=True):
    now = time.time() if now is None else now
    try:
        project = os.path.dirname(os.path.abspath(lab))
        view = budget_read.read_budget_and_limit(project)
        gov_mode, gov_reason, reset, detail = governor(view, project, now, governor_func)
        if gov_reason:
            detail = "%s reason=%s" % (detail, str(gov_reason).replace("|", "/"))
        raw_mode = mode_from_lab(lab)   # "" = no mode anywhere: the plan, unless the budget says free
        if raw_mode in ("plan", "paid") and gov_reason == "block_pct":
            gov_mode = "plan"   # T-857: plan/paid stay on the plan until a real stop, not at a usage percentage
        if raw_mode in ("free", "safe") or gov_mode == "free":   # safe: the plan is for the safety check only, never a run
            mode, budget_mode = "free", "free"
        elif raw_mode in ("auto", "hybrid"):
            mode, budget_mode = "hybrid", "plan"
        else:
            mode, budget_mode = "paid", "plan"
        translation_lane = bool(pkg) and free_only_tagged(lab) and package_lane(pkg) == "free"
        if translation_lane:   # owner policy: a "route: free" package never touches the plan
            mode, budget_mode = "free", "free"
        free = budget_mode != "plan"
        plan_stopped = not translation_lane and raw_mode in ("plan", "paid") and gov_mode == "free"   # T-857: Plan only waits, never free

        health = router_select.load_health(health_path) if health_path else model_health.load()
        if free:
            health = {k: v for k, v in health.items() if not (isinstance(v, dict) and router_select.is_paid(v))}
        ap = assign_path or os.path.join(lab, "logs", "router-assignments.json")
        ready = [pkg] if pkg else ["%s-route" % worker]
        choices = router_select.select(health_path=None, store=health, ready=ready, assignments_path=ap,
                                       tiers_path=tiers_path, budget_mode=budget_mode,
                                       busy=_busy(lab, ap), now=now)
        choice = choices[0] if choices else {}
        tier = str(choice.get("tier") or "")
        declared = bool(choice.get("declared"))
        status = str(choice.get("status") or "unrouted")
        provider = str(choice.get("provider") or "")
        model = str(choice.get("model") or "")
        reason = str(choice.get("reason") or "") or gov_reason
        use_cmd = free_cmd if free else run_cmd
        cli_model = ""
        route_tier = "free" if free else "paid"
        if declared and tier == "T3" and free:
            status, use_cmd, provider, model, cli_model = "parked", "", "", "", ""
            reason = choice.get("reason") or "paid limit: T3 needs the paid plan; parked, not failed"
        elif declared and tier == "T3" and not free:
            route_tier = "paid" if str(choice.get("plan") or "") == "paid" else "free"
            use_cmd = run_cmd if route_tier == "paid" else free_cmd
            if provider not in PAID_PROVIDERS and model:
                cli_model = "%s/%s" % (provider, model)
        elif declared and tier in ("T1", "T2"):
            route_tier = "free"
            use_cmd = free_cmd
            if provider and model:
                cli_model = "%s/%s" % (provider, model)
        elif free:
            route_tier = "free"
            use_cmd = free_cmd
            if provider and model:
                cli_model = "%s/%s" % (provider, model)
        elif provider in PAID_PROVIDERS or model in PAID_IDS:
            use_cmd, provider, model = "", "", ""
            status = "held"
            reason = "paid id refused in mode %s" % mode
        if free and (provider in PAID_PROVIDERS or model in PAID_IDS):
            use_cmd, provider, model, cli_model = "", "", "", ""
            status = "held"
            reason = "paid id refused in free mode"
        if plan_stopped:
            status, use_cmd, provider, model, cli_model = "parked", "", "", "", ""
            reason = "plan stopped (%s) and the mode is Plan only: parked until the reset" % gov_reason
        worker_missing = ""
        if require_cli and use_cmd and not _usable(use_cmd):   # T-796: free and paid routes both need their program
            # T-796: a missing program is its own state; it says nothing about the free route (health table and router)
            worker_missing = _exe_name(use_cmd)
            status, use_cmd, cli_model = "held", "", ""
            reason = "worker program not found: %s" % worker_missing
        if require_cli and use_cmd is None:
            status, use_cmd, cli_model = "held", "", ""
        if pkg and free_only_tagged(lab) and not free and status != "parked" and not translation_lane:
            # owner policy: only packages marked "route: free" use free models, the rest runs on the plan
            use_cmd, provider, model, cli_model = run_cmd, "", "", ""
            route_tier, status = "paid", "selected"
            reason = "plan: policy free_only_for_tagged, package has no 'route: free'"
            if require_cli and not _usable(use_cmd):
                status, use_cmd = "held", ""
        if translation_lane and not cli_model and status != "parked":
            # without a pinned free model the router would send the request to the plan
            use_cmd, status, route_tier, reason = "", "held", "free", "route: free, no free model available"
        free_names = sorted({str(v.get("provider") or "") for v in health.values()
                             if isinstance(v, dict) and v.get("state") == "working" and not router_select.is_paid(v)} - {""})
        out = {"mode": mode, "provider": provider, "model": model, "cli": use_cmd or "",
               "cli_model": cli_model, "reason": reason, "source": "model_route", "at": _stamp(now),
               "worker": str(worker or ""), "package": os.path.splitext(os.path.basename(str(pkg or "")))[0],
               "tier": tier, "route_tier": route_tier, "declared": declared, "status": status, "stale": False,
               "detail": detail, "resets": reset, "free_names": free_names, "worker_missing": worker_missing}
        write_route(lab, out)
        return out
    except Exception as e:
        return _fallback(lab, e, now)


def best_for(kind, lang=None, n=3, store=None, health_path=None, now=None):
    """T-783: the best working FREE models for one use (tools only; current_route and the router never call this). kind is one of
    model_kinds.KINDS. Order: score, then lower median latency, then most recent test. Score: translation = lang_scores[lang] (or the
    average over the tested languages when lang is None), code_agent = a real tool call passed (sweep), every other kind = 1 for a
    working model of that kind. A kind that is never probed (image, audio, embedding, ...) returns [] because no such model is working."""
    import model_kinds
    if store is None:
        store = router_select.load_health(health_path) if health_path else model_health.load()
    rows = []
    for record in (store or {}).values():
        if not isinstance(record, dict) or record.get("state") != "working" or record.get("permanent") or record.get("non_text"):
            continue
        if router_select.is_paid(record) or str(record.get("provider") or "").lower() in PAID_PROVIDERS or kind not in model_kinds.kinds_of(record) and kind != "translation":
            continue
        scores = record.get("lang_scores") if isinstance(record.get("lang_scores"), dict) else {}
        if kind == "translation":
            if lang is not None:
                if lang not in scores:
                    continue
                score = float(scores[lang])
            elif scores:
                score = sum(float(v) for v in scores.values()) / len(scores)
            else:
                continue
            if score <= 0:
                continue
        else:
            score = 1.0
        latency = record.get("median_latency_ms")
        rows.append((-score, float(latency) if latency is not None else float("inf"), -float(record.get("last_test") or 0), record))
    rows.sort(key=lambda r: (r[0], r[1], r[2], str(r[3].get("provider")), str(r[3].get("model"))))
    return [{"provider": r[3]["provider"], "model": r[3]["model"], "score": -r[0],
             "latency_ms": None if r[1] == float("inf") else r[1], "kinds": model_kinds.kinds_of(r[3])} for r in rows[:max(0, int(n))]]


def lab_from_env():
    return os.environ.get("UEFN_LAB") or os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "Claude")


if __name__ == "__main__":
    lab = sys.argv[1] if len(sys.argv) > 1 else lab_from_env()
    print(json.dumps(current_route(lab, sys.argv[2] if len(sys.argv) > 2 else "cod",
                                   sys.argv[3] if len(sys.argv) > 3 else None)))
