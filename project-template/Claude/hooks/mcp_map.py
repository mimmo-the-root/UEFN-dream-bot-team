#!/usr/bin/env python3
"""The kit maps UEFN's MCP server by itself, tests the safe tools, and notices what Epic adds. Zero AI tokens.

It talks to the MCP server like any MCP client (JSON over HTTP, default http://127.0.0.1:8000/mcp), lists every
toolset and tool, and saves ONE map for all projects on this computer (toolset_diff.py holds the storage):
~/.claude/skills/mcp-tool-contracts/references/map/  (override UEFN_KIT_MCP_DIR). The map holds Epic's tool
descriptions, so it stays on this computer and is never published.

Tests: only tools that are read-only (the server says so, or the name starts with get/list/find/describe/query/
search/count/is/has) AND need no arguments are ever called. Writers are never called. Each is recorded ok or err;
a tool that worked last time and fails now is reported as "stopped working".

Modes
  mcp_map.py --now            map + test now (UEFN must be open), prints one JSON line
  mcp_map.py --check          cheap look (tool list only): if the catalog differs from the saved map, run --now. Catches silent changes between releases
  mcp_map.py --auto           what a session start does (also --check at most every 10 minutes): if the last full map is older than 6 hours and the MCP
                              answers, run --now in the background. Silent when UEFN is closed.
  mcp_map.py --find WORDS     search the saved map: tool, toolset, read/write, tested, what it does
  mcp_map.py --summary        the saved map in numbers, as JSON (the Console's Knowledge page shows it)
  mcp_map.py --probe FILE     dump the raw replies (to adapt the parser when Epic changes the format)
States of --now: first_snapshot, unchanged, changed (exit 0/0/1), not_reachable (2), odd_reply (3).
Never a guess: no answer or an odd reply means the saved map stays as it was.
"""
import argparse, json, os, re, socket, subprocess, sys, time, contextlib, hashlib, io
import urllib.error, urllib.parse, urllib.request
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolset_diff as td  # noqa: E402

try:
    import mcp_result_writer as rw  # noqa: E402
except ImportError:  # an older install without the writer still maps and tests
    rw = None

STRICT_READ = ("get", "list", "find", "describe", "query", "search", "count", "is", "has")
INTERVAL_HOURS = 6.0


# The MCP server is on this computer: never go through a proxy configured in Windows or in the environment (a proxy answered 404 for 127.0.0.1
# and the map was reported as "odd reply" instead of "UEFN closed").
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Unreachable(Exception):
    pass


class Odd(Exception):
    pass


class Skip(Exception):
    pass


class ToolError(Exception):
    pass


def find_url(project=None):
    if os.environ.get("UEFN_MCP_URL"):
        return os.environ["UEFN_MCP_URL"]
    files = []
    if project:
        files.append(os.path.join(project, ".mcp.json"))
    files.append(os.path.join(os.path.expanduser("~"), ".claude.json"))
    for f in files:
        try:
            servers = json.load(open(f, encoding="utf-8-sig")).get("mcpServers") or {}
        except (OSError, ValueError, AttributeError):
            continue
        for name, cfg in servers.items():
            u = cfg.get("url") if isinstance(cfg, dict) else None
            if u and ("unreal" in name.lower() or "uefn" in name.lower() or "127.0.0.1" in u or "localhost" in u):
                return u
    # Claude Code keeps the servers added with `claude mcp add` for one project under projects.<path>.mcpServers of ~/.claude.json
    try:
        projs = json.load(open(os.path.join(os.path.expanduser("~"), ".claude.json"), encoding="utf-8-sig")).get("projects") or {}
    except (OSError, ValueError, AttributeError):
        projs = {}
    norm = lambda x: os.path.normcase(os.path.normpath(x)).replace("\\", "/").rstrip("/")
    here = norm(project) if project else ""
    ordered = sorted(projs.items(), key=lambda kv: 0 if here and norm(kv[0]) in (here, norm(os.path.dirname(here))) else 1)
    for _path, pj in ordered:
        for name, cfg in ((pj or {}).get("mcpServers") or {}).items():
            u = cfg.get("url") if isinstance(cfg, dict) else None
            if u and ("unreal" in name.lower() or "uefn" in name.lower() or "127.0.0.1" in u or "localhost" in u):
                return u
    return "http://127.0.0.1:8000/mcp"


def port_open(url, wait=0.4):
    try:
        u = urllib.parse.urlparse(url)
        s = socket.create_connection((u.hostname or "127.0.0.1", u.port or 80), wait)
        s.close()
        return True
    except (OSError, ValueError):
        return False


def read_body(resp):
    """resp.read(), also when something on this computer labels the reply `chunked`, drops Content-Length and leaves the body as it
    was (T-850, seen on replies from /mcp). A framed body starts with a hex size; JSON and event-stream lines do not."""
    if getattr(resp, "chunked", False) and not re.match(rb"[0-9A-Fa-f]+([\r; \t]|$)", resp.fp.peek(32)):
        return resp.fp.read()  # not framed: the body ends when the server closes (urllib always asks for that)
    return resp.read()


class Client:
    def __init__(self, url, timeout=15.0):
        self.url, self.timeout, self.sid, self.n, self.server, self.proto = url, timeout, None, 0, {}, None
        self.raw, self.limit = [], 6000

    def rpc(self, method, params=None, notify=False):
        self.n += 1
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            msg["id"] = self.n
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.sid:
            h["Mcp-Session-Id"] = self.sid
        if self.proto:
            h["MCP-Protocol-Version"] = self.proto
        req = urllib.request.Request(self.url, data=json.dumps(msg).encode("utf-8"), headers=h, method="POST")
        try:
            resp = _OPENER.open(req, timeout=self.timeout)
            body = read_body(resp).decode("utf-8", "replace")
            ctype = resp.headers.get("Content-Type", "")
            sid = resp.headers.get("Mcp-Session-Id")
            if sid:
                self.sid = sid
        except urllib.error.HTTPError as e:
            try:
                eb = e.read().decode("utf-8", "replace")[:300]
            except Exception:  # noqa: BLE001
                eb = ""
            self.raw.append({"method": method, "params": params, "status": e.code, "body": eb})
            raise Odd("HTTP %s from the MCP server on %s%s" % (e.code, method, (": " + " ".join(eb.split())[:120]) if eb else ""))
        except (urllib.error.URLError, OSError, socket.timeout) as e:
            raise Unreachable(e.__class__.__name__)
        self.raw.append({"method": method, "params": params, "headers": {k: v for k, v in resp.headers.items() if k.lower() in ("content-type", "mcp-session-id", "mcp-protocol-version", "allow")}, "reply": body[:self.limit]})
        if notify:
            return None
        obj = None
        if "event-stream" in ctype:
            for line in body.splitlines():
                if line.startswith("data:"):
                    try:
                        o = json.loads(line[5:].strip())
                    except ValueError:
                        continue
                    if isinstance(o, dict) and o.get("id") == msg["id"]:
                        obj = o
        else:
            try:
                obj = json.loads(body)
            except ValueError:
                obj = None
        if not isinstance(obj, dict):
            raise Odd("reply to %s is not JSON-RPC" % method)
        if "error" in obj:
            raise ToolError(str(obj["error"])[:200])
        return obj.get("result") or {}

    def start(self):
        r = self.rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "uefn-dream-bot-team", "version": "1"}})
        self.server = r.get("serverInfo") or {}
        # The server names the protocol version it speaks; every later request must carry that exact version.
        self.proto = r.get("protocolVersion") if isinstance(r.get("protocolVersion"), str) else None
        try:
            self.rpc("notifications/initialized", None, notify=True)
        except Odd:
            pass  # best effort: some servers refuse the notification and still answer the requests that follow

    def list_tools(self):
        out, cursor = [], None
        for _ in range(50):
            r = self.rpc("tools/list", {"cursor": cursor} if cursor else {})
            out += [t for t in r.get("tools", []) if isinstance(t, dict) and isinstance(t.get("name"), str)]
            cursor = r.get("nextCursor")
            if not cursor:
                break
        return out

    def call(self, name, args):
        r = self.rpc("tools/call", {"name": name, "arguments": args})
        text = "\n".join(c.get("text", "") for c in r.get("content", []) if isinstance(c, dict))
        if r.get("isError"):
            raise ToolError(text[:200])
        return text


def parse_text(t):
    try:
        return json.loads(t)
    except ValueError:
        pass
    dec = json.JSONDecoder()
    for i, ch in enumerate(t):
        if ch in "[{":
            try:
                return dec.raw_decode(t[i:])[0]
            except ValueError:
                continue
    return None


def toolset_names_from_text(text):
    """list_toolsets as text: lines like '- EditorToolset.EditorAppToolset: description' (descriptions may wrap)."""
    return re.findall(r"^\s*[-*]\s+`?([A-Za-z0-9_.]+)`?\s*:", text, re.M)


def tool_entries_from_text(text):
    """describe_toolset as text: bullets '- Name: description' or headings '## Name'. Returns [] when nothing fits."""
    for pat in (r"^[-*]\s+`?([A-Za-z_][A-Za-z0-9_.]*)`?\s*(?:\([^)]*\))?\s*:\s*(.*)$", r"^#{2,4}\s+`?([A-Za-z_][A-Za-z0-9_.]*)`?\s*$"):
        found = re.findall(pat, text, re.M)
        if found:
            return [{"name": f[0] if isinstance(f, tuple) else f, "description": (f[1] if isinstance(f, tuple) and len(f) > 1 else "")} for f in found]
    return []


def looks_json(text):
    return text.lstrip()[:1] in ("{", "[")


def toolset_names(obj):
    if isinstance(obj, dict):
        for k in ("toolsets", "result", "items"):
            if k in obj:
                return toolset_names(obj[k])
        return [k for k, v in obj.items() if isinstance(v, (dict, str, int, list))]
    if isinstance(obj, list):
        out = []
        for x in obj:
            if isinstance(x, str):
                out.append(x)
            elif isinstance(x, dict):
                n = x.get("name") or x.get("toolset") or x.get("id")
                if isinstance(n, str):
                    out.append(n)
        return out
    return []


def tool_entries(obj):
    best = []

    def walk(o):
        nonlocal best
        if isinstance(o, list):
            ds = [x for x in o if isinstance(x, dict) and isinstance(x.get("name"), str)]
            if len(ds) > len(best):
                best = ds
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            if isinstance(o.get("tools"), list) and o["tools"] and all(isinstance(x, str) for x in o["tools"]) and len(o["tools"]) > len(best):
                best = [{"name": x} for x in o["tools"]]
            for v in o.values():
                walk(v)
    walk(obj)
    return best


def required_of(t):
    for k in ("inputSchema", "input_schema", "parameters", "schema"):
        v = t.get(k)
        if isinstance(v, dict) and ("required" in v or "properties" in v):
            return list(v.get("required") or [])
    return None


def readonly_of(t):
    a = t.get("annotations")
    if isinstance(a, dict) and "readOnlyHint" in a:
        return bool(a["readOnlyHint"])
    return None


def _debug(text):
    """Diagnostic line, only when the exchange_log debug flag is on (default on); never raises."""
    try:
        import kit_config
        if kit_config.level("exchange_log") == "full":
            sys.stderr.write(_msg("mcp_map.mcp_map") % text)
    except Exception:  # noqa
        pass


def fetch(client, deadline):
    """Return (catalog {Toolset/Tool: description}, entries {key: info}, mode, meta)."""
    client.start()
    tools = client.list_tools()
    names = {t["name"]: t for t in tools}
    entries, catalog = {}, {}
    if "list_toolsets" in names and "describe_toolsets" in names and "describe_toolset" not in names:
        # MCP-1A: the gateway lists 4 tools but holds the real ones in toolsets. describe_toolsets takes a list of names and returns
        # {"toolsets": {name: {"tools": [{"name": "Toolset.Tool", "description", "annotations": {"accessMode"}}]}}}.
        lt = client.call("list_toolsets", {})
        sets = toolset_names(parse_text(lt)) if looks_json(lt) else toolset_names_from_text(lt)
        if not sets:
            raise Odd("list_toolsets returned no toolsets")
        sets = list(dict.fromkeys(sets))
        client.unread = set()
        batches = [sets[i:i + 12] for i in range(0, len(sets), 12)]
        while batches:
            if time.time() > deadline:
                raise Odd("ran out of time before all toolsets were read")
            batch = batches.pop(0)
            try:
                got = (parse_text(client.call("describe_toolsets", {"toolset_names": batch, "include_schemas": True})) or {}).get("toolsets") or {}
            except ToolError as ex:
                _debug("describe_toolsets failed for %d toolsets: %s" % (len(batch), ex))
                if len(batch) > 1:   # T-1068: one broken toolset must not hide the others of its batch
                    batches[:0] = [[ts] for ts in batch]
                else:
                    client.unread.add(batch[0])
                continue
            client.unread.update(ts for ts in batch if ts not in got)
            for ts, info in got.items():
                for t in (info or {}).get("tools") or []:
                    if not isinstance(t, dict) or not isinstance(t.get("name"), str):
                        continue
                    n = td.short(t["name"])
                    key = "%s/%s" % (ts, n)
                    while key in entries:  # two tools of one toolset can share a short name
                        key += "_"
                    mode_a = (t.get("annotations") or {}).get("accessMode")
                    acc, _contrast = td.classify(n, mode_a)
                    ro = True if acc == "read" else False if acc in ("write", "execute") else None
                    sch = t.get("inputSchema") if isinstance(t.get("inputSchema"), dict) else None
                    catalog[key] = str(t.get("description", ""))
                    # toolset_name and tool_name travel separately: that is the form call_tool accepts (prefixed names answer "not found")
                    entries[key] = {"toolset": ts, "toolset_name": ts, "tool_name": n, "name": n, "required": required_of(t), "readonly": ro, "schema": sch, "mode": mode_a}
        _debug("gateway mapped: %d toolsets asked, %d tools" % (len(sets), len(entries)))
        return catalog, entries, "meta", names.get("call_tool")
    if "list_toolsets" in names and "describe_toolset" in names:
        lt = client.call("list_toolsets", {})
        sets = toolset_names(parse_text(lt)) if looks_json(lt) else toolset_names_from_text(lt)
        if not sets:
            raise Odd("list_toolsets returned no toolsets")
        dprops = ((names["describe_toolset"].get("inputSchema") or {}).get("properties") or {})
        dreq = (names["describe_toolset"].get("inputSchema") or {}).get("required") or []
        pkey = (dreq or list(dprops) or ["name"])[0]
        for ts in sets:
            if time.time() > deadline:
                raise Odd("ran out of time before all toolsets were read")
            try:
                dt = client.call("describe_toolset", {pkey: ts})
                got = tool_entries(parse_text(dt)) if looks_json(dt) else tool_entries_from_text(dt)
            except ToolError:
                got = []
                client.unread = (getattr(client, "unread", None) or set()) | {ts}
            for t in got:
                key = "%s/%s" % (ts, td.short(t["name"]))
                catalog[key] = str(t.get("description", ""))
                entries[key] = {"toolset": ts, "name": td.short(t["name"]), "required": required_of(t), "readonly": readonly_of(t),
                                "schema": t.get("inputSchema") if isinstance(t.get("inputSchema"), dict) else None}
        mode, meta = "meta", names.get("call_tool")
    else:
        for t in tools:
            ts = t["name"].split(".")[0] if "." in t["name"] else (t["name"].split("__")[0] if "__" in t["name"] else "server")
            key = "%s/%s" % (ts, td.short(t["name"]))
            if key in entries:
                # T-721: two tools of one toolset can share the short name (Sequencer GetTracks of a sequence and of a binding). The old key
                # overwrote the first one, so the map held 27 tools fewer than the live list (1402 instead of 1429). Keep both: the second
                # key gets the tool class after a "#" (recipes use the same "#" variant mark; everything that reads a key cuts it at "#").
                parts = t["name"].split(".")
                key = "%s#%s" % (key, parts[-2] if len(parts) >= 3 else str(len(entries)))
                while key in entries:
                    key += "_"
            catalog[key] = str(t.get("description", ""))
            entries[key] = {"toolset": ts, "name": td.short(t["name"]), "call": t["name"], "required": required_of(t), "readonly": readonly_of(t),
                             "schema": t.get("inputSchema") if isinstance(t.get("inputSchema"), dict) else None,
                             "mode": (t.get("annotations") or {}).get("accessMode") if isinstance(t.get("annotations"), dict) else None}
            _m = entries[key].get("mode")
            if _m in ("read", "write", "execute"):   # MCP-1A2: the server's accessMode wins; a contrast with the name counts as writing
                entries[key]["readonly"] = td.classify(entries[key]["name"], _m)[0] == "read" and entries[key]["readonly"] is not False
        mode, meta = "direct", None
    if not catalog:
        raise Odd("no tools found in the replies")
    return catalog, entries, mode, meta


def safe_to_call(e):
    if e["readonly"] is False or e["required"] is None or e["required"]:
        return False
    if e["readonly"] is True:
        return True
    first = td.re.split(r"[_\s]|(?<=[a-z0-9])(?=[A-Z])", e["name"].strip("_"))[0].lower()
    return first in STRICT_READ


def run_tests(client, entries, mode, meta, deadline, cap=150):
    res, skipped = {}, 0
    props = ((meta or {}).get("inputSchema") or {}).get("properties") or {}
    low = {k.lower(): k for k in props}
    tkey = next((low[k] for k in low if "toolset" in k), None)
    nkey = next((low[k] for k in low if k in ("tool", "tool_name", "toolname", "name")), None)
    akey = next((low[k] for k in low if any(w in k for w in ("arg", "param", "input"))), None)
    avoid = avoid_list()
    for key in sorted(entries):
        e = entries[key]
        if not safe_to_call(e) or key in avoid:
            skipped += 1
            continue
        if len(res) >= cap or time.time() > deadline:
            break
        try:
            if mode == "direct":
                client.call(e.get("call", e["name"]), {})
            else:
                if not (tkey and nkey and meta):
                    raise Skip("call shape unknown")
                payload = {tkey: e["toolset"], nkey: e["name"]}
                if akey:
                    payload[akey] = {}
                client.call(meta["name"], payload)
            res[key] = "ok"
        except Skip:
            return res, skipped, "The call_tool shape is unknown, so nothing was tested (use --probe to see it)."
        except ToolError as ex:
            res[key] = "err: " + str(ex)[:80]
        except (Odd, Unreachable):
            res[key] = "err: no answer"
    return res, skipped, ""


NEVER_DEEP = set("capture screenshot export download render generate compile build save open load python execute run play start stop push delete remove set add create rename move replace duplicate import spawn".split())


def sample_value(sch, depth=0):
    """A harmless made-up value for a JSON-schema fragment. Real data is never guessed: the point is to see whether the tool answers."""
    if not isinstance(sch, dict):
        return ""
    if "default" in sch:
        return sch["default"]
    if sch.get("enum"):
        return sch["enum"][0]
    if sch.get("examples"):
        return sch["examples"][0]
    t = sch.get("type")
    if isinstance(t, list):
        t = next((x for x in t if x != "null"), "string")
    if t in ("integer", "number"):
        return 0
    if t == "boolean":
        return False
    if t == "array":
        return []
    if t == "object" or "properties" in sch:
        out = {}
        if depth < 3:
            props = sch.get("properties") or {}
            for k in sch.get("required") or []:
                out[k] = sample_value(props.get(k, {}), depth + 1)
        return out
    return ""


def sample_args(schema, name="", toolset=""):
    props = (schema or {}).get("properties") or {}
    args = {}
    cls = toolset.split(".")[-1]
    for k in (schema or {}).get("required") or []:
        sch = props.get(k, {})
        if cls and sch.get("default") == cls:
            sch = {kk: vv for kk, vv in sch.items() if kk != "default"}  # the generator put the class name as a placeholder default
        v = sample_value(sch)
        if v == "" and re.search(r"categor", k, re.I):
            v = "LogTemp"
        if v == "" and re.search(r"path|folder|dir", k, re.I):
            v = "/Game"
        args[k] = v
    return args


def deep_candidates(entries):
    out = {}
    for key, e in entries.items():
        words = [w.lower() for w in td.re.split(r"[_\s]|(?<=[a-z0-9])(?=[A-Z])", e["name"].strip("_")) if w]
        if e.get("readonly") is False or "Python" in e.get("toolset", "") or not words or NEVER_DEEP & set(words):
            continue
        first = words[0]
        if e.get("readonly") is True or first in STRICT_READ:
            out[key] = e
    return out


def _fingerprints(d):
    import hashlib
    r = {}
    for n in ("latest.json", "MAP.md", "news.json", "NEWS.md", "auto.json"):
        try:
            r[n] = hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest()[:12]
        except OSError:
            r[n] = ""
    return r


def avoid_list(d=None):
    """{ "Toolset/Tool": {why, date, state} }: the tools that stopped the editor. The list shipped with the kit plus the ones this computer learned (avoid.json in the map folder)."""
    out = {}
    for p in (os.path.join(HERE, "mcp-avoid.json"), os.path.join(d or td.default_dir(), "avoid.json")):
        try:
            out.update(json.load(open(p, encoding="utf-8-sig")).get("avoid", {}))
        except (OSError, ValueError, AttributeError):
            pass
    return out


def note_crash(d, key, why):
    """A read-only tool whose call was followed by a reset connection is remembered, so no test and no agent calls it again by accident."""
    try:
        p = os.path.join(d, "avoid.json")
        data = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {"avoid": {}}
        data.setdefault("avoid", {})[key] = {"why": why, "date": time.strftime("%Y-%m-%d"), "state": "suspected"}
        os.makedirs(d, exist_ok=True)
        json.dump(data, open(p, "w", encoding="utf-8"), indent=1)
    except (OSError, ValueError):
        pass


def record_deep(d, key, row):
    """Save one deep-test result in tests.json as it happens, with its evidence, so a long sweep can be watched while it runs."""
    if rw is None:
        return
    status = "ok" if row["r"] == "ok" else ("err" if row["r"] == "rejected" else "no_answer")
    try:
        rw.write_result(key, status, error_msg=row.get("why") or row.get("peek") or "", dirpath=Path(d))
    except (OSError, ValueError):
        pass


def deep_test(project=None, url=None, dirpath=None, timeout=20.0, budget=170.0, pause=0.15, heavy_too=False):
    """Calls every read-only tool once with harmless made-up arguments. Every result goes to tests.json as it happens;
    the summary and the detail also go to deep-tests.json and DEEP-TESTS.md. The saved map is never touched."""
    d = dirpath or td.default_dir()
    url = url or find_url(project)
    client = Client(url, timeout)
    deadline = time.time() + budget
    try:
        catalog, entries, mode, meta = fetch(client, deadline)
    except Unreachable as e:
        return {"state": "not_reachable", "message": "UEFN's MCP did not answer (%s)." % e}, 2
    except (Odd, ToolError) as e:
        return {"state": "odd_reply", "message": str(e)}, 3
    before = _fingerprints(d)
    props = ((meta or {}).get("inputSchema") or {}).get("properties") or {}
    low = {k.lower(): k for k in props}
    tkey = next((low[k] for k in low if "toolset" in k), None)
    nkey = next((low[k] for k in low if k in ("tool", "tool_name", "toolname", "name")), None)
    akey = next((low[k] for k in low if any(w in k for w in ("arg", "param", "input"))), None)
    cands = deep_candidates(entries)
    heavy = []
    if not heavy_too:
        try:
            prev = json.load(open(os.path.join(d, "deep-tests.json"), encoding="utf-8")).get("results", {})
            heavy = sorted(k for k, v in prev.items() if v.get("n", 0) > 1000000 and k in cands)
        except (OSError, ValueError):
            pass
        for k in heavy:
            cands.pop(k)
    avoid = avoid_list(d)
    skipped_avoid = sorted(k for k in cands if k in avoid)
    for k in skipped_avoid:
        cands.pop(k)
    res, silent, stopped = {}, 0, ""
    for key in sorted(cands):
        e = cands[key]
        if time.time() > deadline:
            stopped = "time budget reached"
            break
        if silent >= 3:
            stopped = "three silent answers in a row: UEFN may be busy, stopped on purpose"
            break
        args = sample_args(e.get("schema"), e["name"], e.get("toolset", ""))
        try:
            if mode == "direct":
                out = client.call(e.get("call", e["name"]), args)
            else:
                if not (tkey and nkey and akey and meta):
                    stopped = "call shape unknown"
                    break
                out = client.call(meta["name"], {tkey: e["toolset"], nkey: e["name"], akey: args})
            res[key] = {"r": "ok", "args": sorted(args), "n": len(out), "peek": " ".join(out.split())[:100]}
            silent = 0
        except ToolError as ex:
            res[key] = {"r": "rejected", "args": sorted(args), "why": " ".join(str(ex).split())[:140]}
            silent = 0
        except (Odd, Unreachable) as ex:
            res[key] = {"r": "no_answer", "args": sorted(args), "why": str(ex)[:100]}
            silent += 1
            if "reset" in str(ex).lower() or "aborted" in str(ex).lower():   # the connection was cut while the call ran: the editor probably stopped
                stopped = "the editor stopped right after %s: that tool is now on the avoid list, the test stops here" % key
                note_crash(d, key, "the editor connection was reset when it was called with made-up arguments in the deep test")
                break
        finally:
            if key in res:
                record_deep(d, key, res[key])
        time.sleep(pause)
    after = _fingerprints(d)
    cnt = {k: sum(1 for v in res.values() if v["r"] == k) for k in ("ok", "rejected", "no_answer")}
    out = {"state": "deep_done", "date": time.strftime("%Y-%m-%d %H:%M"), "candidates": len(cands), "tried": len(res), "counts": cnt,
           "stopped": stopped, "skipped_heavy": heavy, "skipped_avoid": skipped_avoid, "map_untouched": before == after, "results": res}
    for k in heavy:
        res.setdefault(k, {"r": "ok", "args": [], "n": 1000001, "peek": "(skipped: answer was over 1 MB last time)"})
    try:
        os.makedirs(d, exist_ok=True)
        json.dump(out, open(os.path.join(d, "deep-tests.json"), "w", encoding="utf-8"), indent=1)
        lines = ["# Deep test of read-only tools", "", "Made %s. ok = answered; rejected = answered with an error about the made-up arguments (the tool is alive); no_answer = silent." % out["date"], "",
                 "%d tried of %d candidates: %d ok, %d rejected, %d no answer. %s" % (len(res), len(cands), cnt["ok"], cnt["rejected"], cnt["no_answer"], stopped), "",
                 "| Tool | Result | Note |", "|---|---|---|"]
        for k, v in sorted(res.items()):
            lines.append("| %s | %s | %s |" % (k, v["r"], (v.get("peek") or v.get("why") or "").replace("|", "/")[:90]))
        open(os.path.join(d, "DEEP-TESTS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    except OSError:
        pass
    out.pop("results")
    return out, 0


def _note_error(d, text):
    try:
        os.makedirs(d, exist_ok=True)
        a = os.path.join(d, "auto.json")
        data = {}
        if os.path.isfile(a):
            data = json.load(open(a, encoding="utf-8"))
        data["last_error"] = {"when": time.strftime("%Y-%m-%d %H:%M"), "text": text[:300]}
        json.dump(data, open(a, "w", encoding="utf-8"))
    except (OSError, ValueError):
        pass


def now(project=None, url=None, dirpath=None, timeout=15.0, tests=True, budget=100.0):
    d = dirpath or td.default_dir()
    url = url or find_url(project)
    client = Client(url, timeout)
    deadline = time.time() + budget
    try:
        catalog, entries, mode, meta = fetch(client, deadline)
    except Unreachable as e:
        _note_error(d, "not_reachable: %s" % e)
        return {"state": "not_reachable", "message": "UEFN's MCP did not answer (%s). The saved map stays as it was." % e}, 2
    except (Odd, ToolError) as e:
        _note_error(d, "odd_reply: %s" % e)
        try:
            client.limit = 20000
            json.dump(client.raw, open(os.path.join(d, "last-odd.json"), "w", encoding="utf-8"), indent=1)
        except OSError:
            pass
        return {"state": "odd_reply", "message": "The MCP answered in a way this kit does not understand (%s). The saved map stays as it was; run --probe to see the raw replies." % e}, 3
    res, code = td.apply_map(catalog, d, str(client.server.get("version", "")), True, str(client.server.get("name", "")), {k: e.get("schema") for k, e in entries.items()}, {k: e.get("mode") for k, e in entries.items()}, getattr(client, "unread", None))
    res["mode"] = mode
    note = ""
    if tests:
        results, skipped, note = run_tests(client, entries, mode, meta, deadline)
        tp = os.path.join(d, "tests.json")
        try:
            before = json.load(open(tp, encoding="utf-8")).get("results", {})
        except (OSError, ValueError, AttributeError):
            before = {}
        broke = sorted(k for k, v in results.items() if v != "ok" and before.get(k) == "ok")
        res["tests"] = {"tried": len(results), "ok": sum(1 for v in results.values() if v == "ok"), "failed": sum(1 for v in results.values() if v != "ok"), "not_called": skipped, "stopped_working": broke}
        if note:
            res["tests"]["note"] = note
        try:
            os.makedirs(d, exist_ok=True)
            merged = dict(before)
            merged.update(results)
            json.dump({"date": time.strftime("%Y-%m-%d"), "results": merged}, open(tp + ".tmp", "w", encoding="utf-8"), indent=1)
            os.replace(tp + ".tmp", tp)
            if broke:
                with open(os.path.join(d, "NEWS.md"), "a", encoding="utf-8", newline="\n") as f:
                    f.write("\n## Stopped working (%d)\n\n" % len(broke) + "\n".join("- `%s`: %s" % (k, results[k]) for k in broke) + "\n")
                open(os.path.join(d, "NEWS.pending"), "w").write(time.strftime("%Y-%m-%d"))
                try:
                    nj = json.load(open(os.path.join(d, "news.json"), encoding="utf-8"))
                except (OSError, ValueError):
                    nj = {"date": time.strftime("%Y-%m-%d"), "state": "tests", "added": [], "added_total": 0, "removed_total": 0, "changed_total": 0}
                nj["stopped_working"] = broke
                json.dump(nj, open(os.path.join(d, "news.json"), "w", encoding="utf-8"))
                code = 1
        except OSError:
            pass
    try:
        a = os.path.join(d, "auto.json")
        data = {}
        if os.path.isfile(a):
            data = json.load(open(a, encoding="utf-8"))
        data["last_full"] = time.time()
        data.pop("last_error", None)
        json.dump(data, open(a, "w", encoding="utf-8"))
    except (OSError, ValueError):
        pass
    return res, code


def check(project=None, url=None, dirpath=None, timeout=15.0):
    """Cheap look (the list of tools only, no tests): if the catalog differs from the saved map, run the full map now. This is how a silent change
    outside a release (Epic updates the editor, a plugin adds tools, a setting loads more toolsets) is noticed at the next session start.
    Returns (result, exit code). States: same, differs (then the result of now()), no_map (then now()), not_reachable, odd_reply."""
    d = dirpath or td.default_dir()
    url = url or find_url(project)
    client = Client(url, timeout)
    try:
        catalog, entries, mode, meta = fetch(client, time.time() + 60.0)
    except Unreachable as e:
        return {"state": "not_reachable", "message": "UEFN's MCP did not answer (%s)." % e}, 2
    except (Odd, ToolError) as e:
        return {"state": "odd_reply", "message": "The MCP answered in a way this kit does not understand (%s)." % e}, 3
    fp = td.fingerprint(catalog)
    try:
        sm = json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))
        saved = sm.get("fp", "") if sm.get("fmt", 1) >= 2 else "older map format"   # an older map has no argument names: map again once
    except (OSError, ValueError, AttributeError):
        saved = None
    try:
        a = os.path.join(d, "auto.json")
        data = json.load(open(a, encoding="utf-8")) if os.path.isfile(a) else {}
        data["last_check"] = time.time()
        data["last_check_fp"] = fp
        os.makedirs(d, exist_ok=True)
        json.dump(data, open(a, "w", encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if saved is not None and saved == fp:
        return {"state": "same", "count": len(catalog), "fingerprint": fp}, 0
    res, code = now(project, url, d, timeout, True)
    res["trigger"] = "no_map" if saved is None else "differs"
    return res, code


MIN_TOOLS_FOR_CLEANUP = 500   # T-894: a shorter list is a partial or test map, never a reason to rewrite recipes


def installed_recipes():
    """The user's own catalog (what update-my-profile installs). Never the kit repository's file, even when the hooks run from there."""
    return os.path.join(os.path.expanduser("~"), ".claude", "skills", "mcp-tool-contracts", "references", "areas", "recipes.json")


def lost_toolsets(catalog, tools):
    """Toolsets with proven recipes that have not one tool in the map: a sign the map was taken while they were not loaded."""
    have = {k.split("/")[0] for k in tools}
    recipes = json.load(open(catalog, encoding="utf-8"))
    return {k.split("/")[0] for k, v in recipes.items() if "/" in k and isinstance(v, dict) and v.get("status") == "proven"} - have


def clean_recipes(project, dirpath=None, run=None):
    """T-894: when the saved tool list changed, recipes_map --apply renames the moved recipes and rewrites the to-replay list
    (it keeps a backup and marks nothing proven). Once per tool list; a run that did not finish is tried again. Never raises."""
    try:
        catalog = installed_recipes()
        if not project or not os.path.isfile(catalog):
            return
        d = dirpath or td.default_dir()
        tools = json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))["tools"]
        if len(tools) < MIN_TOOLS_FOR_CLEANUP or lost_toolsets(catalog, tools):
            return
        def state():   # the tool list and the catalog: a kit update that brings old recipes back is cleaned again
            with open(catalog, "rb") as f:
                return hashlib.sha256(json.dumps(tools, sort_keys=True).encode("utf-8") + f.read()).hexdigest()
        done = os.path.join(d, "recipes-cleaned.txt")
        if os.path.isfile(done) and open(done, encoding="utf-8").read() == state():
            return
        if run is None:
            import recipes_map
            run = recipes_map.main
        with contextlib.redirect_stdout(io.StringIO()):
            code = run(["--apply", "--project", project, "--dir", d, "--recipes", catalog])
        if code == 0:
            open(done, "w", encoding="utf-8").write(state())
    except Exception:  # noqa: BLE001
        pass


def session_check(project=None, dirpath=None, url=None, interval_hours=INTERVAL_HOURS):
    """Called at session start. Returns a message for the agent or None. Never raises, never waits for the MCP."""
    try:
        d = dirpath or td.default_dir()
        msg = None
        pend = os.path.join(d, "NEWS.pending")
        if os.path.isfile(pend):
            first = ""
            try:
                first = open(os.path.join(d, "NEWS.md"), encoding="utf-8").read().splitlines()[2]
            except (OSError, IndexError):
                pass
            os.remove(pend)
            msg = ("MCP news: %s Read %s (NEWS.md) and, in your FIRST reply, tell the owner in two short lines what is new and what it could do for their maps. "
                   "Propose only; change nothing because of it." % (first, d))
        url = url or find_url(project)
        a = os.path.join(d, "auto.json")
        data = {}
        try:
            data = json.load(open(a, encoding="utf-8"))
        except (OSError, ValueError):
            pass
        due = time.time() - max(data.get("last_full", 0), data.get("last_try", 0)) > interval_hours * 3600
        cheap = (not due) and time.time() - data.get("last_check", 0) > 600   # not due: only the cheap fingerprint look, at most every 10 minutes
        if (due or cheap) and port_open(url):
            os.makedirs(d, exist_ok=True)
            data["last_try"] = time.time() if due else data.get("last_try", 0)
            if cheap:
                data["last_check"] = time.time()
            json.dump(data, open(a, "w", encoding="utf-8"))
            cmd = [sys.executable, os.path.abspath(__file__), "--now" if due else "--check", "--quiet", "--url", url, "--dir", d]
            kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL}
            if os.name == "nt":
                kw["creationflags"] = 0x00000008 | 0x08000000
            else:
                kw["start_new_session"] = True
            if project:
                cmd += ["--project", os.path.abspath(project)]
            subprocess.Popen(cmd, **kw)
        return msg
    except Exception:  # noqa: BLE001
        return None


def baseline_note():
    """T-755: the tool list that ships with the kit is the old UEFN 43.00 baseline, not the list of the UEFN the user has open. Said in one sentence wherever no map exists yet."""
    try:
        k = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp-known-tools.json"), encoding="utf-8-sig"))
        n, v = k.get("count") or len(k.get("tools", {})), k.get("uefn") or "shipped"
    except (OSError, ValueError):
        return "The list of the UEFN tools is read from the gateway at the first connect."
    return ("The tool list that comes with the kit is the UEFN %s baseline (%s tools) and its recipes come proven; "
            "the list of your own UEFN is read from the gateway at the first connect, and your own calls keep each state up to date." % (v, n))


def summary(dirpath=None):
    """What the Console shows: counts, kit coverage, test results and the latest news. Reads saved files only; never raises."""
    d = dirpath or td.default_dir()
    try:
        m = json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))
        tools = m["tools"]
    except (OSError, ValueError, KeyError):
        err = None
        try:
            err = json.load(open(os.path.join(d, "auto.json"), encoding="utf-8")).get("last_error")
        except (OSError, ValueError):
            pass
        why = "No map yet. The kit makes it by itself the first time a session starts with UEFN open (or run /mcp-snapshot)."
        if err:
            why = "No map yet. The last attempt (%s) failed: %s" % (err.get("when", ""), err.get("text", ""))
        return {"available": False, "reason": why + " " + baseline_note(), "last_error": err}
    known = td.kit_known()
    used = sum(1 for k in tools if td.is_known(k, known))
    out = {"available": True, "saved": m.get("saved", ""), "uefn_version": m.get("uefn_version", ""), "count": len(tools),
           "toolsets": len({k.split("/")[0] for k in tools if "/" in k}), "kit_uses": used, "kit_uses_pct": round(100.0 * used / max(1, len(tools)), 1),
           "read": sum(1 for e in tools.values() if e.get("a") == "read"), "write": sum(1 for e in tools.values() if e.get("a") == "write"),
           "execute": sum(1 for e in tools.values() if e.get("a") == "execute"), "unclassified": sum(1 for e in tools.values() if e.get("a") not in ("read", "write", "execute")),
           "contrasts": sum(1 for e in tools.values() if e.get("c"))}
    try:
        t = json.load(open(os.path.join(d, "tests.json"), encoding="utf-8"))
        r = t.get("results", {})
        out["tests"] = {"date": t.get("date", ""), "ok": sum(1 for v in r.values() if v == "ok"), "failed": sum(1 for v in r.values() if v != "ok"),
                        "failed_names": [td.short(k) + " (" + str(v)[:60] + ")" for k, v in sorted(r.items()) if v != "ok"][:8]}
    except (OSError, ValueError):
        out["tests"] = None
    try:
        out["news"] = json.load(open(os.path.join(d, "news.json"), encoding="utf-8"))
    except (OSError, ValueError):
        out["news"] = None
    out["discovery"] = discovery(d, tools)
    try:
        out["last_full"] = json.load(open(os.path.join(d, "auto.json"), encoding="utf-8")).get("last_full", 0)
    except (OSError, ValueError):
        out["last_full"] = 0
    try:
        import recipes_status
        shipped = recipes_status.kit_tested(recipes_status.load_recipes(), tools)   # T-1068: the kit's proofs show on every computer
        out["recipes"] = recipes_status.progress(tools=list(tools) + shipped) or None
        out["pending"] = recipes_status.pending(tools=list(tools))
        try:   # the new tools split with the same names as everything else: answered in a test, or not tried
            tr = json.load(open(os.path.join(d, "tests.json"), encoding="utf-8")).get("results", {})
            nt = out["pending"].get("new_tools", [])
            out["pending"]["new_answered"] = sum(1 for k in nt if tr.get(k) == "ok")
        except (OSError, ValueError):
            out["pending"]["new_answered"] = 0
        try:
            import skills_lib
            out["pending"]["held"] = skills_lib.load_hold()["mcp"]
            out["pending"]["maintainer"] = skills_lib.is_maintainer()
        except Exception:
            pass
    except Exception:
        out["recipes"] = None
    out["validation"] = validation(d, tools)
    return out


def validation(dirpath=None, tools=None, limit=8):
    """Every tool of the saved map, called ok or failed with the evidence behind it. Reads saved files only; never raises.
    A test result is the strongest evidence; what the lab learned and the avoid list classify the tools nobody called yet."""
    d = dirpath or td.default_dir()
    try:
        tools = tools if tools is not None else json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))["tools"]
    except (OSError, ValueError, KeyError, TypeError):
        return {"available": False, "total": 0, "tested": 0, "remaining": 0, "pct": 0, "ok": 0, "failed": 0,
                "remaining_ok": 0, "remaining_failed": 0, "not_tried": 0, "remaining_not_tried": 0, "updated": 0, "running": False, "failed_evidence": []}
    try:
        tp = os.path.join(d, "tests.json")
        results = json.load(open(tp, encoding="utf-8")).get("results", {})
        updated = os.path.getmtime(tp)
    except (OSError, ValueError, AttributeError):
        results, updated = {}, 0
    lab, avoid = lab_known(), avoid_list(d)
    ok = failed = remaining_ok = remaining_failed = not_tried = remaining_not_tried = 0
    evidence = []
    for key in sorted(tools):
        v = results.get(key)
        tested = key in results
        if v == "ok":
            verdict, why, source = "ok", "answered in a test", "test"
        elif isinstance(v, str) and v:
            verdict, why, source = "failed", v[:120], "test"
        elif key in avoid:
            verdict, why, source = "failed", "on the avoid list: " + str((avoid[key] or {}).get("why", ""))[:100], "avoid"
        else:
            row = lab.get(key) or {}
            s = row.get("s", "never")
            detail = " (%s)" % row["why"] if row.get("why") else ""
            if s in ("ok", "recipe"):
                verdict, why, source = "ok", "the lab says %s%s" % (s, detail), "lab"
            elif s == "never":   # MCP-UI-1: a tool nobody called is "not tried", never "failed"; only a call that gave an error is failed
                verdict, why, source = "not_tried", "never called", "none"
            else:
                verdict, why, source = "failed", "the lab says %s%s" % (s, detail), "lab"
        if verdict == "not_tried":
            not_tried += 1
            if not tested:
                remaining_not_tried += 1
        elif verdict == "ok":
            ok += 1
            if not tested:
                remaining_ok += 1
        else:
            failed += 1
            if not tested:
                remaining_failed += 1
            if len(evidence) < limit:
                evidence.append({"tool": key, "why": why[:120], "source": source})
    total, tested_n = len(tools), sum(1 for k in tools if k in results)
    return {"available": True, "total": total, "tested": tested_n, "remaining": total - tested_n,
            "pct": round(100.0 * tested_n / max(1, total)), "ok": ok, "failed": failed,
            "remaining_ok": remaining_ok, "remaining_failed": remaining_failed, "not_tried": not_tried, "remaining_not_tried": remaining_not_tried,
            "updated": updated, "running": bool(updated and time.time() - updated < 120), "failed_evidence": evidence}


def discovery(d, tools):
    """The autodiscovery box of the Knowledge page: what was found since the first map, in numbers. Saved files only; never raises."""
    out = {"baseline": "", "new_7d": 0, "new_30d": 0, "new_total": 0, "recent": [], "changes": [], "last_check": 0, "fingerprint": "", "reworded_30d": 0}
    try:
        t7, t30 = time.strftime("%Y-%m-%d", time.localtime(time.time() - 7 * 86400)), time.strftime("%Y-%m-%d", time.localtime(time.time() - 30 * 86400))
        found = sorted(((e.get("fs", ""), k) for k, e in tools.items() if e.get("fs")), reverse=True)
        out["new_total"] = len(found)
        out["new_7d"] = sum(1 for f, _ in found if f >= t7)
        out["new_30d"] = sum(1 for f, _ in found if f >= t30)
        out["reworded_30d"] = sum(1 for e in tools.values() if e.get("ch", "") >= t30 and e.get("ch"))
        out["recent"] = [{"tool": k, "first_seen": f, "access": tools[k].get("a", "?"), "does": tools[k].get("d", "")} for f, k in found[:8]]
    except Exception:
        pass
    try:
        rows = [json.loads(l) for l in open(os.path.join(d, "changes.jsonl"), encoding="utf-8") if l.strip()]
        for r in rows:
            if r.get("state") == "first_snapshot" and not out["baseline"]:
                out["baseline"] = r.get("date", "")
        table = td.names_43()

        def tally(r):
            """A row written before renames were understood lists renamed tools as removed and added: join them with the shipped table."""
            added, removed, renamed = set(r.get("added", [])), r.get("removed", []), len(r.get("renamed", []))
            if "renamed" not in r and removed and added:
                moved = [k for k in removed if table.get(k) in added]
                added -= {table[k] for k in moved}
                removed = [k for k in removed if k not in moved]
                renamed = len(moved)
            return len(added), len(removed), renamed
        out["changes"] = []
        for r in rows[-8:]:
            ad, rm, rn = tally(r)
            out["changes"].append({"date": r.get("date", ""), "uefn": r.get("uefn", ""), "count": r.get("count", 0), "state": r.get("state", ""), "added": ad,
                                   "removed": rm, "renamed": rn, "changed": len(r.get("changed", []))})
    except (OSError, ValueError):
        pass
    try:
        a = json.load(open(os.path.join(d, "auto.json"), encoding="utf-8"))
        out["last_check"] = max(a.get("last_check", 0), a.get("last_full", 0))
        out["fingerprint"] = a.get("last_check_fp", "")
    except (OSError, ValueError):
        pass
    try:
        out["fingerprint"] = out["fingerprint"] or json.load(open(os.path.join(d, "latest.json"), encoding="utf-8")).get("fp", "")
    except (OSError, ValueError):
        pass
    return out


def contrasts(dirpath=None):
    """MCP-1A2: tools whose name and the server's accessMode disagree, [(toolset, tool, name_says, server_says, kit_treats_as)]. Reads the saved map only."""
    d = dirpath or td.default_dir()
    try:
        tools = json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))["tools"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    rows = []
    for k in sorted(tools):
        e = tools[k]
        if e.get("c"):
            ts, _, tool = k.partition("/")
            rows.append((ts, tool.split("#")[0], td.access(tool), e.get("m", ""), e.get("a", "")))
    return rows


def write_contrasts(project=None, dirpath=None):
    """Write the list to <project>/Claude/logs/mcp-access-contrasts.md (the project's logs folder, never the UEFN project). Returns (path, count)."""
    rows = contrasts(dirpath)
    try:
        import kit_config
        base = kit_config.project_dir(project)
    except Exception:  # noqa
        base = project or os.getcwd()
    path = os.path.join(base, "Claude", "logs", "mcp-access-contrasts.md")
    L = ["# MCP tools whose name and the server's accessMode disagree", "",
         "The server's accessMode is the truth; where it disagrees with the name, the tool counts as writing and the kit never calls it. %d contrasts." % len(rows), "",
         "| Toolset | Tool | Name says | Server says | Kit treats as |", "|---|---|---|---|---|"]
    L += ["| %s | %s | %s | %s | %s |" % r for r in rows]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    return path, len(rows)


def lab_known():
    """What the lab learned about each tool (mcp-known-tools.json, built by tools/build_known_tools.py). {} if absent."""
    try:
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp-known-tools.json"), encoding="utf-8")).get("tools", {})
    except (OSError, ValueError):
        return {}


def lab_text(row):
    """' | lab: ok' / ' | lab: refused (why) | ask the owner first' - empty when the lab knows nothing."""
    if not row:
        return ""
    s = row.get("s", "never")
    out = " | lab: " + {"never": "not tried"}.get(s, s) + (" (%s)" % row["why"] if row.get("why") else "")
    return out + (" | ask the owner first" if row.get("c") else "")


def find(words, dirpath=None, limit=25):
    d = dirpath or td.default_dir()
    try:
        tools = json.load(open(os.path.join(d, "latest.json"), encoding="utf-8"))["tools"]
    except (OSError, ValueError, KeyError):
        lab = lab_known()
        if not lab:
            print(_msg("mcp_map.no_mcp_map_yet_with"))
            return 2
        # no live map on this computer yet: search the names the kit already knows (388 tools, name + area + lab status)
        ws = [w.lower() for w in words]
        hits = sorted(((-sum(1 for w in ws if w in (k + " " + str(e.get("a", ""))).lower()), k) for k, e in lab.items()))
        hits = [h for h in hits if h[0]]
        print(_msg("mcp_map.no_live_map_yet_names"))
        for _, k in hits[:limit]:
            print("%s | %s%s" % (k, lab[k].get("a", "?"), lab_text(lab[k])))
        if not hits:
            print(_msg("mcp_map.no_known_tool_matches") % " ".join(words))
        return 0
    try:
        tested = json.load(open(os.path.join(d, "tests.json"), encoding="utf-8")).get("results", {})
    except (OSError, ValueError):
        tested = {}
    known = td.kit_known()
    lab = lab_known()
    ws = [w.lower() for w in words]
    scored = []
    for k, e in tools.items():
        text = (k + " " + e.get("d", "")).lower()
        n = sum(1 for w in ws if w in text)
        if n:
            scored.append((-n, k))
    scored.sort()
    for _, k in scored[:limit]:
        e = tools[k]
        t = tested.get(k)
        print("%s | %s | %s%s%s | %s" % (k, e.get("a", "?"), "tested ok" if t == "ok" else ("test failed" if t else "not tested"), " | kit uses it" if td.is_known(k, known) else "", lab_text(lab.get(k)), e.get("d", "")))
    if not scored:
        print(_msg("mcp_map.no_tool_matches_in_the") % (" ".join(words), len(tools)))
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--find", nargs="+", metavar="WORD")
    ap.add_argument("--probe", metavar="FILE")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--contrasts", action="store_true")
    ap.add_argument("--no-tests", action="store_true")
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--heavy", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--url")
    ap.add_argument("--dir")
    ap.add_argument("--project")
    ap.add_argument("--timeout", type=float, default=15.0)
    a = ap.parse_args()
    if a.summary:
        print(json.dumps(summary(a.dir), ensure_ascii=True))
        return 0
    if a.contrasts:
        p, n = write_contrasts(a.project, a.dir)
        print(json.dumps({"contrasts": n, "file": p}, ensure_ascii=True))
        return 0
    if a.find:
        return find(a.find, a.dir)
    if a.probe:
        c = Client(a.url or find_url(a.project), a.timeout)
        c.limit = 200000
        try:
            c.start()
            tools = c.list_tools()
            if any(t["name"] == "list_toolsets" for t in tools):
                lt = c.call("list_toolsets", {})
                sets = toolset_names(parse_text(lt)) if looks_json(lt) else toolset_names_from_text(lt)
                if any(t["name"] == "describe_toolsets" for t in tools) and not any(t["name"] == "describe_toolset" for t in tools):
                    c.call("describe_toolsets", {"toolset_names": sets[:3]})
                    raise ToolError("probe done")
                dtool = next((t for t in tools if t["name"] == "describe_toolset"), {})
                props = (dtool.get("inputSchema") or {}).get("properties") or {}
                req = (dtool.get("inputSchema") or {}).get("required") or []
                pkey = (req or list(props) or ["name"])[0]
                for ts in sets[:3]:
                    c.call("describe_toolset", {pkey: ts})
        except (Unreachable, Odd, ToolError) as e:
            c.raw.append({"error": str(e)})
        json.dump(c.raw, open(a.probe, "w", encoding="utf-8"), indent=1)
        print(_msg("mcp_map.raw_replies_written_to") % a.probe)
        return 0
    if a.auto:
        m = session_check(a.project, a.dir, a.url)
        print(json.dumps({"state": "checked", "news": m or ""}))
        return 0
    if a.check:
        res, code = check(a.project, a.url, a.dir, a.timeout)
        clean_recipes(a.project, a.dir)
        if not a.quiet:
            print(json.dumps(res, ensure_ascii=True))
        return code
    if a.deep:
        res, code = deep_test(a.project, a.url, a.dir, max(a.timeout, 20.0), heavy_too=a.heavy)
        print(json.dumps(res, ensure_ascii=True))
        return code
    res, code = now(a.project, a.url, a.dir, a.timeout, not a.no_tests)
    if code == 0:
        clean_recipes(a.project, a.dir)
    if not a.quiet:
        print(json.dumps(res, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
