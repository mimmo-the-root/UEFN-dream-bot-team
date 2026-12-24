#!/usr/bin/env python3
"""Validate the offline MCP battery manifests without calling the editor."""
import json
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import mcp_battery  # noqa: E402
from build_mcp_battery_manifests import resolver  # noqa: E402

BATTERY = "mcp-battery"
WAVE_FILES = {n: "wave-%d.json" % n for n in range(1, 5)}
STEPS = ("stage", "test", "read_back", "cleanup")


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def text(value):
    return value if isinstance(value, str) and value.strip() else ""


def live_names(root):
    """Names of the live tools when the captured tool list is part of the checkout, else None (offline checks only)."""
    path = Path(root) / "tests" / "data" / "mcp_editor_tools.json"
    if not path.is_file():
        return None
    data = load_json(path)
    items = data if isinstance(data, list) else (data.get("tools") or [])
    return {item["name"] for item in items if isinstance(item, dict) and item.get("name")}


def validate(root=ROOT):
    root = Path(root)
    data = root / "data"
    classes = load_json(data / "mcp-tool-class.json")["tools"]
    resolve = resolver(classes)
    golden = {}
    for recipe in load_json(data / "mcp-golden.json")["recipes"]:
        key = resolve(recipe.get("recipe"))
        if key:
            golden[key] = recipe
    problems = []
    seen = {}
    rows = {}
    by_alias = {}
    ids = set()
    for wave, filename in WAVE_FILES.items():
        path = data / BATTERY / filename
        manifest = load_json(path)
        tests = manifest.get("tests") or []
        if manifest.get("wave") != wave:
            problems.append("wave %d manifest has wave field %r" % (wave, manifest.get("wave")))
        if manifest.get("count") != len(tests):
            problems.append("wave %d count %r does not match %d rows" % (wave, manifest.get("count"), len(tests)))
        try:
            loaded = mcp_battery.load_manifest(str(path))
            if len(loaded) != len(tests):
                problems.append("wave %d runner loaded %d rows, manifest has %d" % (wave, len(loaded), len(tests)))
        except Exception as exc:
            problems.append("wave %d runner load failed: %s" % (wave, exc))
        for row in tests:
            tool = row.get("tool")
            alias = row.get("alias") or tool
            rid = row.get("id")
            if rid in ids:
                problems.append("duplicate manifest id %r in wave %d" % (rid, wave))
            ids.add(rid)
            if not tool:
                problems.append("wave %d row %r has no tool" % (wave, rid))
                continue
            if alias not in classes:
                problems.append("%s in wave %d is not one of the %d tools" % (tool, wave, len(classes)))
            else:
                if tool in seen:
                    problems.append("%s is in two waves: %d and %d" % (tool, seen[tool], wave))
                else:
                    seen[tool] = wave
                rows[tool] = row
                by_alias.setdefault(alias, []).append(row)
                if row.get("class") != classes[alias]:
                    problems.append("%s class %r does not match %r" % (tool, row.get("class"), classes[alias]))
            if not text(row.get("reason")):
                problems.append("%s in wave %d has no listed reason" % (tool, wave))
            args = row.get("arguments")
            if not isinstance(args, dict):
                problems.append("%s in wave %d has no arguments object" % (tool, wave))
            elif row.get("args") != args:
                problems.append("%s in wave %d has runner args out of sync with arguments" % (tool, wave))
            if row.get("not_run") is not (wave == 4):
                problems.append("%s not_run flag %r is wrong for wave %d" % (tool, row.get("not_run"), wave))
            if wave in (1, 2) and row.get("class") != "read":
                problems.append("%s is a write tool in wave %d" % (tool, wave))
            if wave == 3:
                if row.get("class") not in ("scratch", "write"):
                    problems.append("%s in wave 3 has class %r, expected scratch or write" % (tool, row.get("class")))
                if row.get("scratch_level") is not True:
                    problems.append("%s in wave 3 lacks the scratch-level flag" % tool)
                if row.get("staged_fixture_first") is not True:
                    problems.append("%s in wave 3 does not stage the fixture first" % tool)
                if not row.get("fixture_needs"):
                    problems.append("%s in wave 3 has no fixture needs" % tool)
                steps = row.get("steps") or {}
                for step in STEPS:
                    if not text(steps.get(step)):
                        problems.append("%s in wave 3 lacks the %s step" % (tool, step))
            if row.get("writes") and not row.get("not_run") and not text((row.get("steps") or {}).get("cleanup")):
                problems.append("%s writes but has no cleanup" % tool)
            if wave == 4 and row.get("class") != "dangerous":
                problems.append("%s in wave 4 has class %r, expected dangerous" % (tool, row.get("class")))
    for key in classes:
        if key not in by_alias:
            problems.append("%s is in no wave and has no listed reason" % key)
    live = live_names(root)
    if live is not None:
        for name in sorted(live - set(seen)):
            problems.append("%s is a live tool with no row in any wave" % name)
        for name in sorted(set(seen) - live):
            problems.append("%s has a row but is not a live tool" % name)
    for key, recipe in golden.items():
        candidates = by_alias.get(key) or []
        if not candidates:
            problems.append("golden set tool %s is missing from all waves" % key)
            continue
        row = next((r for r in candidates if r.get("arguments") == recipe.get("args")), None)
        if row is None:
            problems.append("golden set tool %s has altered arguments" % key)
            row = candidates[0]
        if row.get("expected_shape") != recipe.get("expect"):
            problems.append("golden set tool %s has an altered expected shape" % key)
        if seen.get(row.get("tool")) == 4:
            problems.append("golden set tool %s is in wave 4" % key)
        if row.get("class") != "read":
            problems.append("golden set tool %s is not read-only" % key)
    return problems


def main():
    problems = validate()
    if problems:
        print(_msg("validate_mcp_battery.mcp_battery_manifests_invalid_problems") % len(problems))
        for problem in problems:
            print("  " + problem)
        return 1
    print(_msg("validate_mcp_battery.mcp_battery_manifests_ok_every"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
