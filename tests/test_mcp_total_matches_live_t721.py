#!/usr/bin/env python3
"""T-721: the MCP numbers must match the live tool list.
(1) mcp_map.fetch kept ONE entry per Toolset/ShortName, so tools that share a short name inside one toolset overwrote each other
    (live list 1429, saved map 1402). Now every live tool has its own key (the second one gets "#<class>").
(2) console_state.mcp_numbers said "class file missing" in a project, because the class file lives in the kit repo. With no class file and no
    explicit path it now takes the total from the saved MCP map; an explicit missing path still gives None (test_console_state_mcp)."""
import json, os, sys, tempfile, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import mcp_map as M
import console_state as cs
import toolset_diff as td

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if not ok else ""))
    if not ok:
        fails.append(name)


class Fake:
    """A direct-mode server (no list_toolsets): five tools, two pairs share a short name inside one toolset."""
    def __init__(self, names):
        self.names = names

    def start(self):
        pass

    def list_tools(self):
        return [{"name": n, "description": "d", "inputSchema": {"type": "object", "properties": {}}} for n in self.names]


names = ["Seq.BindingExt.GetTracks", "Seq.SequenceExt.GetTracks", "Seq.SequenceExt.GetBindings", "Ed.A.Diff", "Ed.B.Diff", "Ed.C.Diff"]
catalog, entries, mode, meta = M.fetch(Fake(names), time.time() + 5)
check("direct mode keeps one entry per live tool", mode == "direct" and len(entries) == len(names) == len(catalog), (len(entries), sorted(entries)))
check("the first tool keeps the plain key, the next ones get #<class>", "Seq/GetTracks" in entries and "Seq/GetTracks#SequenceExt" in entries
      and "Ed/Diff#B" in entries and "Ed/Diff#C" in entries, sorted(entries))
check("every entry still calls its own full name", sorted(e["call"] for e in entries.values()) == sorted(names))
check("the toolset and the short name of a '#' key stay readable", entries["Seq/GetTracks#SequenceExt"]["toolset"] == "Seq" and entries["Seq/GetTracks#SequenceExt"]["name"] == "GetTracks")
check("short() of a '#' key is its tool name plus the class mark", td.short("Seq/GetTracks#SequenceExt").startswith("GetTracks"))

# --- console: no class file, no path given -> total from the saved MCP map
home = tempfile.mkdtemp(prefix="cs-map-")
mapdir = os.path.join(home, "map")
os.makedirs(mapdir)
json.dump({"tools": {"A/One": {}, "A/Two": {}, "B/Three": {}}}, open(os.path.join(mapdir, "latest.json"), "w"))
real_default = td.default_dir
td.default_dir = lambda: mapdir
try:
    claude = os.path.join(tempfile.mkdtemp(prefix="cs-nocls-"), "Claude")
    os.makedirs(os.path.join(claude, "logs"))
    saved = cs._class_file
    cs._class_file = lambda c, g=None: ""        # a project: the kit data folder is not there
    m = cs.mcp_numbers(claude)
    cs._class_file = saved
    check("no class file in a project: total comes from the saved MCP map", m["total"] == 3 and m.get("total_source") == "saved MCP map", m)
    check("the line says where the number comes from", "3 live tools (saved MCP map)" in m["text"] and "class file missing" not in m["text"], m["text"])
    m = cs.mcp_numbers(claude, class_file=os.path.join(tempfile.gettempdir(), "nope-no-class.json"))
    check("an explicit missing path still gives None (never a made-up number)", m["total"] is None and m["status"] == "no-class-file", m)
finally:
    td.default_dir = real_default

print("%d failed" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
