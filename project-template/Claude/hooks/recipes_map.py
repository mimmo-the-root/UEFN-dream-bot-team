#!/usr/bin/env python3
"""MCP-1B: hook the recipes to the map of the gateway. Reads and compares only: nothing is executed and no tool that writes is called.

For each recipe it finds the tool in the saved map (toolset_name + tool_name), says which accessMode the server declares for it, and compares
the recipe's argument names with the tool's schema. Schemas come from describe_tools (a read) for the tools the recipes use, never for all of them.

  python Claude/hooks/recipes_map.py --report [--project DIR] [--recipes FILE] [--offline]
        counts + Claude/logs/recipes-to-replay.md and recipes-replay.json (the page reads the json)
  python Claude/hooks/recipes_map.py --apply  [--project DIR] [--recipes FILE]
        the same, then backs up the recipes and the registry first and gives the renamed recipes their new key

How a recipe is matched (no guessing):
  same         the key is a tool of the map                                       -> unchanged name
  module+tool  the toolset is now "Module.Class": same module, same tool name     -> renamed, only when one tool fits
  names table  the shipped 43.00 table (mcp-names-43.json) gives the module/tool   -> same rule
  tool name    the same tool name in another toolset, accepted only when exactly one candidate takes every argument the recipe sends
More than one candidate that fits = "ambiguous" (listed, not renamed). No candidate = "gone".
The registry of what is proven (explore ledger, evidence store, each recipe's status) is never changed, and nothing is marked proven here.
"""
import argparse, collections, datetime, json, os, re, shutil, sys, time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolset_diff as td  # noqa: E402
import recipes_status as rs  # noqa: E402

BATCH = 40
NORM = lambda x: re.sub(r"[_\W]", "", str(x)).lower()


def _split(key):
    base = key.split("#")[0]
    ts, _, tool = base.partition("/")
    return base, ts, tool, key[len(base):]   # base, toolset, tool, "#variant" or ""


def indexes(map_tools):
    by_mod, by_short = collections.defaultdict(list), collections.defaultdict(list)
    for k in map_tools:
        _, ts, tool, _v = _split(k)
        by_mod[(ts.split(".")[0], tool)].append(k)
        by_short[tool].append(k)
    return by_mod, by_short


def candidates(key, map_tools, table, idx):
    """([map keys], how) for one recipe key. how: same | module+tool | names table | tool name | none."""
    by_mod, by_short = idx
    base, ts, tool, _v = _split(key)
    if base in map_tools:
        return [base], "same"
    h = by_mod.get((ts.split(".")[0], tool), [])
    if h:
        return list(h), "module+tool"
    flat = table.get(base)
    if flat:
        mod, _, t = flat.partition("/")
        h = by_mod.get((mod.split(".")[0], t), [])
        if h:
            return list(h), "names table"
    h = by_short.get(tool, []) or by_short.get(td.short(tool), [])
    return list(h), ("tool name" if h else "none")


def dotted(map_key):
    base, ts, tool, _v = _split(map_key)
    return ts + "." + tool


def fetch_schemas(client, map_keys, log=None, tries=3):
    """({map key: {"props", "required", "mode"}}, [map keys with no schema]) through describe_tools (a read), BATCH tools per request.
    A batch that fails is asked again on a fresh connection; tools still without a schema are returned so nothing is decided on partial data."""
    out, missing, keys = {}, [], sorted(set(map_keys))
    for i in range(0, len(keys), BATCH):
        part = keys[i:i + BATCH]
        names = {dotted(k): k for k in part}
        reply, err = None, ""
        for attempt in range(tries):
            try:
                reply = json.loads(client.call("describe_tools", {"tool_names": list(names)}))
                break
            except Exception as ex:  # noqa: BLE001 - connection reset, odd reply: ask again
                err = str(ex)[:120] or type(ex).__name__
                time.sleep(1.0 + attempt)
                try:
                    client.sid = None
                    client.start()
                except Exception:  # noqa: BLE001
                    pass
        if reply is None:
            if log:
                log("describe_tools failed for %d tools after %d tries: %s" % (len(part), tries, err))
            missing += part
            continue
        for name, t in (reply.get("tools") or {}).items():
            sch = t.get("inputSchema") or {}
            out[names.get(name, name)] = {"props": list((sch.get("properties") or {}).keys()), "required": list(sch.get("required") or []),
                                          "mode": (t.get("annotations") or {}).get("accessMode", "")}
        missing += [k for k in part if k not in out]
    return out, missing


def recipe_args(rec):
    a = rec.get("args43") if isinstance(rec.get("args43"), dict) else rec.get("args")
    return list(a) if isinstance(a, dict) else []


def missing_args(args, props):
    norm = {NORM(p) for p in props}
    return [a for a in args if a not in props and NORM(a) not in norm]


def classify(recipes, map_tools, schemas=None, table=None):
    """One row per recipe that is a tool call (notes are skipped): {key, state, new_key, how, mode, contrast, missing, candidates}.
    state: unchanged | renamed | args_changed | gone | ambiguous."""
    table = table if table is not None else td.names_43()
    idx = indexes(map_tools)
    rows = []
    for key, rec in recipes.items():
        if rs.is_note(key) or not isinstance(rec, dict):
            continue
        cands, how = candidates(key, map_tools, table, idx)
        args = recipe_args(rec)
        row = {"key": key, "how": how, "new_key": None, "state": "gone", "missing": [], "candidates": cands[:4], "mode": "", "contrast": False}
        fit = None
        if schemas is not None and cands:
            known = [c for c in cands if c in schemas]
            ok = [c for c in known if not missing_args(args, schemas[c]["props"])]
            if how == "tool name":   # a different toolset: the signature is the only evidence the tool is the same one
                fit = ok[0] if len(ok) == 1 else None
                row["state"] = "gone" if not ok else "ambiguous" if len(ok) > 1 else "x"
            elif len(cands) == 1:
                fit = cands[0]
            elif len(ok) == 1:
                fit = ok[0]
            else:
                row["state"] = "ambiguous"
        elif schemas is None and len(cands) == 1 and how != "tool name":
            fit = cands[0]
        if not fit and cands and row["state"] == "gone" and how != "tool name":
            row["state"] = "ambiguous"   # several tools could be the one and nothing tells them apart
        if fit:
            _b, _ts, _t, var = _split(key)
            nb = _split(fit)[0]
            row["new_key"] = nb + var
            ent = map_tools.get(fit) or {}
            row["mode"], row["contrast"] = ent.get("a", ""), bool(ent.get("c"))
            row["missing"] = missing_args(args, schemas[fit]["props"]) if schemas and fit in schemas else []
            if row["missing"]:
                row["state"] = "args_changed"
            else:
                row["state"] = "unchanged" if row["new_key"] == key else "renamed"
        rows.append(row)
    return rows


def counts(rows, recipes=None):
    c = collections.Counter(r["state"] for r in rows)
    out = {"recipes": len(rows), "unchanged": c["unchanged"], "renamed": c["renamed"], "args_changed": c["args_changed"], "gone": c["gone"], "ambiguous": c["ambiguous"]}
    res = [r for r in rows if r["new_key"]]
    out["resolved"] = len(res)
    out["mode"] = dict(collections.Counter(r["mode"] or "?" for r in res))
    out["not_read"] = sum(1 for r in res if r["mode"] != "read")
    out["contrast"] = sum(1 for r in res if r["contrast"])
    out["write_or_execute_or_contrast"] = sum(1 for r in res if r["mode"] in ("write", "execute") or r["contrast"])
    out["to_replay"] = out["args_changed"] + out["gone"] + out["ambiguous"]
    return out


def apply_renames(recipes, rows):
    """Give the renamed recipes their new key (order kept). A key that would collide with another recipe is left alone. Returns (new dict, renamed n, collisions [(old, new)])."""
    mapping, taken, collisions = {}, set(recipes), []
    for r in rows:
        if r["new_key"] and r["new_key"] != r["key"] and r["state"] in ("renamed", "args_changed"):
            if r["new_key"] in taken or r["new_key"] in mapping.values():
                collisions.append((r["key"], r["new_key"]))
                r["collision"] = True
            else:
                mapping[r["key"]] = r["new_key"]
    gone = {r["key"] for r in rows if r["state"] == "gone"}   # owner 2026-12-29: a tool that is not there any more leaves the recipes; back = new
    out = {mapping.get(k, k): v for k, v in recipes.items() if k not in gone}
    return out, len(mapping), collisions


def write_logs(logdir, rows, cnt, mapping_applied):
    """recipes-replay.json (the console reads it) and recipes-to-replay.md. A recipe whose new name was already taken keeps its old key and is
    listed apart: it is not a failure, so it is not marked to replay."""
    os.makedirs(logdir, exist_ok=True)
    final, kept = {}, []
    for r in rows:
        if r.get("collision"):
            kept.append(r)
        elif r["state"] in ("args_changed", "gone", "ambiguous") and not (mapping_applied and r["state"] == "gone"):
            key = r["new_key"] if (mapping_applied and r["new_key"]) else r["key"]
            why = {"args_changed": "arguments changed", "gone": "tool gone", "ambiguous": "ambiguous"}[r["state"]]
            final[key] = {"why": why, "was": r["key"], "missing_arguments": r["missing"], "candidates": r["candidates"] if r["state"] in ("gone", "ambiguous") else []}
    cnt["name_taken"] = len(kept)
    removed = sorted(r["key"] for r in rows if mapping_applied and r["state"] == "gone")
    cnt["removed"] = len(removed)
    json.dump({"date": time.strftime("%Y-%m-%d"), "counts": cnt, "entries": final}, open(os.path.join(logdir, "recipes-replay.json"), "w", encoding="utf-8"), indent=1)
    L = ["# Recipes to replay (MCP-1B)", "", "Made %s by recipes_map.py. Nothing here was corrected, run or marked proven." % time.strftime("%Y-%m-%d"), "",
         "%d recipes: %d unchanged, %d renamed, %d with arguments changed, %d with the tool gone, %d ambiguous. %d to replay." % (
             cnt["recipes"], cnt["unchanged"], cnt["renamed"], cnt["args_changed"], cnt["gone"], cnt["ambiguous"], cnt["to_replay"]), "",
         "| Recipe | Why | Arguments the tool no longer has | Candidates |", "|---|---|---|---|"]
    for k, v in sorted(final.items()):
        L.append("| %s | %s | %s | %s |" % (k, v["why"], ", ".join(v["missing_arguments"]) or "-", ", ".join(v["candidates"]) or "-"))
    if kept:
        L += ["", "## Not renamed: the new name was already taken by another recipe (%d)" % len(kept), "", "They are not failures and are not in the replay count.", "",
              "| Recipe (kept) | Would be |", "|---|---|"] + ["| %s | %s |" % (r["key"], r["new_key"]) for r in sorted(kept, key=lambda r: r["key"])]
    if removed:
        L += ["", "## Removed: the tool is not there any more (%d)" % len(removed), "", "The backup of the recipes keeps them.", ""] + ["- %s" % k for k in removed]
    open(os.path.join(logdir, "recipes-to-replay.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    return len(final)


def backup(paths, dest):
    os.makedirs(dest, exist_ok=True)
    done = []
    for p in paths:
        if p and os.path.isfile(p):
            shutil.copy2(p, os.path.join(dest, os.path.basename(p)))
            done.append(os.path.basename(p))
    return done


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--project", default=os.getcwd())
    ap.add_argument("--recipes")
    ap.add_argument("--dir", help="map folder (default: the kit's)")
    ap.add_argument("--offline", action="store_true", help="no describe_tools: names only, arguments are not compared")
    a = ap.parse_args(argv)
    if not (a.report or a.apply):
        ap.error("--report or --apply")
    rpath = a.recipes or next((p for p in rs.DEFAULT_RECIPES if p and os.path.isfile(p)), None)
    if not rpath:
        print(json.dumps({"state": "no_recipes"}))
        return 2
    recipes = json.load(open(rpath, encoding="utf-8"))
    mdir = a.dir or td.default_dir()
    map_tools = json.load(open(os.path.join(mdir, "latest.json"), encoding="utf-8"))["tools"]
    table = td.names_43()
    schemas, no_schema = None, []
    if not a.offline:
        import mcp_map
        client = mcp_map.Client(mcp_map.find_url(a.project), 60.0)
        try:
            client.start()
            first = classify(recipes, map_tools, None, table)   # who could be the tool: only those get a schema
            need = {c for r in first for c in candidates(r["key"], map_tools, table, indexes(map_tools))[0]}
            schemas, no_schema = fetch_schemas(client, need, lambda m: sys.stderr.write(_msg("recipes_map.recipes_map") % m))
        except (mcp_map.Unreachable, mcp_map.Odd, mcp_map.ToolError) as ex:
            print(json.dumps({"state": "not_reachable", "message": str(ex)[:160]}))
            return 2
    rows = classify(recipes, map_tools, schemas, table)
    cnt = counts(rows)
    cnt["schemas_read"] = len(schemas) if schemas is not None else 0
    cnt["schemas_missing"] = len(no_schema)
    if a.apply and (no_schema or schemas is None):
        cnt.update(state="not_applied", message="schemas are missing for %d tools (or --offline): nothing was written; run again" % len(no_schema))
        print(json.dumps(cnt, ensure_ascii=True))
        return 3
    logdir = os.path.join(a.project, "Claude", "logs")
    applied = False
    if a.apply:
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        dest = os.path.join(logdir, "recipes-backup-" + stamp)
        led = os.path.join(logdir, "explore-ledger.jsonl")
        reg = [rpath, led, os.path.join(logdir, "recipes-evidence.json"), os.path.join(logdir, "recipes-history.json"), rs.store_path() if hasattr(rs, "store_path") else None]
        cnt["backup"] = {"folder": dest, "files": backup(reg, dest)}
        new, n, coll = apply_renames(recipes, rows)
        raw = open(rpath, "rb").read()   # same layout as the file had: indent 2, its own line ends, no trailing newline added
        text = json.dumps(new, indent=2, ensure_ascii=True)
        if b"\r\n" in raw:
            text = text.replace("\n", "\r\n")
        if raw.endswith(b"\n"):
            text += "\r\n" if b"\r\n" in raw else "\n"
        tmp = rpath + ".tmp"
        open(tmp, "wb").write(text.encode("utf-8"))
        os.replace(tmp, rpath)
        cnt["renamed_written"], cnt["collisions"], applied = n, len(coll), True
    cnt["to_replay_listed"] = write_logs(logdir, rows, cnt, applied)
    cnt["list"] = os.path.join(logdir, "recipes-to-replay.md")
    print(json.dumps(cnt, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
