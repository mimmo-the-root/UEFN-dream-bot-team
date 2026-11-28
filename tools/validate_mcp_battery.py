#!/usr/bin/env python3
"""Validate the offline MCP battery manifests without calling the editor."""
import json
import sys
from pathlib import Path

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
            rid = row.get("id")
            if rid in ids:
                problems.append("duplicate manifest id %r in wave %d" % (rid, wave))
            ids.add(rid)
            if not tool:
                problems.append("wave %d row %r has no tool" % (wave, rid))
                continue
            if tool not in classes:
                problems.append("%s in wave %d is not one of the 807 tools" % (tool, wave))
            else:
                if tool in seen:
                    problems.append("%s is in two waves: %d and %d" % (tool, seen[tool], wave))
                else:
                    seen[tool] = wave
                rows[tool] = row
                if row.get("class") != classes[tool]:
                    problems.append("%s class %r does not match %r" % (tool, row.get("class"), classes[tool]))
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
    for tool in classes:
        if tool not in seen:
            problems.append("%s is in no wave and has no listed reason" % tool)
    for tool, recipe in golden.items():
        row = rows.get(tool)
        if row is None:
            problems.append("golden set tool %s is missing from all waves" % tool)
            continue
        if seen.get(tool) == 4:
            problems.append("golden set tool %s is in wave 4" % tool)
        if row.get("arguments") != recipe.get("args"):
            problems.append("golden set tool %s has altered arguments" % tool)
        if row.get("expected_shape") != recipe.get("expect"):
            problems.append("golden set tool %s has an altered expected shape" % tool)
        if row.get("class") != "read":
            problems.append("golden set tool %s is not read-only" % tool)
    return problems


def main():
    problems = validate()
    if problems:
        print("mcp battery manifests INVALID (%d problems)" % len(problems))
        for problem in problems:
            print("  " + problem)
        return 1
    print("mcp battery manifests OK (807 tools in exactly one wave; golden set unchanged)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
