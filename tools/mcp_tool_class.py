#!/usr/bin/env python3
"""T-183: classify every UEFN MCP tool as read / scratch / write / dangerous from its name (verb + overrides).

Classes: read = only looks; scratch = changes only throw-away editor state (selection, camera, panels, profiler runs);
write = changes the map or assets; dangerous = deletes, replaces, moves, runs code, or touches revision control / the editor itself.
Only `read` runs unattended; `scratch` is allowed in the golden (test) set. An unknown verb is never read: it defaults to write.

Usage: python tools/mcp_tool_class.py build   -> writes data/mcp-tool-class.json from the known-tools list
       python tools/mcp_tool_class.py check   -> verifies the file (every tool classed, golden set read/scratch only)
Library: classify("Toolset/ToolName") -> class (CamelCase or snake_case names).
"""
import json, os, re, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN = os.path.join(ROOT, "project-template", "Claude", "hooks", "mcp-known-tools.json")
OUT = os.path.join(ROOT, "data", "mcp-tool-class.json")
LIVE_OUT = os.path.join(ROOT, "data", "mcp-tool-class.live.json")
LIVE_TOOLS = os.path.join(ROOT, "tests", "data", "mcp_editor_tools.json")
READ = {"get", "list", "find", "search", "describe", "query", "read", "count", "is", "has", "can", "exists", "check", "validate",
        "diff", "grep", "filetree", "file", "trace", "sample", "screen", "world", "info", "uenum"}
DANGER_VERB = {"delete", "destroy", "replace", "exit", "execute", "checkin", "recover", "sync", "install", "push", "move", "fixup"}
# exact overrides on the lower-case tool name (no toolset), highest priority
DANGER = {"setprojectrevisioncontrolprovider", "openprojectfromrevisioncontrol", "removefromscene", "enablepythonformainproject",
          "execute_python", "execute_tool_script", "remove_all_bindings", "remove_invalid_bindings", "fixupredirectors",
          "pushchanges", "startsession", "stopsession", "startgame", "stopgame", "checkin"}
SCRATCH_VERB = {"select", "focus", "expand", "collapse", "show", "hide", "frame", "clear", "open", "close", "play", "pause",
                "acquire", "release", "reveal", "start", "stop", "take"}
SCRATCH = {"setcameratransform", "setshowflag", "setviewportviewmode", "setcontentbrowserpath", "setpivotlocation", "seteditormode",
           "setverbosity", "setenabledmetrics", "shownotification", "set_playhead_frame", "set_view_range", "set_work_range",
           "set_outliner_selection", "set_node_expanded", "set_nodes_expanded_by_path", "set_selection_range", "set_playback_speed",
           "highlightproperty", "captureviewport", "captureeditorimage", "captureassetimage", "capture", "captureactiveeditorview",
           "capturegameviewport", "renderasset", "renderlevelactors", "renderlevelpovs", "set_camera_lock", "play_to",
           "force_evaluate", "refresh_sequence", "clearsamples", "startsampling", "stopsampling", "startcapture", "stopcapture",
           "takesnapshot", "startwidgetlifetimelogging", "stopwidgetlifetimelogging", "clearwidgetlifetimelog",
           "showwidgetlifetimelogwindow", "askuser", "showfindings", "clearfindings", "exportpng"}
# the verbs the kit's own unattended map test (mcp_map.py safe_to_call) is allowed to call: that run is the golden set
STRICT_READ = {"get", "list", "find", "describe", "query", "search", "count", "is", "has"}
WRITE_WORDS = {"set", "delete", "remove", "create", "add", "write", "replace", "and", "or"}


def words(s):
    return [w.lower() for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", s.replace("_", " "))] or [""]


def classify(key):
    name = key.partition("/")[2] or key
    low = name.lower()
    ws = words(name)
    v = ws[0]
    if low in DANGER:
        return "dangerous"
    if low in SCRATCH:
        return "scratch"
    if v in READ:
        # "GetAndSet...", "FindOrCreate..." look first but change things
        return "write" if set(ws[1:]) & WRITE_WORDS else "read"
    if v in DANGER_VERB:
        return "dangerous"
    if v == "remove" and "all" in ws:
        return "dangerous"
    if v in SCRATCH_VERB:
        return "scratch"
    return "write"


def _tested():
    p = os.path.join(os.path.expanduser("~"), ".claude", "skills", "mcp-tool-contracts", "references", "map", "tests.json")
    try:
        r = json.load(open(p, encoding="utf-8"))["results"]
        return {k for k, v in r.items() if v == "ok"}
    except (OSError, ValueError, KeyError):
        return set()


def _live_delta(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return [], []
    return list(d.get("live_added") or []), list(d.get("live_removed") or [])


def build(path=OUT):
    known = json.load(open(KNOWN, encoding="utf-8"))["tools"]
    added, removed = _live_delta(path)
    tools = {k: classify(k) for k in sorted((set(known) | set(added)) - set(removed))}
    ok = _tested()
    golden = sorted(k for k in tools if k in ok and words(k.partition("/")[2])[0] in STRICT_READ)
    if not golden and os.path.exists(path):
        golden = json.load(open(path, encoding="utf-8")).get("golden", [])
    out = {"count": len(tools), "classes": {c: sum(1 for x in tools.values() if x == c) for c in ("read", "scratch", "write", "dangerous")},
           "legend": "read=only looks (runs unattended); scratch=throw-away editor state; write=changes map/assets; dangerous=deletes/replaces/moves/runs code/revision control. Class comes from the tool name; an unknown verb defaults to write, never to read. golden=tools the kit's unattended map test ran and answered ok (read-only verbs only).",
           "golden": golden, "tools": tools, "live_added": added, "live_removed": removed}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    return out


def check(path=OUT):
    d = json.load(open(path, encoding="utf-8"))
    known = json.load(open(KNOWN, encoding="utf-8"))["tools"]
    t = d["tools"]
    errs = []
    # the known-tools list is the 42.x/43.00 base; live_added / live_removed record the live tools list changes (T-703)
    expected = (set(known) | set(d.get("live_added") or [])) - set(d.get("live_removed") or [])
    if set(t) != expected:
        errs.append("tool list differs from known tools: %d missing, %d extra" % (len(expected - set(t)), len(set(t) - expected)))
    bad = [k for k, c in t.items() if c not in ("read", "scratch", "write", "dangerous")]
    if bad:
        errs.append("unclassed: %s" % bad[:5])
    g = [k for k in d["golden"] if t.get(k) not in ("read", "scratch")]  # golden = unattended map-test calls
    if g:
        errs.append("golden set has write/dangerous tools: %s" % g)
    if not d["golden"]:
        errs.append("golden set empty")
    return errs, d


def build_live(live_path=LIVE_TOOLS, out=LIVE_OUT, class_path=OUT):
    """Class proposal keyed by the FULL dotted live tool name (EditorToolset.ActorToolset.Diff): one entry per live tool.
    A short key shared by several live tools is listed under `collisions`. The class is the class of the short key."""
    data = json.load(open(live_path, encoding="utf-8"))
    names = sorted(t["name"] for t in (data if isinstance(data, list) else data.get("tools") or []))
    classes = json.load(open(class_path, encoding="utf-8"))["tools"]

    def short(name):
        parts = name.split(".")
        return parts[0] + "/" + parts[-1] if len(parts) > 1 else name

    tools = {n: classes.get(short(n)) or classify(short(n)) for n in names}
    shared = {}
    for n in names:
        shared.setdefault(short(n), []).append(n)
    out_data = {"count": len(tools),
                "classes": {c: sum(1 for x in tools.values() if x == c) for c in ("read", "scratch", "write", "dangerous")},
                "legend": "one entry per live tool, keyed by the full dotted name; the class is the class of the short key Toolset/Tool in mcp-tool-class.json",
                "collisions": {k: v for k, v in sorted(shared.items()) if len(v) > 1},
                "tools": tools}
    if out:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out_data, f, indent=1)
            f.write("\n")
    return out_data


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "live":
        d = build_live()
        print(_msg("mcp_tool_class.live_tools_shared_keys") % (d["count"], d["classes"], len(d["collisions"])))
        return 0
    if cmd == "build":
        d = build()
        print(_msg("mcp_tool_class.built_tools_golden") % (d["count"], d["classes"], len(d["golden"])))
        return 0
    errs, d = check()
    print(_msg("mcp_tool_class.tools_classes_golden_read_or") % (d["count"], d["classes"], len(d["golden"]), not any("golden" in e for e in errs)))
    for e in errs:
        print("FAIL", e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
