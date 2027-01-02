#!/usr/bin/env python3
"""mcp_preflight.py - local pre-flight and retry brake before a UEFN MCP call.

Checks required args from mcp-required-args.json (built from the server input schemas, current tool names), refuses locally with
ONE correction line (<=200 chars) instead of a server schema echo, and blocks the same call
with the same arguments after a rejection. No network. Never fails loudly.
"""
import json, os, re, sys, time, hashlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mcp_names as N  # noqa: E402

REQ_FILE = os.path.join(HERE, "mcp-required-args.json")
HINTS_FILE = os.path.join(HERE, "mcp-rejection-hints.json")
RECIPES_FILE = os.path.join(HERE, "..", "..", "..", "user-level-skills", "mcp-tool-contracts", "references", "areas", "recipes.json")
STATE_FILE = os.path.join(HERE, "..", "logs", "mcp-preflight-state.json")
MAX_LINE = 200
TTL = 24 * 3600
MAX_KEYS = 4000
BRAKE = "MCP retry brake"
# T-1069: what a compile answers depends on the files on disk, not on its arguments: an identical call after a fix is the right one
COMPILE_TOOLS = ("buildall", "compile", "recompile", "compilewidgetblueprint")
MARK = 2  # marks written before "call again" answers stopped counting (no v) are ignored

_req = None
_rec = None
_hints = None


def _load_json(path, default):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default


def req_map():
    global _req
    if _req is None:
        _req = _load_json(REQ_FILE, {})
    return _req


def hint_req_map():
    global _hints
    if _hints is None:
        _hints = {}
        data = _load_json(HINTS_FILE, {})
        if isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, list):
                    _hints[str(k)] = [str(x) for x in v if isinstance(x, str)]
    return _hints


def recipe_req_map():
    global _rec
    if _rec is None:
        _rec = {}
        data = _load_json(RECIPES_FILE, {})
        if isinstance(data, dict):
            for key, rec in data.items():
                if not isinstance(rec, dict):
                    continue
                args = rec.get("args")
                if not isinstance(args, dict):
                    continue
                base = str(key).split("#", 1)[0]
                _rec.setdefault(base, sorted(args.keys()))
    return _rec


def _lookup(table, toolset, tool, full):
    if not isinstance(table, dict):
        return None
    candidates = []
    if full:
        candidates.append(full)
    if toolset and tool:
        candidates.append(toolset + "." + tool)
        candidates.append(toolset + "/" + tool)
    if tool:
        candidates.append(tool)
    for c in candidates:
        if c in table:
            return table[c]
    # normalized exact/suffix match only when candidate includes a separator or equals full tool name
    want_full = [N.norm(c) for c in candidates if c]
    want_short = N.norm(tool) if tool else ""
    for k, v in table.items():
        nk = N.norm(str(k))
        for w in want_full:
            if not w:
                continue
            if nk == w:
                return v
            # only accept suffix when w contains toolset boundary (has / . or _toolset) or equals short tool AND nk also ends at boundary
            has_sep = any(ch in w for ch in "./")
            if has_sep and (nk.endswith(w) and (len(nk) == len(w) or not nk[-len(w)-1].isalnum())):
                return v
        if want_short and nk == want_short:
            return v
    return None


def _lookup_schema(table, toolset, tool, full):
    """T-735: the required-args table is keyed by the CURRENT full tool name taken from the server schemas. Exact match only (plus the same
    name with other separators or case): a short name or a suffix must never borrow another tool's arguments. None = no schema known."""
    if not isinstance(table, dict):
        return None
    candidates = [c for c in (full, (toolset + "." + tool) if toolset and tool else "", (toolset + "/" + tool) if toolset and tool else "") if c]
    for c in candidates:
        if c in table:
            return table[c]
    want = {N.norm(c) for c in candidates}
    for k, v in table.items():
        if N.norm(str(k)) in want:
            return v
    return None


def required_for(call):
    """(required argument names, hints, schema_known). The names come from the server's input schemas only; not from the recipes or the
    old hint file. A tool without a schema entry is let through (schema_known False)."""
    hit = _lookup_schema(req_map(), str(call.get("toolset") or ""), str(call.get("tool") or ""), str(call.get("full") or ""))
    if not isinstance(hit, dict):
        return [], {}, False
    req = [str(x) for x in (hit.get("r") or []) if isinstance(x, str)]
    h = hit.get("h")
    return req, (h if isinstance(h, dict) else {}), True


def note_no_schema(call):
    """The pre-flight let a call through only because no schema is known for it: one line per tool and day in logs/mcp-preflight-ledger.jsonl."""
    try:
        name = str(call.get("full") or ((call.get("toolset") or "") + "." + (call.get("tool") or "")))
        state = _load_state()
        seen = state.setdefault("no_schema", {})
        now = time.time()
        if now - float(seen.get(name, 0) or 0) < TTL:
            return
        seen[name] = now
        _save_state(state)
        path = os.environ.get("UEFN_MCP_PREFLIGHT_LEDGER")
        if not path:
            if os.path.basename(os.path.dirname(os.path.dirname(HERE))) == "project-template":
                return   # running from the kit's own template folder (tests): never write into what ships
            path = os.path.join(HERE, "..", "logs", "mcp-preflight-ledger.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": int(now), "tool": name, "note": "no input schema known: call passed the pre-flight unchecked"}) + "\n")
    except Exception:
        pass


_map = None


def map_entry(call):
    """T-1014: what autodiscovery (mcp_map.py) saved about this tool, {} when it is not in the map. The map follows the open editor."""
    global _map
    if _map is None:
        d = os.environ.get("UEFN_KIT_MCP_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "skills", "mcp-tool-contracts", "references", "map")
        _map = _load_json(os.path.join(d, "latest.json"), {}).get("tools") or {}
    hit = _lookup_schema(_map, str(call.get("toolset") or ""), str(call.get("tool") or ""), str(call.get("full") or ""))
    return hit if isinstance(hit, dict) else {}


def wrong_names(args, entry, tool):
    """Refusal for argument names the tool does not have, nested one level; "" when fine or not known."""
    names = entry.get("pn")
    if not isinstance(names, list) or len(names) >= 40 or not isinstance(args, dict):
        return ""
    bad = [k for k in args if k not in names]
    valid = names
    if not bad:
        for a, sub in (entry.get("nn") or {}).items():
            v = args.get(a)
            if isinstance(v, dict) and len(sub) < 40:
                bad = ["%s.%s" % (a, k) for k in v if k not in sub]
                if bad:
                    valid = ["%s.%s" % (a, k) for k in sub]
                    break
    if not bad:
        return ""
    msg = "MCP preflight: %s has no %s. Valid: %s" % (tool, ",".join(bad[:3]), ", ".join(valid) or "none")
    return msg[:MAX_LINE - 40] + " (UEFN changed? mcp_map.py --check)"


def missing_required(args, req):
    if not isinstance(args, dict):
        return list(req)
    return [k for k in req if k not in args]


def _fmt_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return str(v)
    if isinstance(v, str):
        if len(v) > 24:
            v = v[:21] + "..."
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[]"
    if isinstance(v, dict):
        return "{}"
    return json.dumps(v, ensure_ascii=False)


def correction_line(tool, missing, hints):
    short = str(tool).rsplit(".", 1)[-1].rsplit("/", 1)[-1]
    parts = []
    for k in missing[:4]:
        hv = hints.get(k, "<%s>" % k) if isinstance(hints, dict) else "<%s>" % k
        parts.append("%s=%s" % (k, _fmt_val(hv)))
    more = "" if len(missing) <= 4 else " (+%d)" % (len(missing) - 4)
    msg = "MCP preflight: %s missing %s; add %s%s" % (short, ",".join(missing[:4]) + more, ", ".join(parts), more)
    if len(msg) > MAX_LINE:
        msg = msg[: MAX_LINE - 3] + "..."
    return msg


def _state_path():
    p = os.environ.get("UEFN_MCP_PREFLIGHT_STATE")
    if p:
        return p
    if os.environ.get("UEFN_KIT_NO_CONSOLE") == "1":
        # test runs: isolate by process so existing tests aren't polluted by brake state
        return os.path.join(tempfile.gettempdir(), "uefn-mcp-preflight-test-%d.json" % os.getpid())
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    hid = hashlib.sha1(os.path.abspath(root).lower().encode("utf-8", errors="replace")).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), "uefn-mcp-preflight-" + hid + ".json")


def _load_state():
    path = _state_path()
    try:
        with open(path, encoding="utf-8-sig") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {"rejected": {}}
    except Exception:
        return {"rejected": {}}


def _save_state(state):
    path = _state_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".pf-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, path)
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def _prune_map(m, now):
    if not isinstance(m, dict):
        return {}
    dead = [k for k, v in m.items() if not isinstance(v, dict) or now - float(v.get("ts", 0) or 0) > TTL]
    for k in dead:
        m.pop(k, None)
    if len(m) > MAX_KEYS:
        for k in sorted(m.keys(), key=lambda x: float(m[x].get("ts", 0) or 0))[: len(m) - MAX_KEYS]:
            m.pop(k, None)
    return m


def _prune(state, now):
    state["rejected"] = _prune_map(state.get("rejected"), now)
    state["tool_rejected"] = _prune_map(state.get("tool_rejected"), now)


def call_key(call):
    tool = str(call.get("full") or (str(call.get("toolset", "")) + "/" + str(call.get("tool", ""))))
    args = call.get("args")
    try:
        blob = json.dumps(args, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    except Exception:
        blob = str(args)
    h = hashlib.sha1(blob.encode("utf-8", errors="replace")).hexdigest()[:16]
    return tool + "|" + h


DISCOVERY = ("list_toolsets", "describe_toolsets", "describe_tools")


def tool_key(call):
    return str(call.get("full") or (str(call.get("toolset", "")) + "/" + str(call.get("tool", ""))))


def is_compile(call):
    """True for a compile call, direct or inside a script."""
    name = str(call.get("tool") or call.get("full") or "").rsplit(".", 1)[-1].rsplit("/", 1)[-1]
    if N.norm(name) in COMPILE_TOOLS:
        return True
    script = N.script_text(call).lower()
    return any(t in script for t in ("buildall", "recompile", "compilewidgetblueprint"))


def is_brake(why):
    """True for a refusal by the retry brake: it must not be recorded, or every try would restart its 24 hours."""
    return str(why).startswith(BRAKE)


def check(call):
    """Return '' to allow, or correction/refusal line (<=200 chars)."""
    if str(call.get("full") or "") in DISCOVERY:   # reading tool lists and schemas is how every refusal below gets fixed
        return ""
    req, hints, known = required_for(call)
    args = call.get("args") if isinstance(call.get("args"), dict) else {}
    tool = str(call.get("tool") or call.get("full") or "tool").rsplit(".", 1)[-1].rsplit("/", 1)[-1]
    entry = map_entry(call)
    if entry.get("pn") is not None:   # the current map wins over the file shipped with the kit
        req, known = [str(x) for x in entry.get("rq") or []], True
        why = wrong_names(args, entry, tool)
        if why:
            return why
    missing = missing_required(args, req)
    if missing:
        return correction_line(tool, missing, hints)
    if not known:
        note_no_schema(call)
    if is_compile(call):
        return ""
    state = _load_state()
    now = time.time()
    _prune(state, now)
    key = call_key(call)
    rej = state.get("rejected") or {}
    hit = rej.get(key)
    if isinstance(hit, dict) and hit.get("v") == MARK:
        msg = BRAKE + ": same call+args rejected before for %s; change args or fix cause before retry." % tool
        return msg[:MAX_LINE]
    tk = tool_key(call)
    trej = (state.get("tool_rejected") or {}).get(tk)
    if isinstance(trej, dict) and trej.get("v") == MARK and trej.get("last_key") != key:
        sid = str(os.environ.get("CLAUDE_SESSION_ID") or os.environ.get("MCP_SESSION_ID") or "")
        same_sid = bool(sid and sid == str(trej.get("sid") or ""))
        tool_brake = os.environ.get("UEFN_MCP_PREFLIGHT_TOOL_BRAKE") == "1" or same_sid
        if tool_brake:
            prev_missing = trej.get("missing")
            if isinstance(prev_missing, list) and prev_missing:
                still = [k for k in prev_missing if k not in (call.get("args") if isinstance(call.get("args"), dict) else {})]
                if not still:
                    return ""
            msg = BRAKE + ": %s just rejected; change args or fix cause before retry." % tool
            return msg[:MAX_LINE]
    return ""


def mark_rejected(call):
    state = _load_state()
    now = time.time()
    _prune(state, now)
    rej = state.setdefault("rejected", {})
    key = call_key(call)
    req, _h, _k = required_for(call)
    missing = missing_required(call.get("args") if isinstance(call.get("args"), dict) else {}, req)
    rec = {"ts": now, "v": MARK}
    if missing:
        rec["missing"] = missing
    rej[key] = rec
    trej = state.setdefault("tool_rejected", {})
    tr = {"ts": now, "last_key": key, "v": MARK}
    sid = str(os.environ.get("CLAUDE_SESSION_ID") or os.environ.get("MCP_SESSION_ID") or "")
    if sid:
        tr["sid"] = sid[:80]
    if missing:
        tr["missing"] = missing
    trej[tool_key(call)] = tr
    _save_state(state)


def mark_ok(call):
    state = _load_state()
    now = time.time()
    _prune(state, now)
    changed = False
    rej = state.get("rejected")
    if isinstance(rej, dict):
        if rej.pop(call_key(call), None) is not None:
            changed = True
    trej = state.get("tool_rejected")
    if isinstance(trej, dict):
        if trej.pop(tool_key(call), None) is not None:
            changed = True
    if changed:
        _save_state(state)


def verdict(tool, args, full="", toolset=""):
    call = {"toolset": toolset, "tool": tool, "args": args if isinstance(args, dict) else {}, "full": full}
    return check(call)


def main():
    try:
        if os.environ.get("UEFN_KIT_PREFLIGHT") == "0":
            return 0
        p = json.loads(sys.stdin.read() or "{}")
        c = N.read(p)
        why = check(c)
        if why:
            if not is_brake(why):
                mark_rejected(c)
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why}}))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
