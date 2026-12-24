#!/usr/bin/env python3
"""Discover MCP tool argument names, types, enums and minimal safe calls from server fixtures."""
import argparse
import json
import os
import re
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / "project-template" / "Claude" / "hooks"
if str(HOOKS) not in sys.path:
    sys.path.insert(0, str(HOOKS))
DEFAULT_FIXTURES = ROOT / "tools" / "data" / "mcp_probe_fixtures"
DEFAULT_RECIPES = ROOT / "tools" / "data" / "mcp_probe_recipes.generated.json"
DEFAULT_REGISTRY = ROOT / "data" / "mcp-fixture-registry.json"
NEEDS_FIXTURE = "NEEDS_FIXTURE"  # source tag: no real value is known, the call must not be sent
RENAMES = ("logCategory", "baseClass", "assetPath", "dataTable")
READ_VERBS = ("get", "list", "find", "search", "query", "read", "describe", "check", "count", "is")
NEVER = re.compile(r"\b(delete|remove|set|create|update|write|save|start|stop|run|execute|python|push|publish|spawn|import|compile|build)\b", re.I)


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_fixtures(path):
    path = Path(path).expanduser()
    if path.is_dir():
        parts = {p.stem: load_json(p) for p in sorted(path.glob("*.json"))}
        data = {"safe": parts.get("safe", {}), "recipes": parts.get("recipes", {}), "golden": parts.get("golden", {})}
        for name in ("tools", "refused"):
            value = parts.get(name, {})
            data[name] = value if isinstance(value, list) else value
    else:
        data = load_json(path)
    tools = data.get("tools") if isinstance(data.get("tools"), list) else None
    if tools is None:
        holder = data.get("tools") if isinstance(data.get("tools"), dict) else data
        tools = holder.get("tools") or holder.get("result", {}).get("tools") or []
    refused = data.get("refused") if isinstance(data.get("refused"), list) else None
    if refused is None:
        holder = data.get("refused") if isinstance(data.get("refused"), dict) else data
        refused = holder.get("responses") or holder.get("calls") or holder.get("results") or []
    recipes = data.get("recipes") if isinstance(data.get("recipes"), dict) else {}
    if "recipes" in recipes:
        recipes = recipes["recipes"]
    return {"tools": tools, "refused": refused, "safe": data.get("safe") or {}, "recipes": recipes, "golden": data.get("golden") or {}}


def norm_tool(name):
    text = str(name or "").strip()
    if not text:
        return ""
    if "/" in text or "." in text:
        return text
    if "_" in text:
        head, tail = text.split("_", 1)
        if head and tail and head[0].isupper():
            return head + "/" + tail
    return text


def norm_arg(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def json_blocks(text):
    blocks = []
    cursor = 0
    while True:
        start = text.find("{", cursor)
        if start < 0:
            return blocks
        depth = 0
        quoted = False
        escaped = False
        end = None
        for pos in range(start, len(text)):
            char = text[pos]
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            if char == '"':
                quoted = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = pos + 1
                    break
        if end is None:
            return blocks
        try:
            blocks.append(json.loads(text[start:end]))
        except ValueError:
            pass
        cursor = end


def schema_of(obj):
    if not isinstance(obj, dict):
        return None
    for key in ("inputSchema", "input_schema", "parameters", "schema", "arguments"):
        value = obj.get(key)
        if isinstance(value, dict) and ("properties" in value or "required" in value or value.get("type") == "object"):
            return value
    if "properties" in obj or "required" in obj:
        return obj
    return None


def schema_from_text(text):
    if not isinstance(text, str):
        return None
    for block in json_blocks(text):
        found = schema_of(block)
        if found:
            return found
        content = block.get("content") if isinstance(block, dict) else None
        if isinstance(content, list):
            for item in content:
                found = schema_from_text(item.get("text")) if isinstance(item, dict) else None
                if found:
                    return found
    return None


def echoed_schemas(responses):
    out = {}
    for item in responses:
        if not isinstance(item, dict):
            continue
        result = item.get("result") if isinstance(item.get("result"), dict) else item
        content = result.get("content") if isinstance(result, dict) else None
        texts = []
        if isinstance(content, list):
            texts = [entry.get("text") for entry in content if isinstance(entry, dict)]
        texts.extend([item.get("text"), item.get("error"), result.get("text")])
        text = next((t for t in texts if isinstance(t, str) and "{" in t), "")
        schema = schema_from_text(text)
        if not schema:
            continue
        tool = ""
        for holder in (item, result, item.get("params") or {}):
            if not isinstance(holder, dict):
                continue
            for key in ("tool", "name", "tool_name"):
                if holder.get(key):
                    tool = norm_tool(holder[key])
                    break
            if tool:
                break
        if not tool:
            match = re.search(r"(?:tool|for)\s+([A-Za-z][\w.]*(?:/|_)\w+)", text)
            tool = norm_tool(match.group(1)) if match else ""
        if tool:
            out[tool] = schema
    return out


def merge_schema(base, echo):
    base = base if isinstance(base, dict) else {}
    echo = echo if isinstance(echo, dict) else {}
    merged = dict(base)
    merged.update(echo)
    props = dict(base.get("properties") or {})
    props.update(echo.get("properties") or {})
    required = list(dict.fromkeys(list(base.get("required") or []) + list(echo.get("required") or [])))
    merged["type"] = "object"
    merged["properties"] = props
    merged["required"] = required
    return merged


def collect_entries(fixtures):
    echoes = echoed_schemas(fixtures["refused"])
    entries = {}
    for tool in fixtures["tools"]:
        if not isinstance(tool, dict):
            continue
        key = norm_tool(tool.get("name"))
        if not key:
            continue
        schema = tool.get("inputSchema") or tool.get("input_schema") or {}
        source = "tools/list"
        if key in echoes:
            schema = merge_schema(schema, echoes[key])
            source = "tools/list+refused-echo" if tool.get("inputSchema") else "refused-echo"
        annotations = tool.get("annotations") if isinstance(tool.get("annotations"), dict) else {}
        readonly = bool(annotations["readOnlyHint"]) if "readOnlyHint" in annotations else None
        entries[key] = {"name": key, "description": str(tool.get("description") or ""), "schema": schema,
                        "source": source, "readonly": readonly}
    for key, schema in echoes.items():
        if key not in entries:
            entries[key] = {"name": key, "description": "", "schema": schema, "source": "refused-echo", "readonly": None}
    return entries


def is_readonly(entry):
    if entry["readonly"] is False:
        return False
    if entry["readonly"] is True:
        return True
    name = entry["name"].split("/")[-1]
    first = re.split(r"[_\s]|(?<=[a-z0-9])(?=[A-Z])", name)[0].lower()
    return first in READ_VERBS and not NEVER.search(name)


def flatten(fragment):
    if not isinstance(fragment, dict):
        return {"type": "string"}
    out = dict(fragment)
    for key in ("anyOf", "oneOf"):
        choices = out.pop(key, None)
        if not isinstance(choices, list) or not choices:
            continue
        chosen = next((c for c in choices if isinstance(c, dict) and c.get("type") != "null"), choices[0])
        if isinstance(chosen, dict):
            for name, value in flatten(chosen).items():
                out.setdefault(name, value)
    return out


def arg_specs(schema, depth=0):
    """Argument specs of a schema; an object keeps its nested properties and required list (recursive, depth capped)."""
    schema = schema if isinstance(schema, dict) else {}
    props = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
    required = set(schema.get("required") or [])
    out = {}
    for name, fragment in props.items():
        flat = flatten(fragment)
        kind = flat.get("type")
        if isinstance(kind, list):
            kind = next((x for x in kind if x != "null"), "string")
        spec = {"type": str(kind or "object"), "required": name in required}
        if flat.get("enum"):
            spec["enum"] = list(flat["enum"])
        if "default" in flat:
            spec["default"] = flat["default"]
        if spec["type"] == "object" and isinstance(flat.get("properties"), dict) and flat["properties"] and depth < 6:
            spec["properties"] = arg_specs(flat, depth + 1)
        out[name] = spec
    return out


def is_ref(spec):
    """A reference object: {"refPath": "<asset or actor path>"} and nothing else."""
    props = spec.get("properties") if isinstance(spec, dict) else None
    return spec.get("type") == "object" and isinstance(props, dict) and set(props) == {"refPath"}


def as_ref(value):
    return value if isinstance(value, dict) else {"refPath": value}


def load_registry(path=None):
    """Fixture registry: a JSON map argument-name -> real path, filled by the live runner. Missing file = empty."""
    path = Path(path) if path else DEFAULT_REGISTRY
    if not path.is_file():
        return {}
    data = load_json(path)
    return {k: v for k, v in data.items() if isinstance(v, str) and v} if isinstance(data, dict) else {}


def merge_registry(safe, registry):
    """Safe fixtures with the registry paths on top (a real path beats the offline placeholder)."""
    merged = dict(safe or {})
    registry = registry or {}
    # names listed in placeholder_args carry an invented offline value (a path that does not exist): without a real path
    # from the registry they are dropped, so the argument becomes NEEDS_FIXTURE instead of a call known to be invalid
    fake = set(merged.get("placeholder_args") or []) - set(registry)
    by_arg = {k: v for k, v in (merged.get("by_arg") or {}).items() if k not in fake}
    by_arg.update(registry)
    merged["by_arg"] = by_arg
    if isinstance(merged.get("by_tool"), dict):
        merged["by_tool"] = {tool: {k: v for k, v in values.items() if k not in fake} if isinstance(values, dict) else values
                             for tool, values in merged["by_tool"].items()}
    return merged


def registry_from_fixtures(path):
    """Build the argument-name -> real path map from a live fixtures.json ('made' list: the fixtures that now exist)."""
    data = load_json(path)
    out = {}
    for item in (data.get("made") if isinstance(data, dict) else None) or []:
        args = item.get("args") if isinstance(item, dict) else None
        if not isinstance(args, dict):
            continue
        for name, value in args.items():
            if isinstance(value, dict) and isinstance(value.get("refPath"), str) and value["refPath"]:
                out.setdefault(name, value["refPath"])
            elif isinstance(value, str) and value.startswith("/"):
                out.setdefault(name, value)
    return out


def safe_value(tool, name, spec, safe):
    by_tool = safe.get("by_tool") if isinstance(safe.get("by_tool"), dict) else {}
    specific = by_tool.get(tool) if isinstance(by_tool.get(tool), dict) else {}
    ref = is_ref(spec)
    if name in specific:
        return (as_ref(specific[name]) if ref else specific[name]), "safe:tool"
    by_arg = safe.get("by_arg") if isinstance(safe.get("by_arg"), dict) else {}
    if name in by_arg:
        return (as_ref(by_arg[name]) if ref else by_arg[name]), "safe:arg"
    wanted = norm_arg(name)
    for key, value in by_arg.items():
        if norm_arg(key) == wanted:
            return (as_ref(value) if ref else value), "safe:arg"
    if ref:
        return {"refPath": ""}, NEEDS_FIXTURE
    if spec.get("enum"):
        return spec["enum"][0], "schema:enum"
    if "default" in spec:
        return spec["default"], "schema:default"
    kind = spec.get("type")
    if kind in ("integer", "number"):
        return 0, "schema:placeholder"
    if kind == "boolean":
        return False, "schema:placeholder"
    if kind == "array":
        return [], "schema:placeholder"
    if kind == "object":
        nested = spec.get("properties")
        if not nested:
            return {}, "schema:placeholder"
        value, missing = {}, False
        for sub_name, sub in nested.items():
            if not sub.get("required"):
                continue
            sub_value, sub_source = safe_value(tool, sub_name, sub, safe)
            value[sub_name] = sub_value
            missing = missing or sub_source == NEEDS_FIXTURE
        return value, NEEDS_FIXTURE if missing else "schema:object"
    if "categor" in name.lower():
        return "LogTemp", "schema:placeholder"
    if re.search(r"folder|dir", name, re.I):
        return "/Game", "schema:placeholder"
    if re.search(r"path", name, re.I):
        return "", NEEDS_FIXTURE
    return "", "schema:placeholder"


def build_call(tool, specs, safe):
    args = {}
    sources = {}
    for name, spec in specs.items():
        if not spec["required"]:
            continue
        value, source = safe_value(tool, name, spec, safe)
        args[name] = value
        sources[name] = source
    return args, sources


def names_43():
    try:
        import toolset_diff
        return toolset_diff.names_43()
    except Exception:
        return {}


def recipe_tool(key, recipe, entries, table):
    for candidate in (recipe.get("tool43"), recipe.get("tool"), table.get(key), key):
        if not candidate:
            continue
        name = norm_tool(candidate)
        if name in entries:
            return name
    return norm_tool(recipe.get("tool43") or key)


def discover_renames(fixtures, entries):
    recipes = fixtures["recipes"]
    table = names_43()
    out = {}
    for key, recipe in recipes.items():
        if not isinstance(recipe, dict):
            continue
        args = recipe.get("args43")
        if not isinstance(args, dict):
            args = recipe.get("args")
        if not isinstance(args, dict):
            continue
        tool = recipe_tool(key, recipe, entries, table)
        if tool not in entries:
            continue
        names = list(arg_specs(entries[tool]["schema"]))
        fix, unknown = {}, []
        for old in args:
            if old in names:
                continue
            old_key = norm_arg(old)
            matches = [name for name in names if norm_arg(name) == old_key]
            if not matches:
                matches = [name for name in names if norm_arg(name).endswith(old_key)]
            if not matches:
                matches = [name for name in names if norm_arg(name).startswith(old_key)]
            if len(matches) == 1:
                fix[old] = matches[0]
            else:
                unknown.append(old)
        if fix or unknown:
            out[tool] = {"fix": fix, "unknown": unknown}
    return out


def probe(fixtures):
    entries = collect_entries(fixtures)
    renames = discover_renames(fixtures, entries)
    tools = {}
    for key, entry in entries.items():
        specs = arg_specs(entry["schema"])
        read = is_readonly(entry)
        call, sources = build_call(key, specs, fixtures["safe"]) if read else ({}, {})
        saved_call = {"name": key, "arguments": call} if read else None
        tools[key] = {"description": entry["description"], "readonly": read, "source": entry["source"],
                      "args": specs, "call": saved_call, "call_sources": sources,
                      "needs_fixture": sorted(n for n, src in sources.items() if src == NEEDS_FIXTURE),
                      "fix": (renames.get(key) or {}).get("fix", {}),
                      "unknown": (renames.get(key) or {}).get("unknown", [])}
    found = sorted({new for entry in renames.values() for new in entry["fix"].values() if new in RENAMES})
    return {"tools": tools, "renames": renames, "found_renames": found}


def score(result, fixtures):
    expected = fixtures["golden"].get("expected") or {}
    matched = []
    for tool, names in expected.items():
        got = set((result["tools"].get(tool) or {}).get("args") or {})
        if got == set(names or []):
            matched.append(tool)
    total = len(expected)
    wanted = fixtures["golden"].get("renames")
    if not isinstance(wanted, list):
        wanted = list((wanted or {}).keys()) or list(RENAMES)
    missing = [name for name in wanted if name not in result["found_renames"]]
    readonly = [tool for tool, entry in result["tools"].items() if entry["readonly"]]
    calls = [tool for tool in readonly if result["tools"][tool]["call"] is not None]
    return {"matched": len(matched), "total": total, "ratio": (len(matched) / total) if total else 0.0,
            "missing_renames": missing, "wanted_renames": wanted, "readonly": len(readonly), "calls": len(calls)}


def write_recipes(result, path):
    data = load_json(path) if os.path.isfile(path) else {}
    if not isinstance(data, dict):
        data = {}
    for tool, entry in result["tools"].items():
        recipe = data.get(tool) if isinstance(data.get(tool), dict) else {}
        recipe["probe"] = {"source": entry["source"], "args": entry["args"], "call": entry["call"],
                           "fix": entry["fix"], "unknown": entry["unknown"]}
        if entry["args"]:
            values = {}
            call_args = (entry["call"] or {}).get("arguments") or {}
            for name, spec in entry["args"].items():
                if name in call_args:
                    values[name] = call_args[name]
                elif "default" in spec:
                    values[name] = spec["default"]
                elif spec.get("enum"):
                    values[name] = spec["enum"][0]
                else:
                    values[name] = ""
            recipe["args43"] = values
        data[tool] = recipe
    write_json(path, data)


def build_parser():
    parser = argparse.ArgumentParser(description="Probe MCP tool parameters from server fixtures")
    parser.add_argument("--fixtures", default=str(DEFAULT_FIXTURES), help="fixture folder or JSON file")
    parser.add_argument("--recipes", default=str(DEFAULT_RECIPES), help="recipes JSON file to write")
    parser.add_argument("--report", default="", help="optional JSON report path")
    parser.add_argument("--min-score", type=float, default=0.8, help="minimum golden-set ratio")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    fixtures = load_fixtures(args.fixtures)
    result = probe(fixtures)
    report = score(result, fixtures)
    write_recipes(result, Path(args.recipes).expanduser())
    if args.report:
        write_json(Path(args.report).expanduser(), {"report": report, "tools": result["tools"], "renames": result["renames"]})
    renames = ",".join(report["wanted_renames"])
    renames += " found" if not report["missing_renames"] else " missing:" + ",".join(report["missing_renames"])
    print(_msg("mcp_probe_params.golden_right_argument_names_renames")
          % (report["matched"], report["total"], report["ratio"] * 100, renames,
             report["calls"], report["readonly"], args.recipes))
    if report["ratio"] < args.min_score or report["missing_renames"] or report["calls"] != report["readonly"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
