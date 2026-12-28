#!/usr/bin/env python3
"""Build the four offline MCP battery manifests from the recorded kit data."""
import json
import os
import re
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import mcp_probe_params as Probe  # noqa: E402
import mcp_tool_class as Class  # noqa: E402

DATA = ROOT / "data"
OUT = DATA / "mcp-battery"
INDEX = ROOT / "plan" / "telemetry" / "mcp-battery-2026-11-26" / "_index.json"
KNOWN = ROOT / "project-template" / "Claude" / "hooks" / "mcp-known-tools.json"
RECIPES = ROOT / "user-level-skills" / "mcp-tool-contracts" / "references" / "areas" / "recipes.json"
PROBE_RECIPES = ROOT / "tools" / "data" / "mcp_probe_recipes.generated.json"
SAFE_FIXTURES = ROOT / "tools" / "data" / "mcp_probe_fixtures" / "safe.json"
LIVE_TOOLS = ROOT / "tests" / "data" / "mcp_editor_tools.json"
OPEN_TESTS = ROOT / "docs" / "MCP-OPEN-TESTS.md"
BUGS = ROOT / "BUGS.md"
WAVE_TITLES = {
    1: "Broken or changed tools (failed earlier runs, renamed/retyped arguments, schema changed, open items)",
    2: "New tools, inquiry only (read-only list/get/find/describe/query)",
    3: "Modifying tools on a scratch level, stage then test then read-back then cleanup",
    4: "Left over (dangerous or unknown class): listed with a reason, never run",
}
FIXTURES = {
    "animation_toolset": ["F7 sequence", "/root_example_lab/_MCPTest"],
    "ConsoleToolset": ["scratch log level restored after the call"],
    "EditorToolset": ["F1 scratch level", "F2 mesh set", "F3 material set", "F4 tables", "/root_example_lab/_MCPTest"],
    "editor_toolset": ["F1 scratch level", "one fixed harmless script, owner opt-in"],
    "FortGameplayToolset": ["F9 play session", "running game viewport"],
    "GameplayTagsToolset": ["tag source file name", "one existing tag"],
    "InsightsToolset": ["F9 play session", "running Insights target"],
    "MetaSoundToolset": ["F6 effects", "/root_example_lab/_MCPTest"],
    "MVVMToolset": ["F5 widget set", "/root_example_lab/_MCPTest"],
    "NiagaraToolsets": ["F6 effects", "/root_example_lab/_MCPTest"],
    "PCGToolset": ["F6 effects", "F1 scratch level", "/root_example_lab/_MCPTest"],
    "PhysicsToolsets": ["F2 mesh set", "physics asset", "/root_example_lab/_MCPTest"],
    "SceneCaptureToolset": ["F1 scratch level", "one capture at a time with a liveness check"],
    "SpatialProfilerToolset": ["F9 play session", "released source after sampling"],
    "ToolsetRegistry": ["throwaway skill name"],
    "UMGToolSet": ["F5 widget set", "/root_example_lab/_MCPTest"],
    "ValkyrieFortniteToolset": ["F1 scratch level", "one placed device", "owner opt-in for session tools"],
    "ValkyrieToolset": ["F1 scratch level", "one entity and one component"],
    "VerseFieldsToolset": ["F5 widget set", "F8 Verse scratch"],
    "VerseToolset": ["F8 Verse scratch", "lab-only build"],
    "WidgetAnimationToolset": ["F5 widget set", "/root_example_lab/_MCPTest"],
    "WidgetStaticAnalysisToolset": ["F5 widget set"],
}
BAD_STATUSES = {"error", "missing", "rejected", "refused", "no_answer"}


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_json(path, data):
    write_text(path, json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def read_text(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def short_key(name):
    """Class-file key of a live tool name: first segment / last segment (EditorToolset.ActorToolset.Diff -> EditorToolset/Diff)."""
    parts = str(name or "").split(".")
    return parts[0] + "/" + parts[-1] if len(parts) > 1 else str(name or "")


def load_live(path):
    """Live tool list (tools/list result): {short key: [tool, ...]} with the tools of one key sorted by full name."""
    path = Path(path) if path else None
    if not path or not path.is_file():
        return {}
    data = load_json(path)
    tools = data if isinstance(data, list) else (data.get("tools") or data.get("result", {}).get("tools") or [])
    by_key = {}
    for tool in tools:
        if isinstance(tool, dict) and tool.get("name"):
            by_key.setdefault(short_key(tool["name"]), []).append(tool)
    for items in by_key.values():
        items.sort(key=lambda tool: tool["name"])
    return by_key


def rename_args(args, props):
    """Rename recorded (old 42.x snake_case or shortened) argument names to the live camelCase names.

    A name already in props stays. Otherwise the one property whose normalised name is equal / ends with / starts with
    the old one wins (category -> logCategory, asset_path -> assetPath). No match or several: kept and reported.
    Returns (new args, {old: new}, [unknown names])."""
    names = list(props or {})
    out, renamed, unknown = {}, {}, []
    for old, value in (args or {}).items():
        if old in names or not names:
            out[old] = value
            continue
        wanted = Probe.norm_arg(old)
        matches = [n for n in names if Probe.norm_arg(n) == wanted]
        if not matches:
            matches = [n for n in names if Probe.norm_arg(n).endswith(wanted)]
        if not matches:
            matches = [n for n in names if Probe.norm_arg(n).startswith(wanted)]
        if len(matches) == 1 and matches[0] not in out and matches[0] not in (args or {}):
            out[matches[0]] = value
            renamed[old] = matches[0]
        else:
            out[old] = value
            unknown.append(old)
    return out, renamed, unknown


def reconcile(key, live_tool, args, source, safe):
    """Recorded (probe or recipe) arguments against the live inputSchema of one tool.

    Old names are renamed to the live ones (rename_args). A name that still has no live property means the record is for an
    older or another tool: the arguments are rebuilt from the schema and the dropped names are listed. Required arguments the
    record does not have are filled from the schema. Returns (args, source, needs_fixture, renamed, dropped)."""
    schema = live_tool.get("inputSchema") or {}
    args, renamed, dropped = rename_args(args, schema.get("properties"))
    if args and not schema.get("properties"):
        # T-721: a live tool that takes no arguments cannot take a record made for another tool (a recipe of PCGEditor resolved to the
        # same-named PCGToolset tool): every recorded name is dropped and the arguments are rebuilt from the schema.
        dropped = sorted(set(dropped) | set(args))
    if dropped:
        args, needs = schema_args(key, live_tool, safe)
        return args, "inputSchema (recorded arguments did not fit the live schema)", needs, {}, dropped
    if renamed:
        source += ", renamed to the live names"
    missing = [name for name in (schema.get("required") or []) if name not in args]
    needs = []
    if missing:
        built, built_needs = schema_args(key, live_tool, safe)
        for name in missing:
            args[name] = built[name]
        needs = [name for name in built_needs if name in missing]
        source += ", missing required arguments filled from the live schema"
    return args, source, needs, renamed, []


def schema_args(key, live_tool, safe):
    """Required arguments of one live tool, built from its inputSchema through mcp_probe_params."""
    specs = Probe.arg_specs(live_tool.get("inputSchema") or {})
    args, sources = Probe.build_call(key, specs, safe)
    return args, sorted(name for name, tag in sources.items() if tag == Probe.NEEDS_FIXTURE)


def norm_key(name):
    text = str(name or "").strip()
    if not text:
        return ""
    if "/" in text:
        toolset, tool = text.split("/", 1)
    elif "." in text:
        toolset, tool = text.rsplit(".", 1)
    else:
        return text
    return toolset.rsplit(".", 1)[-1] + "/" + tool


def resolver(keys):
    by_tool = {}
    for key in keys:
        by_tool.setdefault(key.split("/", 1)[-1].lower(), []).append(key)
    known = set(keys)

    def resolve(name):
        text = norm_key(name)
        if text in known:
            return text
        if "/" not in text:
            return ""
        toolset, tool = text.split("/", 1)
        same = [k for k in by_tool.get(tool.lower(), [])
                if k.split("/", 1)[0].lower() == toolset.lower()]
        if len(same) == 1:
            return same[0]
        all_matches = by_tool.get(tool.lower(), [])
        return all_matches[0] if len(all_matches) == 1 else ""

    return resolve


def mentioned(tool, texts):
    name = tool.split("/", 1)[-1]
    pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])", re.I)
    return any(pattern.search(text) for text in texts)


def load_deep_results(path):
    results = {}
    for line in read_text(path).splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or "/" not in cells[0]:
            continue
        if cells[1] in ("ok", "rejected", "no_answer"):
            results[cells[0]] = cells[1]
    return results


def fixture_needs(tool, recipe):
    toolset = tool.split("/", 1)[0]
    needs = list(FIXTURES.get(toolset, ["F1 scratch level", "/root_example_lab/_MCPTest"]))
    if isinstance(recipe, dict):
        for item in recipe.get("needs") or []:
            if isinstance(item, str) and item not in needs:
                needs.append(item)
    return needs


def expected_shape(key, recipe, golden, wave):
    shape = None
    if golden and isinstance(golden.get("expect"), dict):
        shape = dict(golden["expect"])
    elif isinstance(recipe, dict) and isinstance(recipe.get("expect"), dict):
        shape = dict(recipe["expect"])
    else:
        shape = {"error_free": True, "shape_source": "unrecorded; confirm on the live run"}
    if wave == 3:
        shape["read_back_matches_staged_fixture"] = True
    return shape


def wave_counts(rows):
    """Per wave: calls with real arguments, calls that need no argument, NEEDS_FIXTURE (not sent) and skipped (wave 4, never run)."""
    counts = {wave: {"total": 0, "real_args": 0, "no_args_needed": 0, "needs_fixture": 0, "skipped": 0} for wave in range(1, 5)}
    for row in rows:
        wave = int(row["id"][1])
        slot = counts[wave]
        slot["total"] += 1
        if row.get("not_run"):
            slot["skipped"] += 1
        elif row.get("needs_fixture"):
            slot["needs_fixture"] += 1
        elif row["arguments"]:
            slot["real_args"] += 1
        else:
            slot["no_args_needed"] += 1
    return counts


def build(out=None, live_path=None, registry_path=None):
    out = Path(out) if out else OUT
    live = load_live(live_path or LIVE_TOOLS)
    safe = Probe.merge_registry(load_json(SAFE_FIXTURES) if SAFE_FIXTURES.is_file() else {},
                                Probe.load_registry(registry_path))
    class_data = load_json(DATA / "mcp-tool-class.json")
    classes = class_data["tools"]
    resolve = resolver(classes)
    golden_recipes = {}
    for recipe in load_json(DATA / "mcp-golden.json")["recipes"]:
        key = resolve(recipe.get("recipe"))
        if key:
            golden_recipes[key] = recipe
    area_recipes = {}
    for name, recipe in load_json(RECIPES).items():
        key = resolve(name)
        # "auto" recipes hold placeholders, not recorded arguments: the builder keeps reading the live schema for those tools
        if key and isinstance(recipe, dict) and not recipe.get("auto"):
            area_recipes[key] = recipe
    probe_recipes = load_json(PROBE_RECIPES)
    battery = load_json(INDEX)
    battery_rows = {row["tool"]: row for row in battery["rows"]}
    known = load_json(KNOWN)["tools"]
    texts = [read_text(OPEN_TESTS), read_text(BUGS)]
    deep_path = Path(os.environ.get("UEFN_MCP_DEEP_TESTS")
                     or (ROOT / "Claude" / "_spike" / "mcp-map-43" / "DEEP-TESTS.md"))
    deep_results = load_deep_results(deep_path)
    waves = {1: [], 2: [], 3: [], 4: []}
    # one entry per live tool (key, live tool, first of its key); a key shared by several live tools keeps the
    # recorded golden/probe/recipe data on the first one only, the others are built from their own inputSchema
    entries = [(key, tool, number == 0) for key in sorted(live) for number, tool in enumerate(live[key])]
    entries += [(key, None, True) for key in sorted(set(classes) - set(live))]
    for key, live_tool, first in entries:
        kind = classes.get(key) or Class.classify(key)
        recipe = area_recipes.get(key) if first else None
        golden = golden_recipes.get(key) if first else None
        probe = (probe_recipes.get(key) or {}) if first else {}
        probe_info = probe.get("probe") or {}
        call = probe_info.get("call") or {}
        index_row = battery_rows.get(key) or {}
        known_status = str((known.get(key) or {}).get("s") or "")
        args = {}
        needs = []
        renamed = {}
        unknown = []
        source = "none: no recorded schema; probe before any live call"
        if golden:
            args = dict(golden.get("args") or {})
            source = "data/mcp-golden.json"
        elif isinstance(call.get("arguments"), dict) and call["arguments"]:
            args = dict(call["arguments"])
            source = "tools/mcp_probe_params.py"
            if live_tool:
                args, source, needs, renamed, unknown = reconcile(key, live_tool, args, source, safe)
        elif isinstance(recipe, dict) and isinstance(recipe.get("args"), dict):
            args = dict(recipe["args"])
            source = "recipes.json (recorded arguments)"
            if live_tool:
                args, source, needs, renamed, unknown = reconcile(key, live_tool, args, source, safe)
        elif live_tool:
            args, needs = schema_args(key, live_tool, safe)
            source = "inputSchema"
        bad = (index_row.get("status") in BAD_STATUSES or known_status in BAD_STATUSES
               or bool((probe_info.get("fix") or {}) or (probe_info.get("unknown") or []))
               or isinstance(recipe, dict) and recipe.get("status") in ("unverified", "avoid", "not-working")
               or deep_results.get(key) == "no_answer"
               or mentioned(key, texts))
        if kind == "dangerous":
            wave = 4
            reason = "dangerous class: high-risk change or editor/session control; listed only, never run offline"
        elif kind != "read":
            wave = 3
            reason = ("%s class: modifies the scratch level or assets; stage, test, read back and remove"
                      % kind)
        elif golden is not None:
            wave = 2
            reason = "golden set standing check: read-only inquiry, re-run at the end of the battery"
        elif bad:
            wave = 1
            why = []
            if index_row.get("status") in BAD_STATUSES:
                why.append("battery status %s" % index_row["status"])
            if known_status in BAD_STATUSES:
                why.append("known-tools status %s" % known_status)
            if (probe_info.get("fix") or {}) or (probe_info.get("unknown") or []):
                why.append("renamed or retyped arguments from tools/mcp_probe_params.py")
            if isinstance(recipe, dict) and recipe.get("status") in ("unverified", "avoid", "not-working"):
                why.append("recipe status %s" % recipe.get("status"))
            if deep_results.get(key) == "no_answer":
                why.append("deep test was silent (no_answer)")
            if mentioned(key, texts):
                why.append("open item in MCP-OPEN-TESTS.md or BUGS.md")
            if not why:
                why.append("schema hash changed in the latest mcp-diff (offline evidence unavailable)")
            reason = "broken or changed: " + "; ".join(why)
        else:
            wave = 2
            if deep_results.get(key) == "rejected":
                reason = ("read-only inquiry: deep test rejected only made-up arguments, so the tool is alive; "
                          "probe valid arguments before the query")
            elif index_row.get("status") == "needs-args":
                reason = "read-only inquiry: alive but never called with valid arguments; probe before the query"
            else:
                reason = "read-only inquiry: listed/get/find/describe/query, no recorded failure or change"
        full = live_tool["name"] if live_tool else key
        row = {
            "id": "w%d-%03d" % (wave, len(waves[wave]) + 1),
            "tool": full,
            "alias": key,
            "toolset": full.rsplit(".", 1)[0] if live_tool and "." in full else key.split("/", 1)[0],
            "recipe": key,
            "class": kind,
            "arguments": args,
            "args": args,
            "arguments_source": source,
            "fixture_needs": fixture_needs(key, recipe),
            "expected_shape": expected_shape(key, recipe, golden, wave),
            "reason": reason,
            "writes": kind != "read",
        }
        if renamed:
            row["renamed_args"] = renamed
        if unknown:
            row["dropped_args"] = unknown
        if needs:
            row["needs_fixture"] = needs
            row["status"] = "NEEDS_FIXTURE"
        if wave == 3:
            cleanup = recipe.get("cleanup") if isinstance(recipe, dict) else ""
            row["scratch_level"] = True
            row["staged_fixture_first"] = True
            row["steps"] = {
                "stage": "create the staged fixture in the scratch level: " + ", ".join(row["fixture_needs"]),
                "test": "call the tool with the recorded arguments and the scratch-level flag",
                "read_back": "read the staged fixture back and compare it with expected_shape",
                "cleanup": cleanup if isinstance(cleanup, str) and cleanup.strip()
                else "remove the staged fixture and confirm with a read tool that it is gone",
            }
        if wave == 4:
            row["not_run"] = True
        else:
            row["not_run"] = False
        waves[wave].append(row)
    counts = wave_counts([row for wave in range(1, 5) for row in waves[wave]])
    out.mkdir(parents=True, exist_ok=True)
    for wave in range(1, 5):
        manifest = {
            "wave": wave,
            "title": WAVE_TITLES[wave],
            "order": "WAVE 1 -> WAVE 2 -> WAVE 3 -> WAVE 4; stage before read-back for fixture-dependent tools",
            "count": len(waves[wave]),
            "tests": waves[wave],
        }
        write_json(out / ("wave-%d.json" % wave), manifest)
    lines = [
        "# MCP battery manifests",
        "",
        "Offline fixtures for the four waves. Built from data/mcp-tool-class.json (@KEYS@ keys, @LIVE@ live tools in tests/data/mcp_editor_tools.json), the 2026-11-26 read-only battery, mcp-known-tools.json, recipes.json, data/mcp-golden.json, tools/mcp_probe_params.py output, docs/MCP-OPEN-TESTS.md, BUGS.md and DEEP-TESTS.md (parsed from UEFN_MCP_DEEP_TESTS when supplied). No editor call was made.",
        "",
        "| Wave | Tools | What it does |",
        "|---|---:|---|",
    ]
    for wave in range(1, 5):
        lines.append("| %d | %d | %s |" % (wave, len(waves[wave]), WAVE_TITLES[wave]))
    lines += [
        "",
        "Calls by argument state (one row per live tool; arguments built from the live inputSchema):",
        "",
        "| Wave | Tools | With real arguments | No argument needed | NEEDS_FIXTURE (not sent) | Skipped (never run) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for wave in range(1, 5):
        c = counts[wave]
        lines.append("| %d | %d | %d | %d | %d | %d |" % (wave, c["total"], c["real_args"], c["no_args_needed"],
                                                          c["needs_fixture"], c["skipped"]))
    lines.append("| all | %d | %d | %d | %d | %d |" % tuple(sum(counts[w][k] for w in counts) for k in
                                                       ("total", "real_args", "no_args_needed", "needs_fixture", "skipped")))
    lines += [
        "",
        "Fixed order: WAVE 1 broken or changed tools first; WAVE 2 new read-only tools, inquiry only; WAVE 3 modifying tools on a scratch level only; WAVE 4 dangerous or unknown tools, listed with a reason and NOT run. When a modifying or reading tool needs an asset or actor, WAVE 3 stages the fixture first, then tests the read, then removes it.",
        "",
        "Every row carries tool (the full dotted live name), alias (the old short key Toolset/Tool), class, arguments, fixture_needs, expected_shape and reason. A WAVE 3 row also carries scratch_level, staged_fixture_first and explicit stage -> test -> read_back -> cleanup steps. A write row without cleanup is refused by tools/validate_mcp_battery.py. WAVE 4 rows carry not_run: true.",
        "",
        "Arguments come from data/mcp-golden.json for golden tools, then from the recorded probes and recipes (renamed to the live names and checked against the live inputSchema; names that do not fit are dropped and listed in dropped_args), then from the live inputSchema through tools/mcp_probe_params.py (arguments_source says inputSchema). A reference object gets {refPath: path} from the fixture registry (data/mcp-fixture-registry.json) or tools/data/mcp_probe_fixtures/safe.json; with no real path the row says NEEDS_FIXTURE and the runner does not send it (status skipped, never counted as a rejection). The golden set is never altered: validator checks its arguments and expected shape.",
        "",
        "DEEP-TESTS.md rows marked rejected are treated as alive tools that only received made-up arguments, so they stay in WAVE 2 with a probe-first reason; only no_answer rows are broken and go to WAVE 1. No plan/telemetry/mcp-diff-*.json exists in this checkout, so 'schema hash changed in mcp-diff' is recorded only as a possible reason when another source actually marks the tool broken; no tool is put in WAVE 1 on a guessed diff.",
        "",
        "Run offline validation: `python tools/validate_mcp_battery.py`. Run one wave through the existing runner with `python tools/mcp_battery.py --manifest data/mcp-battery/wave-N.json --out DIR --runner FIXTURE.py` (add `--scratch-level` only for WAVE 3, never for WAVE 4).",
        "",
    ]
    write_text(out / "README.md", "\n".join(lines).replace("@KEYS@", str(len(classes))).replace("@LIVE@", str(len(entries))))
    return [len(waves[n]) for n in range(1, 5)]


def main():
    counts = build()
    print(_msg("build_mcp_battery_manifests.mcp_battery_manifests_wave1_wave2") %
          (counts[0], counts[1], counts[2], counts[3], sum(counts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
