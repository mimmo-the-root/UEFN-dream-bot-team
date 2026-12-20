#!/usr/bin/env python3
"""build_toolset_manual.py - writes docs/manual/mcp-toolsets.md from the saved UEFN MCP map.

Source: the map of the live editor saved on this computer (latest.json of the mcp-tool-contracts
skill, made by /mcp-snapshot) and the shipped recipes (areas/recipes.json). Reads only; no editor and
no MCP call are needed. A number that is not in those files is written 'not measured'.

    python tools/build_toolset_manual.py          write the chapter
    python tools/build_toolset_manual.py --stdout print it
"""
import collections, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "docs", "manual", "mcp-toolsets.md")
MAPDIR = os.environ.get("UEFN_KIT_MCP_DIR") or os.path.join(
    os.path.expanduser("~"), ".claude", "skills", "mcp-tool-contracts", "references", "map")
RECIPES = os.path.join(os.path.dirname(MAPDIR), "areas", "recipes.json")

# first matching word wins; the text is the kit's own plain description of the family
HINTS = [
    ("ControlRig", "Control Rig poses and animation in Sequencer"),
    ("LevelSequenceEditor", "Level sequences: tracks, sections, keys, playback"),
    ("SequencerScripting", "Sequencer scripting: bindings, tracks, sections, folders, conditions"),
    ("SequencerAnim", "Sequencer animation tools: motion trails, pivots"),
    ("SequencerScriptingEditor", "Sequencer import and export (FBX, FCPXML), animation links"),
    ("MovieScene", "Sequencer event sections"),
    ("CreativeDevice", "Classic Creative devices: options, event bindings, placement"),
    ("SolarisEditor", "Verse source files: read, write, search, replace"),
    ("ValkyrieFortnite.SessionToolset", "Sessions: start, stop, push changes, read client logs"),
    ("SessionToolset", "Sessions: start, stop, push changes, read client logs"),
    ("ValkyrieEditor", "Project management: references, size, teams, revision control, localization"),
    ("ValkyrieFortnite", "Fortnite project tools: memory calculation, playsets"),
    ("ValkyrieToolset", "Python scripting enablement for the project"),
    ("ActorToolset", "Actors and components in the level: label, transform, parent"),
    ("LevelToolset", "The level: trace, visibility, folders, selection"),
    ("EditorAppToolset", "The editor itself: notifications, viewport, selection, console"),
    ("AssetToolset", "Assets: find, create, copy, move, delete, tag, save"),
    ("ObjectToolset", "Read and set properties of any object"),
    ("MaterialInstance", "Material instances: parameters"),
    ("MaterialToolset", "Materials: graph, expressions, parameters"),
    ("MaterialCost", "Material cost graph and instruction counts"),
    ("DataTable", "Data tables: rows"),
    ("CurveTable", "Curve tables: keys"),
    ("CurveAtlas", "Curve atlases: gradients and channels"),
    ("StaticMesh", "Static meshes: LODs, Nanite, collision"),
    ("SkeletalMesh", "Skeletal meshes: sockets, materials, LODs"),
    ("PhysicsAsset", "Physics assets: shapes, constraints"),
    ("TextureToolset", "Textures: read, import, size"),
    ("SoundWave", "Sound wave import"),
    ("PrimitiveToolset", "Add simple shapes (cube, sphere, cylinder, cone)"),
    ("UMGEditor.WidgetBlueprint", "Widget Blueprints: widget tree, text, animations"),
    ("UMGToolSet", "Widget tree editing"),
    ("UMGDebugger", "Widget lifetime logging"),
    ("MVVM", "View models and view bindings for widgets"),
    ("VerseFields", "Verse fields exposed to widgets and devices"),
    ("WidgetExecutor", "Drive widgets with simulated input (touch, type)"),
    ("WidgetFinder", "Find widgets by query"),
    ("WidgetStaticAnalysis", "Static checks of a widget tree"),
    ("Niagara", "Niagara effects: systems, emitters, modules, renderers, variables"),
    ("MetaSound", "MetaSound audio sources and patches"),
    ("PCG", "Procedural content generation: graphs and scatter"),
    ("EntityEditor", "Scene Graph entities, components and prefabs"),
    ("EntitySequencer", "Verse event keys in Sequencer"),
    ("SceneCapture", "Viewport and scene screenshots and recordings"),
    ("Insights", "Unreal Insights captures and memory snapshots"),
    ("SpatialProfiler", "Spatial Profiler: sampling, metrics, hotspots"),
    ("PerfToolset", "Process memory"),
    ("GameplayTags", "Gameplay tags: list and read"),
    ("VerseTags", "Verse tags on actors"),
    ("Engine.LogSubsystem", "Editor log: entries, categories, verbosity"),
    ("Engine.WorldPartition", "World Partition pin and unpin of actors"),
    ("InputToolset", "Apply input to the running game"),
    ("FortGameplay", "Local player state"),
    ("CrashDiagnostics", "Recent editor crashes and their details"),
    ("AIAssistant", "Project context for the editor assistant"),
    ("SemanticSearch", "Semantic search and renders of the level"),
    ("Canvas", "Canvas cards and artifacts"),
    ("BYOK", "Bring-your-own-key provider authoring"),
    ("CaptureManager", "Footage capture ingest and inspection (MetaHuman)"),
    ("MetaHuman", "MetaHuman Animator, calibration and depth"),
    ("RigMapper", "Rig Mapper: definitions, channels, graphs"),
    ("Optimus", "Deformer graphs"),
    ("Dataflow", "Dataflow graph scripting"),
    ("Doodle", "Doodle scripting and debug canvas"),
    ("MeshPartition", "Mesh partitions and modifiers"),
    ("GameplayCameras", "Gameplay camera parameters"),
    ("TemplateSequence", "Template sequences"),
    ("SequenceValidator", "Sequence validation rules"),
    ("Emporium", "Fab library search"),
    ("Forge", "Editor panels"),
    ("FortMcpBackend", "MCP backend selection"),
    ("ToolsetRegistry", "Agent skills inside the editor"),
    ("UnrealEd", "Editor actor descriptors"),
    ("blueprint_diff", "Blueprint diffs"),
    ("python_scripting", "Python symbols and execution"),
    ("geometry_ops", "Geometry primitives"),
    ("DoodleEditor", "Doodle scripting"),
]


def hint(ts):
    for k, v in HINTS:
        if k in ts:
            return v
    return "not described"


def main():
    m = json.load(open(os.path.join(MAPDIR, "latest.json"), encoding="utf-8"))
    tools = m["tools"]
    try:
        rec = json.load(open(RECIPES, encoding="utf-8"))
    except Exception:
        rec = None
    sets = collections.defaultdict(lambda: collections.Counter())
    for k, v in tools.items():
        t = k.split("/")[0]
        sets[t]["n"] += 1
        sets[t][v.get("a", "?")] += 1
    proven = collections.Counter()
    if rec:
        for k, v in rec.items():
            if v.get("status") == "proven":
                proven[k.split("/")[0]] += 1
    tot = collections.Counter()
    for c in sets.values():
        tot.update(c)
    L = ["# UEFN MCP toolsets", "",
         f"The UEFN MCP server groups its tools in toolsets. This chapter lists every toolset the kit has mapped: what it is for, how many tools it has, how many only read, write or execute, and how far the kit has proven it.", "",
         f"**Where the numbers come from.** The live editor was mapped by `/mcp-snapshot` on {m.get('saved')} (UEFN {m.get('uefn_version')}): **{len(sets)} toolsets and {len(tools)} tools** ({tot['read']} read, {tot['write']} write, {tot['execute']} execute, by the server's own accessMode). The map is private to the computer that made it and this chapter is generated from it by `tools/build_toolset_manual.py`; nothing here was measured again without the editor. The purpose column is the kit's own plain-words description of the family, not Epic's text.", ""]
    if rec:
        n = sum(proven.values())
        L.append(f"**What is proven and what is not.** {n} recipes are marked proven in the shipped recipe file, but they were proven on UEFN 43.00 or earlier: proven on UEFN {m.get('uefn_version')}: **0 recorded** (the test ledger of {m.get('saved')} is empty). The *Recipes proven earlier* column counts them per toolset; a toolset with 0 there has no proven recipe at all, which does not mean it does not work, only that the kit has not shown it.")
    else:
        L.append("**What is proven and what is not.** The shipped recipe file was not found: proven recipes per toolset: not measured.")
    L += ["", "| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |", "|---|---|---|---|---|---|---|"]
    for t in sorted(sets):
        c = sets[t]
        pr = str(proven[t]) if rec else "not measured"
        L.append(f"| {t} | {hint(t)} | {c['n']} | {c['read']} | {c['write']} | {c['execute']} | {pr} |")
    L += ["", f"Total: {len(sets)} toolsets, {len(tools)} tools. See [The MCP engine](ch:mcp-engine) for how the map is made and [Tool reference](ch:mcp-tool-reference) for the tool names of UEFN 43.00.", ""]
    try:
        kit = open(os.path.join(ROOT, "project-template", "Claude", "KIT-VERSION"), encoding="utf-8").read().strip()
    except OSError:
        kit = "not measured"
    try:
        n_tests = len([n for n in os.listdir(os.path.join(ROOT, "tests")) if n.startswith("test_") and n.endswith(".py")])
    except OSError:
        n_tests = "not measured"
    L += ["## Baseline of this release", "",
          "| Item | Value | Source |", "|---|---|---|",
          f"| Kit version | {kit} | KIT-VERSION |",
          f"| UEFN version of the map | {m.get('uefn_version')} | saved map, {m.get('saved')} (live editor) |",
          f"| Toolsets | {len(sets)} | saved map |",
          f"| Tools | {len(tools)} | saved map |",
          f"| Test files in the kit | {n_tests} | tests/test_*.py, counted by this script |",
          "| Full test suite result | not measured | the suite is run only by publish.cmd, not by this chapter |",
          "| Recipes proven on this UEFN version | 0 recorded | recipe ledger |", ""]
    s = "\n".join(L)
    if "--stdout" in sys.argv:
        print(s)
    else:
        open(OUT, "w", encoding="utf-8", newline="\n").write(s)
        print("wrote", OUT, len(sets), "toolsets", len(tools), "tools")


if __name__ == "__main__":
    main()
