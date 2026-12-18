#!/usr/bin/env python3
"""T-218 / pkg-408: choose one model per ready package from its tier, the T-216 health table and the queue.

Pure selection: no network, no model call and no health-table writes. The health table is read only. Stdlib only.
One package keeps its assignment across watchdog restarts (logs/router-assignments.json); parallel runs rotate over
healthy providers so five runs do not all hit the same 429. The paid plan is for T3 only: at the paid limit a T3
package is parked, never marked failed. See DECISION lines in plan/FEEDBACK-FROM-COD.md for the edge rules.
"""
import json
import os
import re
import sys
import tempfile
import time

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import model_health
except ImportError:
    model_health = None

try:
    import model_catalog
except ImportError:
    model_catalog = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_TIERS = os.path.join(ROOT, "data", "tiers.json")
PAID_PROVIDERS = {"plan", "anthropic", "claude", "deepseek", "zenmux"}
HEADER = re.compile(r"^([a-z_]+):\s*(.*)$")
TIER = re.compile(r"^T[123]$", re.I)
DEFAULT_PROVIDER_LIMITS = {"groq": 1, "openrouter": 2, "google": 2, "gemini": 2, "cohere": 1}
MAX_PARALLEL = 5


def load_tiers(path=None):
    """The skills/agents tier table; an unreadable table means every name falls back to T2."""
    try:
        with open(path or DEFAULT_TIERS, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    out = data.get("tiers", data)
    return out if isinstance(out, dict) else {}


def load_health(path=None):
    """The health table from a caller-supplied path (tests use fake data) or the T-216 default."""
    if model_health:
        return model_health.load(path)
    try:
        with open(path or os.path.join(ROOT, "data", "model-health.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _text(package):
    if isinstance(package, (dict, list)):
        return ""
    p = str(package)
    try:
        if os.path.isfile(p):
            with open(p, encoding="utf-8-sig", errors="replace") as f:
                return f.read()
    except OSError:
        pass
    return p


def package_tier(package, tiers=None, tiers_path=None):
    """(tier, declared). Explicit `tier:` wins, then agent/skill/worker names from tiers.json; else T2.
    `declared` is False when no field names a tier: the watchdog leaves those legacy packages on their old route."""
    if tiers is None:
        tiers = load_tiers(tiers_path)
    h = {}
    for ln in _text(package).splitlines()[:20]:
        m = HEADER.match(ln.strip())
        if m:
            h[m.group(1).lower()] = m.group(2).strip()
    value = h.get("tier", "")
    if TIER.match(value):
        return value.upper(), True
    for kind, key in (("skills", "skill"), ("agents", "agent"), ("agents", "worker")):
        name = h.get(key, "")
        if not name:
            continue
        table = tiers.get(kind) or {}
        for candidate in (name, name.lower()):
            if candidate in table and TIER.match(str(table[candidate])):
                return str(table[candidate]).upper(), True
    return "T2", False


def tier_of(package, tiers=None, tiers_path=None):
    """The tier alone (T1/T2/T3), for callers that do not need to know whether it was declared."""
    return package_tier(package, tiers, tiers_path)[0]


def is_paid(record):
    """A provider is paid when the record says so or its name is one of the router's paid upstreams."""
    provider = str(record.get("provider") or "").strip().lower()
    # KEEPER-4: the stored record["paid"] is an old cache and is ignored; price is worked out from the catalog on every read.
    if bool(record.get("plan")) or provider in PAID_PROVIDERS:
        return True
    try:
        return model_catalog.price_class(provider, record.get("model"))[0] == "paid"
    except Exception:
        return False


def _future(value, now):
    if value is None:
        return True
    try:
        return float(value) > now
    except (TypeError, ValueError):
        return False


def healthy(store, now=None, plan=None):
    """Working models that are not due for a retest. plan='free'/'paid' filters by price; None = both."""
    now = time.time() if now is None else now
    rows = []
    for r in (store or {}).values():
        if not isinstance(r, dict) or r.get("state") != "working" or r.get("permanent"):
            continue
        if not _future(r.get("next_test"), now):
            continue
        if r.get("tool_call_ok") is False:  # workers need tool calls: a model that failed that check is not routable
            continue
        if plan == "paid" and not is_paid(r):
            continue
        if plan == "free" and is_paid(r):
            continue
        rows.append(r)
    rows.sort(key=lambda r: (str(r.get("provider")), -float(r.get("success_rate") or 0), str(r.get("model"))))
    return rows


def by_provider(rows):
    """provider -> models, best known first (success rate, then name). Stable for the same health table."""
    out = {}
    rate = {}
    for r in rows:
        p, m = str(r.get("provider")), str(r.get("model"))
        out.setdefault(p, []).append(m)
        rate[(p, m)] = float(r.get("success_rate") or 0)
    for p, models in out.items():
        models.sort(key=lambda m: (-rate[(p, m)], m))
    return out


def load_assignments(path):
    """{"cursor": int, "packages": {id: {provider, model, tier, plan, ts}}}; missing/broken = empty."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {"cursor": 0, "packages": {}}
    if not isinstance(d, dict):
        return {"cursor": 0, "packages": {}}
    try:
        cursor = int(d.get("cursor", 0))
    except (TypeError, ValueError):
        cursor = 0
    pkgs = d.get("packages")
    return {"cursor": cursor, "packages": pkgs if isinstance(pkgs, dict) else {}}


def save_assignments(path, assignments):
    """Atomic write: a killed watchdog must never leave a half assignment file behind."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(assignments, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def assignment_ok(store, assignment, now):
    """A pinned model is reused while it stays healthy; a failing/due one is switched (D13: unless busy or fails)."""
    if not isinstance(assignment, dict):
        return False
    key = "%s/%s" % (assignment.get("provider", ""), assignment.get("model", ""))
    r = (store or {}).get(key)
    return bool(r and isinstance(r, dict) and r.get("state") == "working" and not r.get("permanent") and _future(r.get("next_test"), now))


def _identity(item):
    if isinstance(item, dict):
        path = str(item.get("path") or item.get("id") or "")
        pid = str(item.get("id") or os.path.splitext(os.path.basename(path))[0])
    else:
        path = str(item)
        pid = os.path.splitext(os.path.basename(path))[0]
    return path, pid


def select(store=None, ready=(), assignments_path=None, assignments=None, now=None, tiers=None, tiers_path=None,
           budget_mode="plan", busy=(), health_path=None):
    """Choose one model for every ready package. Returns one dict per package:
    {id, path, tier, declared, status, provider, model, plan, reason}, status = selected | kept | parked | unrouted.
    `busy` holds providers of packages already running, so a parallel start rotates to another provider."""
    now = time.time() if now is None else now
    store = load_health(health_path) if store is None else (store or {})
    tiers = load_tiers(tiers_path) if tiers is None else tiers
    assign = load_assignments(assignments_path) if assignments is None else assignments
    busy_set = {str(x) for x in (busy or ())}
    used = set(busy_set)
    out = []
    for item in ready:
        path, pid = _identity(item)
        tier, declared = package_tier(path, tiers)
        choice = {"id": pid, "path": path, "tier": tier, "declared": declared, "status": "unrouted",
                  "provider": "", "model": "", "plan": "free", "reason": ""}
        if tier == "T3" and budget_mode != "plan":
            choice.update(status="parked", reason="paid limit (%s): T3 needs the paid plan; parked, not failed" % budget_mode)
            out.append(choice)
            continue
        old = assign["packages"].get(pid)
        if assignment_ok(store, old, now) and old.get("provider") not in busy_set:
            choice.update(status="kept", provider=old["provider"], model=old["model"],
                          plan=old.get("plan", "free"), reason="kept from the previous run")
            used.add(old["provider"])
            out.append(choice)
            continue
        plan = "paid" if tier == "T3" else "free"
        candidates = healthy(store, now, plan=plan)
        if not candidates and plan == "paid":
            candidates = healthy(store, now, plan="free")
        if not candidates:
            choice["reason"] = "no healthy model in the T-216 table"
            out.append(choice)
            continue
        groups = by_provider(candidates)
        providers = sorted(groups)
        eligible = [p for p in providers if p not in used] or providers
        start = int(assign.get("cursor", 0)) % len(providers)
        rotated = providers[start:] + providers[:start]
        provider = next((p for p in rotated if p in eligible), rotated[0])
        model = groups[provider][0]
        choice.update(status="selected", provider=provider, model=model, plan=plan,
                      reason="tier %s, round robin over healthy providers" % tier)
        assign["packages"][pid] = {"provider": provider, "model": model, "tier": tier, "plan": plan, "ts": now}
        assign["cursor"] = (providers.index(provider) + 1) % len(providers)
        used.add(provider)
        out.append(choice)
    if assignments_path:
        save_assignments(assignments_path, assign)
    return out


def package_lanes(package):
    values = {}
    for line in _text(package).splitlines()[:30]:
        match = HEADER.match(line.strip())
        if match:
            values[match.group(1).lower()] = match.group(2).strip()
    declared = values.get("lane", "")
    raw = values.get("toolsets") or values.get("toolset") or ""
    names = [part.strip() for part in re.split(r"[,; ]+", str(raw)) if part.strip()]
    return declared, names, values.get("model", "")


def provider_limit(provider, limits=None):
    table = dict(DEFAULT_PROVIDER_LIMITS)
    table.update(limits or {})
    try:
        return max(1, int(table.get(str(provider), 1)))
    except (TypeError, ValueError):
        return 1


def catalog_free(provider, model, catalog_path=None):
    if not provider or not model:
        return False
    if model_catalog is None:
        return True
    return bool(model_catalog.is_free(provider, model, catalog_path))


def select_lanes(ready, store=None, assignments_path=None, assignments=None, now=None, tiers=None, tiers_path=None,
                 budget_mode="plan", busy=(), health_path=None, limits=None, catalog_path=None):
    assign = load_assignments(assignments_path) if assignments is None else assignments
    choices = select(store, ready, assignments_path=None, assignments=assign, now=now, tiers=tiers,
                     tiers_path=tiers_path, budget_mode=budget_mode, busy=busy, health_path=health_path)
    held = {}
    inflight = {}
    for provider in busy:
        name = str(provider)
        inflight[name] = inflight.get(name, 0) + 1
    parallel = sum(1 for c in choices if c["status"] in ("selected", "kept"))
    for choice in choices:
        declared, names, declared_model = package_lanes(choice.get("path") or choice["id"])
        lane_names = []
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        try:
            import mcp_manifest
            lane_names = [mcp_manifest.lane_for_toolset(name, None) for name in names]
        except ImportError:
            pass
        choice["toolsets"] = names
        choice["lane"] = declared or (lane_names[0] if len(set(lane_names)) == 1 and lane_names else "L-misc")
        if choice["status"] not in ("selected", "kept"):
            continue
        reason = ""
        if not names:
            reason = "NOFIT: no toolsets declared | SPLIT: name the toolsets in the package"
        elif len(set(lane_names)) > 1:
            reason = "NOFIT: package spans two lanes | SPLIT: one lane per package"
        elif declared and lane_names and declared != lane_names[0]:
            reason = "NOFIT: lane %s does not match its toolsets | SPLIT: use %s" % (declared, lane_names[0])
        else:
            clash = next((name for name in names if name in held), "")
            if clash:
                reason = "NOFIT: toolset %s held by %s | SPLIT: give this package its own toolsets" % (clash, held[clash])
        if not reason and not catalog_free(choice["provider"], choice["model"], catalog_path):
            reason = "NOFIT: model %s/%s is not free in the catalog | SPLIT: pin a free model" % (
                choice["provider"], choice["model"])
        if not reason and declared_model and declared_model != "%s/%s" % (choice["provider"], choice["model"]):
            reason = "NOFIT: package model %s was not kept | SPLIT: use the pinned model" % declared_model
        if not reason and parallel > MAX_PARALLEL:
            reason = "parked: at most %d lane packages run in parallel" % MAX_PARALLEL
        if not reason:
            provider = choice["provider"]
            if inflight.get(provider, 0) >= provider_limit(provider, limits):
                reason = "parked: provider %s reached its in-flight limit" % provider
        if reason:
            choice.update(status="nofit" if reason.startswith("NOFIT") else "parked", reason=reason,
                          provider="", model="")
            assign["packages"].pop(choice["id"], None)
            parallel -= 1
            continue
        for name in names:
            held[name] = choice["id"]
        inflight[choice["provider"]] = inflight.get(choice["provider"], 0) + 1
    if assignments_path:
        save_assignments(assignments_path, assign)
    return choices


def main(argv=None):
    """Manual check: python tools/router_select.py <health.json> <package.md>..."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: router_select.py <health.json> <package.md>...")
        return 2
    health_path = argv[0]
    ready = argv[1:] or []
    for c in select(health_path=health_path, ready=ready):
        print("%s %s %s/%s %s" % (c["id"], c["status"], c["provider"], c["model"], c["reason"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
