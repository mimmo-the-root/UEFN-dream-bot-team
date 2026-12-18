#!/usr/bin/env python3
"""recipes_status.py - which MCP recipes have been proven by real work.

The recipes shipped with the kit (user-level-skills/mcp-tool-contracts/references/areas/recipes.json) carry a status:
  tool-ok    the tool answered ok in the lab (arguments not re-checked)
  proven     an agent called the tool with the same call FORM and it worked (this script finds those in the ledger)
  unverified not proven
"Same form" = same tool, same argument names (nested too), same true/false values. Text and number values are ignored, because
a recipe is a template ({lab_mount}, {widget_bp}). Only rows with src "work" (real work) or "replay" (a deliberate replay of the recipe) count; exploration rows of the batteries (src=battery, or the /Cover folder) never do.

  python recipes_status.py --report                    local evidence from this project's ledger, merged with the shipped recipes
  python recipes_status.py --todo [--area NAME]        what a validation battery still has to replay (proven recipes are skipped)
  python recipes_status.py --gap [--area NAME]         tools that answered in the lab but have no recipe yet (with the last good call)
  python recipes_status.py --stale [--retested]        recipes whose tool CHANGED or was REMOVED in a new UEFN version (from the saved MCP map), to replay again;
                                                       --retested stamps today, so only later changes are listed afterwards
  python recipes_status.py --export OUT.json           the same evidence as counts per recipe, with NO arguments and NO paths (shareable)
  python recipes_status.py --apply EVIDENCE.json [--write]   the maintainer: raise recipes to proven from an evidence/export file
The evidence stays in Claude/logs/recipes-evidence.json; the shipped recipes.json is never edited by a normal run.
"""
import argparse, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mcp_lessons as ML  # noqa: E402

RECIPES = os.path.join(HERE, "..", "..", "..", "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json")
DEFAULT_RECIPES = [RECIPES, os.path.join(os.path.expanduser("~"), ".claude", "skills", "mcp-tool-contracts", "references", "areas", "recipes.json")]


def shape(v):
    """The call form: names and booleans, not values."""
    if isinstance(v, dict):
        return {k: shape(x) for k, x in sorted(v.items())}
    if isinstance(v, bool):
        return v
    if isinstance(v, list):
        return ["list"]
    if v is None:
        return None
    return "v"


def form(args):
    return json.dumps(shape(args), sort_keys=True)


def parse_args(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return None  # the ledger keeps only the first 400 characters: a cut call cannot be compared


def evidence_from_ledger(path, uefn=None, by=None):
    """uefn: when given, only the rows written on that UEFN build count (a row carries "uefn"; older rows carry none, so they never match).
    by: "mcp_lab" = only the rows the guarded wrapper mcp_lab.py wrote (a validation replay or battery, run on purpose), never the rows the work hook notes from ordinary calls."""
    ev = {}  # "toolset/tool" -> {form: [ok_n, fail_n, last_fail]}
    try:
        f = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return ev
    for line in f:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if uefn is not None and r.get("uefn") != uefn:
            continue
        if by is not None and r.get("by") != by:
            continue
        if "tool" not in r or r.get("src") not in (("replay", "battery") if by else ("work", "replay")) or r.get("r") not in ("ok", "rejected"):  # only real work and the deliberate replay of a recipe (src work / replay, both from mcp_work_log.py) count
            continue
        a = parse_args(r.get("args"))
        if a is None:
            continue
        slot = ev.setdefault("%s/%s" % (r["toolset"], r["tool"]), {}).setdefault(form(a), [0, 0, ""])
        if r["r"] == "ok":
            slot[0] += 1
        else:
            slot[1] += 1
            slot[2] = ML.normalize(r.get("why") or r.get("peek") or "")[:120]
    return ev


def is_note(key):
    """A multi-step note ("recipe/...", a title with spaces) is documentation, not one tool call: it cannot be proven by the ledger."""
    base = key.split("#")[0]
    return "/" not in base or " " in base or base.startswith("recipe/")


def _slot(ev, tool, f):
    """Evidence of one call form. A short toolset name (MaterialInstanceTools/set_parent) matches the full class name in the ledger."""
    if tool in ev:
        return ev[tool].get(f)
    for k, forms in ev.items():
        if k.endswith("." + tool) and f in forms:
            return forms[f]
    return None


def merge(recipes, ev):
    out = {}
    for key, rec in recipes.items():
        tool = key.split("#")[0]
        if is_note(key):
            out[key] = {"status": "note", "ok": 0, "failed": 0, "last_failure": ""}
            continue
        slot = _slot(ev, tool, form(rec.get("args", {})))
        base = rec.get("status", "unverified")
        base = "tool-ok" if base == "verified" else base
        if base == "avoid":  # a known trap (e.g. an editor crasher): documented, never replayed, not counted as "not verified"
            out[key] = {"status": "avoid", "ok": 0, "failed": 0, "last_failure": ""}
            continue
        ok_n, fail_n, last = slot or (0, 0, "")
        out[key] = {"status": "proven" if ok_n else base, "ok": ok_n, "failed": fail_n, "last_failure": last}
    return out


def load_recipes(path=None):
    for p in ([path] if path else DEFAULT_RECIPES):
        if p and os.path.isfile(p):
            return json.load(open(p, encoding="utf-8"))
    return {}


def report(merged):
    n = {}
    for v in merged.values():
        n[v["status"]] = n.get(v["status"], 0) + 1
    lines = ["recipes: %d (%s)" % (len(merged), ", ".join("%s %d" % kv for kv in sorted(n.items())))]
    for k, v in sorted(merged.items()):
        if v["failed"]:
            lines.append("FAILED x%d (ok x%d) %s | %s" % (v["failed"], v["ok"], k, v["last_failure"]))
    return "\n".join(lines)


def todo(merged, area=None):
    """The recipes a validation battery still has to replay: everything that is not `proven` (proven ones worked in real work
    and are skipped). Returns [(area, key, status)] sorted by area, optionally for one area."""
    try:
        tools = json.load(open(os.path.join(HERE, "mcp-known-tools.json"), encoding="utf-8")).get("tools", {})
    except (OSError, ValueError):
        tools = {}
    out = []
    for key, v in merged.items():
        if v["status"] in ("proven", "note", "avoid"):
            continue
        ar = (tools.get(key.split("#")[0]) or {}).get("a") or "other"
        if area is None or ar == area:
            out.append((ar, key, v["status"]))
    return sorted(out)


def tool_coverage(merged, names):
    """How many of the server's tools have at least one recipe, and how many a proven one. `names` = full tool names (Toolset/Tool).
    A recipe with a short toolset name matches the full class name. Notes (multi-step) cover nothing."""
    names = list(names)
    have, proven = set(), set()
    try:
        import toolset_diff as _td
        table = _td.names_43()
    except Exception:
        table = {}
    for key, v in merged.items():
        if v["status"] == "note":
            continue
        base = table.get(key.split("#")[0], key.split("#")[0])
        for n in names:
            if n == base or n.endswith("." + base):
                have.add(n)
                if v["status"] == "proven" and not v.get("earlier"):   # proven only on an earlier UEFN is not proven here
                    proven.add(n)
    return len(have), len(proven)


def gap(merged, tools, ledger, area=None):
    """Tools that answered in the lab (s == "ok" in mcp-known-tools.json) and have NO recipe yet, with the last good call from the ledger as
    a starting point (args may hold lab-only paths: turn them into placeholders in the recipe). [(area, tool, sample args)]."""
    have = set()
    for key, v in merged.items():
        if v["status"] != "note":
            have.add(key.split("#")[0])
    last = {}
    try:
        for line in open(ledger, encoding="utf-8", errors="replace"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("r") == "ok" and "tool" in r:
                last["%s/%s" % (r.get("toolset", ""), r["tool"])] = r.get("args") or "{}"
    except OSError:
        pass
    out = []
    for name, e in tools.items():
        if not isinstance(e, dict) or e.get("s") != "ok":
            continue
        if name in have or any(h and name.endswith("." + h) for h in have):
            continue
        ar = e.get("a") or "other"
        if area is None or ar == area:
            out.append((ar, name, last.get(name, "")[:300]))
    return sorted(out)


def _areas(merged):
    """Recipes per area (the area of the tool in mcp-known-tools.json); tools not in the file count as "other". Same four states everywhere:
    proven, tool_ok (answered, not proven), unverified (not tried), replay (failed, or its tool was changed or removed)."""
    try:
        tools = json.load(open(os.path.join(HERE, "mcp-known-tools.json"), encoding="utf-8")).get("tools", {})
    except (OSError, ValueError):
        tools = {}
    out = {}
    for key, v in merged.items():
        if v["status"] in ("note", "avoid"):
            continue
        area = (tools.get(key.split("#")[0]) or {}).get("a") or "other"
        slot = out.setdefault(area, {"area": area, "total": 0, "proven": 0, "earlier": 0, "tool_ok": 0, "unverified": 0, "replay": 0})
        slot["total"] += 1
        st = _final(v)
        if st == "proven" and v.get("earlier"):
            st = "earlier"
        slot[{"proven": "proven", "earlier": "earlier", "tool-ok": "tool_ok", "unverified": "unverified", "replay": "replay"}.get(st, "unverified")] += 1
    return sorted(out.values(), key=lambda x: (-x["total"], x["area"]))


def _final(v):
    """The one state of a merged recipe: replay when it failed and never worked since, or when its tool was changed or removed (set by progress)."""
    if v["status"] == "replay" or (v["failed"] and v["status"] != "proven"):
        return "replay"
    return v["status"]


def arg_check(recipes, map_tools):
    """Recipes whose argument names are not the tool's argument names any more (checked offline against the saved map; no call is made).
    Returns {recipe key: {"tool": map key, "fix": {old name: new name}, "unknown": [names with no counterpart]}}. A name that only differs in
    writing style (asset_path / assetPath) is a fix; other names need a person or a replay. Recipes whose tool has no argument names saved are skipped."""
    try:
        import toolset_diff as td
        table = td.names_43()
    except Exception:
        table = {}
    norm = lambda x: re.sub(r"[_\W]", "", str(x)).lower()
    out = {}
    for key, rec in recipes.items():
        if is_note(key) or not isinstance(rec, dict) or not isinstance(rec.get("args43") or rec.get("args"), dict):
            continue
        base = key.split("#")[0]
        target = table.get(base, base)
        tool = next((n for n in map_tools if n == target or n.endswith("." + target)), None)
        pn = (map_tools.get(tool) or {}).get("pn") if tool else None
        if not pn:
            continue
        fix, unknown = {}, []
        for a in (rec.get("args43") or rec["args"]):   # a recipe that already carries the 43.00 names is checked by them
            if a in pn:
                continue
            c = [p for p in pn if norm(p) == norm(a)]
            if len(c) == 1:
                fix[a] = c[0]
            else:
                unknown.append(a)
        if fix or unknown:
            out[key] = {"tool": tool, "fix": fix, "unknown": unknown}
    return out


TOOLSET_AREA = {"PCGToolset": "pcg", "animation_toolset": "cinematics", "NiagaraToolsets": "vfx-niagara", "UMGToolSet": "ui-widgets", "MVVMToolset": "ui-widgets",
                "WidgetAnimationToolset": "ui-widgets", "WidgetStaticAnalysisToolset": "ui-widgets", "VerseFieldsToolset": "verse-build", "VerseToolset": "verse-build",
                "MetaSoundToolset": "audio", "PhysicsToolsets": "physics-mesh", "SpatialProfilerToolset": "profiling", "InsightsToolset": "profiling",
                "SceneCaptureToolset": "capture", "ValkyrieFortniteToolset": "level-devices", "ValkyrieToolset": "scene-graph", "ConsoleToolset": "editor-logs",
                "GameplayTagsToolset": "level-devices", "FortGameplayToolset": "level-devices", "geometry_toolset": "pcg", "EditorToolset": "editor-core",
                "editor_toolset": "scripting-batch", "ToolsetRegistry": "scripting-batch", "AIAssistantEditor": "scripting-batch"}


def ledger_ok_tools(led):
    """Tools with at least one answered call (r == "ok") in the explore ledger, as "Toolset/Tool" keys (old or new names). A validation sweep or a
    replay run writes there, so the top card moves with the lab without a hand-built file. {} if there is no ledger."""
    out = set()
    try:
        with open(led, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("r") == "ok" and r.get("toolset") and r.get("tool"):
                    out.add(r["toolset"] + "/" + r["tool"])
    except OSError:
        pass
    return out


def tool_states(merged, tools, stale_keys=(), tests=None, ledger_ok=()):
    """The same four states over the tools of the server (the unit of the top card): proven (a proven recipe), answered (a test or the lab got an answer,
    or a recipe that only answered), replay (a recipe that failed, or whose tool changed), not tried (the rest). Tools and recipes use the old or
    the new names: the shipped 43.00 table joins them. Returns {"total", "proven", "answered", "not_tried", "replay", "areas": [...], "new": {...}}."""
    try:
        import toolset_diff as td
        table = td.names_43()
    except Exception:
        table = {}
    names = list(tools)
    idx = set(names)
    area_of = {}
    try:
        for k, e in json.load(open(os.path.join(HERE, "mcp-known-tools.json"), encoding="utf-8")).get("tools", {}).items():
            area_of[table.get(k, k)] = e.get("a")
    except (OSError, ValueError):
        pass
    state = {n: "not_tried" for n in names}
    rank = {"not_tried": 0, "answered": 1, "earlier": 2, "proven": 3, "replay": 4}
    def put(n, st):
        if n in state and rank[st] > rank[state[n]]:
            state[n] = st
    for n in (tests or {}):
        if (tests or {}).get(n) == "ok":
            put(n, "answered")
    for k in ledger_ok:   # the ledger writes the old name (Toolset.Sub/Tool); in the 43.00 map the toolset is flat (Toolset/Tool)
        c = table.get(k, k)
        if c not in state and "/" in k:
            c = k.split("/", 1)[0].split(".")[0] + "/" + k.split("/", 1)[1]
        put(c, "answered")
    try:
        for k, e in json.load(open(os.path.join(HERE, "mcp-known-tools.json"), encoding="utf-8")).get("tools", {}).items():
            if e.get("s") in ("ok", "recipe"):
                put(table.get(k, k), "answered")
    except (OSError, ValueError):
        pass
    stale_set = set(stale_keys)
    for key, v in merged.items():
        if v["status"] in ("note", "avoid"):
            continue
        base = key.split("#")[0]
        target = table.get(base, base)
        hit = [n for n in names if n == target or n.endswith("." + target)]
        st = "replay" if key in stale_set else _final(v)
        if st == "proven" and v.get("earlier"):
            st = "earlier"
        for n in hit:
            put(n, {"proven": "proven", "earlier": "earlier", "tool-ok": "answered", "replay": "replay"}.get(st, "answered" if st == "tool-ok" else "not_tried"))
    out = {"total": len(names), "proven": 0, "earlier": 0, "answered": 0, "not_tried": 0, "replay": 0}
    areas = {}
    for n in names:
        out[state[n]] += 1
        a = area_of.get(n) or TOOLSET_AREA.get(n.split("/")[0], n.split("/")[0])
        slot = areas.setdefault(a, {"area": a, "total": 0, "proven": 0, "earlier": 0, "tool_ok": 0, "unverified": 0, "replay": 0})
        slot["total"] += 1
        slot[{"proven": "proven", "earlier": "earlier", "answered": "tool_ok", "not_tried": "unverified", "replay": "replay"}[state[n]]] += 1
    out["areas"] = sorted(areas.values(), key=lambda x: (-x["total"], x["area"]))
    return out


def _history(path, proven, tool_ok):
    """One line per ISO week in Claude/logs/recipes-history.json, so the Console can draw the growth. Never raises."""
    import datetime
    wk = "%d-W%02d" % datetime.date.today().isocalendar()[:2]
    try:
        h = json.load(open(path, encoding="utf-8"))
        if not isinstance(h, list):
            h = []
    except (OSError, ValueError):
        h = []
    if not h or h[-1].get("week") != wk:
        h.append({"week": wk, "proven": proven, "tool_ok": tool_ok})
    else:
        h[-1].update(proven=proven, tool_ok=tool_ok)
    try:
        # never create Claude/logs: a project without the kit (a Fab product) must not get a Claude/ folder from a script run in its folder
        if os.path.isdir(os.path.dirname(path)):
            json.dump(h[-60:], open(path, "w", encoding="utf-8", newline="\n"))
    except OSError:
        pass
    return h[-7:]


def current_uefn():
    """The UEFN build of the saved map (e.g. "6.0.0-61568780"), "" when there is no map."""
    try:
        import toolset_diff as _tdd
        return str(json.load(open(os.path.join(_tdd.default_dir(), "latest.json"), encoding="utf-8")).get("uefn_version") or "")
    except Exception:
        return ""


def progress(ledger=None, recipes_path=None, history=None, tools=None):
    """Counts for the Console (UEFN MCP map): recipes per status, per area, and the weekly history. Never raises; {} when there is no recipes file."""
    try:
        recipes = load_recipes(recipes_path)
        if not recipes:
            return {}
        led = ledger or os.path.join("Claude", "logs", "explore-ledger.jsonl")
        merged = merge(recipes, evidence_from_ledger(led))
        stale_keys = []
        try:   # a recipe whose tool Epic changed or removed since the last replay is not proven any more: it goes to "replay"
            since = ""
            try:
                since = json.load(open(os.path.join(os.path.dirname(os.path.abspath(led)), "recipes-retest.json"), encoding="utf-8")).get("date", "")
            except (OSError, ValueError):
                pass
            stale_keys = [x[0] for x in stale(recipes, map_changes(), since)]
        except Exception:
            pass
        args_changed = {}
        try:   # a recipe that sends argument names the tool no longer has: replay (or migrate with tools/migrate_recipe_args.py)
            import toolset_diff as _tdd
            mp = json.load(open(os.path.join(_tdd.default_dir(), "latest.json"), encoding="utf-8")).get("tools", {})
            args_changed = arg_check(recipes, mp)
            stale_keys = sorted(set(stale_keys) | set(args_changed))
        except Exception:
            pass
        mapped = None
        try:   # MCP-1B: recipes_map.py listed the recipes that must be replayed (arguments changed, tool gone, ambiguous); it never ran or fixed them
            rj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(led)), "recipes-replay.json"), encoding="utf-8"))
            listed = [k for k in (rj.get("entries") or {}) if k in recipes]
            if listed:
                stale_keys = sorted(set(stale_keys) | set(listed))
            mapped = {k: (rj.get("counts") or {}).get(k) for k in ("unchanged", "renamed", "args_changed", "gone", "ambiguous", "not_read", "contrast", "to_replay")}
        except (OSError, ValueError, AttributeError):
            pass
        for k in stale_keys:
            if k in merged and merged[k]["status"] not in ("note", "avoid"):
                merged[k]["status"] = "replay"
        cur = current_uefn()
        try:   # MCP-1C: proven means the same call form worked on THIS UEFN build; a proof from an earlier build (or one with no build recorded) is "earlier": replay it here
            here = merge(recipes, evidence_from_ledger(led, cur)) if cur else {}
        except Exception:
            here = {}
        for k, v in merged.items():
            if v["status"] == "proven" and not (here.get(k) or {}).get("ok"):
                v["earlier"] = True
        n = {"proven": 0, "earlier": 0, "tool-ok": 0, "unverified": 0, "replay": 0}
        for v in merged.values():
            st = _final(v) if v["status"] not in ("note", "avoid") else v["status"]
            if st == "proven" and v.get("earlier"):
                st = "earlier"
            n[st] = n.get(st, 0) + 1
        total = len(merged) - n.get("note", 0) - n.get("avoid", 0)
        out = {"total": total, "notes": n.get("note", 0), "avoid": n.get("avoid", 0), "proven": n["proven"], "earlier": n["earlier"], "uefn": cur, "tool_ok": n["tool-ok"], "unverified": n["unverified"],
               "replay": n["replay"], "failed": n["replay"],  # one number: failed (and not worked since) or tool changed/removed; "failed" is kept for older pages
                "proven_pct": round(100.0 * n["proven"] / max(1, total), 1),
               "areas": _areas(merged), "args_changed": len(args_changed)}
        if mapped:
            out["mapped"] = mapped
        if tools:
            out["tools_covered"], out["tools_proven"] = tool_coverage(merged, tools)
            try:
                import toolset_diff as _td
                tp = os.path.join(_td.default_dir(), "tests.json")
                tests = json.load(open(tp, encoding="utf-8")).get("results", {}) if os.path.isfile(tp) else {}
            except Exception:
                tests = {}
            out["tool_states"] = tool_states(merged, tools, stale_keys, tests, ledger_ok_tools(led))
        hp = history or os.path.join(os.path.dirname(led), "recipes-history.json")
        out["history"] = _history(hp, n["proven"] + n["earlier"], n["tool-ok"])   # the weekly line keeps its old meaning: proven on any build
        return out
    except Exception:
        return {}


def ledger_paths(extra=()):
    """Every explore ledger on this computer: the projects registered with the kit (maps and Fab products), the Fab lab folders, and `extra`
    (also UEFN_MCP_LEDGERS, a path list). Only files that exist."""
    home = os.path.expanduser("~")
    out = [x for x in extra if x]
    out += [x for x in os.environ.get("UEFN_MCP_LEDGERS", "").split(os.pathsep) if x]
    try:
        with open(os.path.join(home, ".claude", "kit-projects.json"), encoding="utf-8") as f:
            for path in json.load(f):
                for sub in ("", "Content"):
                    out.append(os.path.join(path, sub, "Claude", "logs", "explore-ledger.jsonl"))
    except (OSError, ValueError, TypeError):
        pass
    lab = os.environ.get("UEFN_FAB_LAB_DIR") or os.path.join(home, ".claude", "fab-lab")
    try:
        for d in os.listdir(lab):
            out.append(os.path.join(lab, d, "Claude", "logs", "explore-ledger.jsonl"))
    except OSError:
        pass
    seen, res = set(), []
    for x in out:
        k = os.path.normcase(os.path.abspath(x))
        if k not in seen and os.path.isfile(x):
            seen.add(k)
            res.append(x)
    return res


def store_path():
    return os.environ.get("UEFN_MCP_EVIDENCE") or os.path.join(os.path.expanduser("~"), ".claude", "mcp-evidence.json")


def load_store():
    """What your work proved, kept in YOUR profile (~/.claude/mcp-evidence.json), so deleting a project from the disk loses nothing:
    {"proven": {"toolset/tool": ["<call form>", ...]}}. Only the names of the argument fields, never values, paths or project names."""
    try:
        with open(store_path(), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("proven"), dict):
            return d
    except (OSError, ValueError):
        pass
    return {"proven": {}}


def _save_store(d):
    p = store_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=1, sort_keys=True)
    os.replace(tmp, p)


def note_ok(tool, f, store=None):
    """Remember that call form `f` of `tool` worked (real work or a replay). Idempotent: reading the same call twice changes nothing."""
    d = store if store is not None else load_store()
    forms = d["proven"].setdefault(tool, [])
    if f in forms:
        return False
    forms.append(f)
    if store is None:
        _save_store(d)
    return True


def sync(paths=None):
    """Move into the store what the ledgers still on disk prove (first run: everything that exists; later: what is new). Safe to repeat."""
    d = load_store()
    changed = False
    for p in (paths if paths is not None else ledger_paths()):
        for tool, forms in evidence_from_ledger(p).items():
            for f, v in forms.items():
                if v[0] and note_ok(tool, f, d):
                    changed = True
    if changed:
        _save_store(d)
    return d


def store_evidence(d=None):
    """The store in the shape merge() reads."""
    d = d if d is not None else load_store()
    return {tool: {f: [1, 0, ""] for f in forms} for tool, forms in d["proven"].items()}


def all_evidence(paths, uefn=None, by=None):
    """The evidence of several ledgers added together (same shape as evidence_from_ledger)."""
    tot = {}
    for p in paths:
        for tool, forms in evidence_from_ledger(p, uefn, by).items():
            for f, v in forms.items():
                slot = tot.setdefault(tool, {}).setdefault(f, [0, 0, ""])
                slot[0] += v[0]
                slot[1] += v[1]
                slot[2] = v[2] or slot[2]
    return tot


def pending(tools=None, recipes_path=None, extra_ledgers=(), changes=None):
    """What you know that the kit does not yet: recipes proven by YOUR work (any project of this computer) that the installed kit still has as
    not proven, recipes whose tool Epic changed or removed, and tools of your UEFN the kit has never heard of. Never raises."""
    out = {"proven_local": [], "stale": 0, "new_tools": [], "ledgers": 0}
    try:
        recipes = load_recipes(recipes_path)
        paths = ledger_paths(extra_ledgers)
        out["ledgers"] = len(paths)
        merged = merge(recipes, store_evidence(sync(paths)))   # the store, not only the ledgers: a project deleted from the disk still counts
        out["proven_local"] = sorted(k for k, v in merged.items() if v["status"] == "proven" and recipes[k].get("status") != "proven")
        try:
            since = ""
            try:
                since = json.load(open(os.path.join("Claude", "logs", "recipes-retest.json"), encoding="utf-8")).get("date", "")
            except (OSError, ValueError):
                pass
            out["stale"] = len(stale(recipes, changes if changes is not None else map_changes(), since))
        except Exception:
            pass
        if tools:
            import mcp_map
            known = set(mcp_map.lab_known())
            try:
                import toolset_diff
                known |= {v for k, v in toolset_diff.names_43().items() if k in known}   # the same tools under their 43.00 names are not new
            except Exception:
                pass
            out["new_tools"] = sorted(t for t in tools if t not in known)
    except Exception:
        pass
    return out


def map_changes(d=None):
    """Rows of changes.jsonl (the MCP map's history): [{date, uefn, state, added, removed, changed}]."""
    import toolset_diff as td
    p = os.path.join(d or td.default_dir(), "changes.jsonl")
    rows = []
    try:
        for l in open(p, encoding="utf-8"):
            try:
                rows.append(json.loads(l))
            except ValueError:
                pass
    except OSError:
        pass
    return rows


def stale(recipes, rows, since=""):
    """[(recipe key, why, date, uefn)]: recipes that use a tool changed or removed since `since` (YYYY-MM-DD, exclusive).
    A changed description does not prove the recipe broke: it means it must be replayed before it is trusted again."""
    out = []
    try:
        import toolset_diff
        table = toolset_diff.names_43()
    except Exception:
        table = {}
    for r in rows:
        if r.get("state") != "changed" or (since and str(r.get("date", "")) <= since):
            continue
        gone, chg = set(r.get("removed") or []), set(r.get("changed") or [])
        moved = {p[0]: p[1] for p in (r.get("renamed") or []) if isinstance(p, (list, tuple)) and len(p) == 2}
        for key in recipes:
            if is_note(key):
                continue
            tool = key.split("#")[0]
            new = moved.get(tool) or (table.get(tool) if tool in gone else None)
            if new:   # only the name moved: the recipe stays valid (carried) unless the tool itself was reworded or its signature changed
                if new in chg:
                    out.append((key, "tool changed", r.get("date", ""), r.get("uefn", "")))
                continue
            if tool in gone:
                out.append((key, "tool removed", r.get("date", ""), r.get("uefn", "")))
            elif tool in chg:
                out.append((key, "tool changed", r.get("date", ""), r.get("uefn", "")))
    seen, res = set(), []
    for x in out:
        if x[0] not in seen:
            seen.add(x[0])
            res.append(x)
    return res


def export(merged):
    """Counts per recipe key, nothing else: no arguments, no paths, no project names."""
    return {"kind": "mcp-recipes-evidence", "recipes": {k: {"ok": v["ok"], "failed": v["failed"], "last_failure": v["last_failure"]}
                                                       for k, v in merged.items() if v["ok"] or v["failed"]}}


def apply(recipes, evidence, min_ok=1):
    changed = 0
    for k, v in (evidence.get("recipes") or {}).items():
        if k in recipes and v.get("ok", 0) >= min_ok and recipes[k].get("status") != "proven":
            recipes[k]["status"] = "proven"
            changed += 1
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ledger", default=os.path.join("Claude", "logs", "explore-ledger.jsonl"))
    ap.add_argument("--recipes", default=None)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--export", metavar="OUT")
    ap.add_argument("--apply", metavar="EVIDENCE")
    ap.add_argument("--todo", action="store_true")
    ap.add_argument("--gap", action="store_true")
    ap.add_argument("--stale", action="store_true")
    ap.add_argument("--retested", action="store_true")
    ap.add_argument("--area", default=None)
    ap.add_argument("--write", action="store_true", help="with --apply: write the recipes file (else just count)")
    ap.add_argument("--min-ok", type=int, default=1)
    a = ap.parse_args(argv)
    recipes = load_recipes(a.recipes)
    if a.apply:
        n = apply(recipes, json.load(open(a.apply, encoding="utf-8")), a.min_ok)
        if a.write:
            json.dump(recipes, open(a.recipes or RECIPES, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)
        print("%d recipe(s) %s proven" % (n, "set to" if a.write else "would become"))
        return 0
    if a.stale or a.retested:
        stamp = os.path.join(os.path.dirname(os.path.abspath(a.ledger)), "recipes-retest.json")
        try:
            since = json.load(open(stamp, encoding="utf-8")).get("date", "")
        except (OSError, ValueError):
            since = ""
        if a.retested:
            os.makedirs(os.path.dirname(stamp), exist_ok=True)
            json.dump({"date": time.strftime("%Y-%m-%d")}, open(stamp, "w", encoding="utf-8"))
            print("stamped: only changes after today are listed from now on")
            return 0
        rows = stale(recipes, map_changes(), since)
        if not rows:
            print("no recipe uses a tool that changed%s since the last retest%s" % ("" if map_changes() else " (no MCP map history yet: it is saved at session start)", (" (" + since + ")") if since else ""))
            return 0
        print("recipes to replay again (%d): the tool changed in a newer UEFN. Replay with the lab guard, then run --retested." % len(rows))
        for key, why, date, uefn in rows:
            print("%s | %s | %s %s" % (key, why, date, ("UEFN " + uefn) if uefn else ""))
        return 1
    merged = merge(recipes, evidence_from_ledger(a.ledger))
    if a.gap:
        try:
            kt = json.load(open(os.path.join(HERE, "mcp-known-tools.json"), encoding="utf-8-sig")).get("tools", {})
        except (OSError, ValueError):
            kt = {}
        rows = gap(merged, kt, a.ledger, a.area)
        print("tools that answered but have no recipe: %d" % len(rows))
        for ar, name, args in rows:
            print("%s | %s | %s" % (ar, name, args))
        return 0
    if a.todo:
        rows = todo(merged, a.area)
        skipped = sum(1 for v in merged.values() if v["status"] == "proven")
        print("to replay: %d (skipping %d proven)" % (len(rows), skipped))
        for ar, key, st in rows:
            print("%s | %s | %s" % (ar, key, st))
        return 0
    if a.export:
        json.dump(export(merged), open(a.export, "w", encoding="utf-8", newline="\n"), indent=1)
    out = os.path.join(os.path.dirname(os.path.abspath(a.ledger)), "recipes-evidence.json")
    try:
        json.dump(merged, open(out, "w", encoding="utf-8", newline="\n"), indent=0)
    except OSError:
        pass
    print(report(merged))
    return 0


if __name__ == "__main__":
    sys.exit(main())
