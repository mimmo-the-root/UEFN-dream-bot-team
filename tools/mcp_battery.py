#!/usr/bin/env python3
"""tools/mcp_battery.py - run a manifest of MCP tests unattended and feed the recipes and cost report.

Manifest (JSON): {"tests": [{"id": "t01", "tool": "Toolset/Tool", "args": {},
"recipe": "Toolset/Tool", "writes": false}, ...]}. A test may spell the tool as
"toolset" + "tool" instead. The runner is called as call(toolset, tool, args);
--runner points at a Python file exposing that function, otherwise the kit's
mcp_lab.call is used from --hooks (or <project>/Claude/hooks).

Results: one JSON file per test with status ok / rejected / no_answer, the
arguments used, the answer characters and a short answer. Every result also
becomes one JSONL row readable by mcp_cost_report.py. Recipes named in the
manifest gain a `battery` block with counts and the last outcome; an answered
recipe becomes proven, a failed-only one goes to replay. Write tools are never
called without --scratch-level (or MCP_BATTERY_SCRATCH=1).

Usage: python tools/mcp_battery.py --manifest FILE --out DIR [--recipes FILE]
       [--ledger FILE] [--runner FILE] [--hooks DIR] [--scratch-level]
"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RECIPES = ROOT / "user-level-skills" / "mcp-tool-contracts" / "references" / "areas" / "recipes.json"
SCRATCH_ENV = "MCP_BATTERY_SCRATCH"
STATUSES = ("ok", "rejected", "no_answer")
WRITE_WORDS = {"set", "write", "create", "place", "spawn", "add", "delete", "remove", "move", "rename",
               "save", "import", "build", "start", "stop", "push", "execute", "apply", "assign"}


def short(value, limit=200):
    return " ".join(str(value if value is not None else "").split())[:limit]


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def load_manifest(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    items = data.get("tests") if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("the manifest must hold a list of tests")
    tests = []
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError("test %d must be an object" % index)
        tool = str(item.get("tool") or "")
        toolset = str(item.get("toolset") or "")
        if "/" in tool:
            toolset, tool = tool.split("/", 1)
        elif not tool:
            tool = str(item.get("name") or "")
        if toolset and tool.startswith(toolset + "."):  # full dotted live name: EditorToolset.ActorToolset.Diff
            tool = tool[len(toolset) + 1:]
        key = (toolset + "/" + tool) if toolset else tool
        if not key.strip("/"):
            raise ValueError("test %d has no tool" % index)
        args = item.get("args") or {}
        if not isinstance(args, dict):
            raise ValueError("test %d arguments must be an object" % index)
        access = str(item.get("access") or "").lower()
        writes = item.get("writes")
        if writes is None:
            writes = access == "write" or (not access and _looks_write(tool))
        tests.append({"id": str(item.get("id") or "t%02d" % index), "toolset": toolset, "tool": tool,
                      "tool_key": key, "recipe": str(item.get("recipe") or key), "args": args,
                      "writes": bool(writes), "needs_fixture": list(item.get("needs_fixture") or [])})
    return tests


def _looks_write(tool):
    parts = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z0-9]+", str(tool or ""))
    return any(part.lower() in WRITE_WORDS for part in parts)


def _status(value):
    name = re.sub(r"[\s-]+", "_", str(value or "ok").strip().lower())
    if name in ("refused", "rejected", "error", "failed"):
        return "rejected"
    if name in ("no_answer", "noanswer", "timeout", "timed_out"):
        return "no_answer"
    return "ok" if name == "ok" else "no_answer"


def _answer(reply, status):
    if status != "ok":
        return ""
    if isinstance(reply, dict):
        for key in ("answer", "peek", "returnValue", "text", "value"):
            if reply.get(key) is not None:
                return reply[key]
        return reply
    return reply


def _chars(reply, status, answer):
    if status != "ok":
        return 0
    if isinstance(reply, dict) and reply.get("chars") is not None:
        try:
            return max(0, int(reply["chars"]))
        except (TypeError, ValueError):
            pass
    return len(str(answer))


def run_one(test, call, scratch_level=False):
    args = json.loads(json.dumps(test["args"], ensure_ascii=False))
    result = {"id": test["id"], "toolset": test["toolset"], "tool": test["tool"], "tool_key": test["tool_key"],
              "recipe": test["recipe"], "args_used": args, "status": "ok", "answer_chars": 0, "answer": "",
              "why": "", "refused": False, "scratch_level": bool(scratch_level)}
    if test.get("needs_fixture"):
        # a call we already know is invalid is not sent, so it can never count as a rejection by the server
        result.update(status="skipped", why="NEEDS_FIXTURE: no real value known for " + ", ".join(test["needs_fixture"]))
        return result
    if test["writes"] and not scratch_level:
        result.update(status="rejected", refused=True,
                      why="write tool refused: scratch-level flag required (--scratch-level or MCP_BATTERY_SCRATCH=1)")
        return result
    try:
        reply = call(test["toolset"], test["tool"], args)
    except Exception as exc:  # noqa: BLE001 - a failed tool is a result, not a crash of the battery
        message = short(exc, 300)
        lower = message.lower()
        result.update(status="rejected" if any(word in lower for word in ("refused", "rejected", "unknown tool", "bad request")) else "no_answer",
                      why=message)
        return result
    status = _status(reply.get("r") or reply.get("status")) if isinstance(reply, dict) else "ok"
    answer = _answer(reply, status)
    result.update(status=status, answer=short(answer), answer_chars=_chars(reply, status, answer),
                  why=short(reply.get("why") or reply.get("error") or "") if isinstance(reply, dict) else "")
    return result


def _result_name(test_id, index, used):
    name = re.sub(r"[^A-Za-z0-9_.-]+", "_", test_id).strip("._") or ("test%02d" % index)
    if name in used:
        name = "%s_%d" % (name, index)
    used.add(name)
    return name + ".json"


def ledger_row(result, now=None):
    stamp = now or datetime.datetime.now()
    return {"d": stamp.strftime("%Y-%m-%d"), "t": stamp.strftime("%H:%M:%S"),
            "toolset": result["toolset"], "tool": result["tool"],
            "args": json.dumps(result["args_used"], sort_keys=True, ensure_ascii=False),
            "r": result["status"], "src": "replay", "caller": "mcp_battery",
            "chars": result["answer_chars"], "peek": result["answer"], "why": result["why"]}


def recipe_updates(results):
    updates = {}
    for result in results:
        slot = updates.setdefault(result["recipe"], {"ok": 0, "rejected": 0, "no_answer": 0, "answer_chars": 0,
                                                     "last_status": "", "last_answer_chars": 0, "last_args": {}, "last_why": ""})
        slot[result["status"]] += 1
        slot["answer_chars"] += result["answer_chars"]
        slot.update(last_status=result["status"], last_answer_chars=result["answer_chars"],
                    last_args=result["args_used"], last_why=result["why"])
    return updates


def apply_recipe_updates(recipes, updates):
    changed = []
    for key in sorted(updates):
        recipe = recipes.get(key)
        if not isinstance(recipe, dict) or recipe.get("status") in ("note", "avoid"):
            continue
        recipe["battery"] = updates[key]
        if updates[key]["ok"]:
            recipe["status"] = "proven"
        elif recipe.get("status") != "replay":
            recipe["status"] = "replay"
        changed.append(key)
    return changed


def load_recipes(path):
    if not path or not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        recipes = json.load(handle)
    if not isinstance(recipes, dict):
        raise ValueError("recipes must hold a JSON object")
    return recipes


def run(manifest, out, recipes=None, ledger=None, call=None, scratch_level=False):
    tests = load_manifest(manifest) if isinstance(manifest, (str, Path)) else manifest
    if call is None:
        raise ValueError("a call(toolset, tool, args) function is required")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    results, rows, used = [], [], set()
    now = datetime.datetime.now()
    for index, test in enumerate(tests, 1):
        result = run_one(test, call, scratch_level=scratch_level)
        write_json(out / _result_name(test["id"], index, used), result)
        results.append(result)
        if result["status"] != "skipped":
            rows.append(ledger_row(result, now))
    if ledger:
        with open(ledger, "a", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    changed = []
    if recipes:
        recipe_data = load_recipes(recipes)
        changed = apply_recipe_updates(recipe_data, recipe_updates([r for r in results if r["status"] != "skipped"]))
        if changed:
            write_json(recipes, recipe_data)
    counts = {status: sum(1 for r in results if r["status"] == status) for status in STATUSES}
    counts["refused"] = sum(1 for r in results if r["refused"])
    if any(r["status"] == "skipped" for r in results):
        counts["skipped"] = sum(1 for r in results if r["status"] == "skipped")
    return {"results": results, "counts": counts, "chars": sum(r["answer_chars"] for r in results),
            "recipes_updated": changed, "ledger_rows": len(rows)}


def summary_line(summary):
    counts = summary["counts"]
    skipped = counts.get("skipped", 0)
    line = ("mcp_battery: %d results (ok %d, rejected %d, no_answer %d, refused %d); recipes %d; ledger %d rows; chars %d"
            % (len(summary["results"]), counts["ok"], counts["rejected"], counts["no_answer"], counts["refused"],
               len(summary["recipes_updated"]), summary["ledger_rows"], summary["chars"]))
    return line + ("; skipped %d (NEEDS_FIXTURE, not sent)" % skipped if skipped else "")


def load_call(runner=None, hooks=None):
    if runner:
        path = Path(runner).resolve()
        spec = importlib.util.spec_from_file_location("mcp_battery_runner", str(path))
        if not spec or not spec.loader:
            raise ValueError("cannot load runner: %s" % path.name)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        call = getattr(module, "call", None)
        if not callable(call):
            raise ValueError("the runner must expose call(toolset, tool, args)")
        return call
    folder = Path(hooks) if hooks else Path.cwd() / "Claude" / "hooks"
    if not (folder / "mcp_lab.py").is_file():
        folder = ROOT / "project-template" / "Claude" / "hooks"
    sys.path.insert(0, str(folder))
    import mcp_lab  # noqa: E402
    return lambda toolset, tool, args: mcp_lab.call(toolset, tool, args)


def cli(argv=None):
    parser = argparse.ArgumentParser(description="Run an MCP battery from a manifest, unattended for read-only tools")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--recipes", default=str(DEFAULT_RECIPES))
    parser.add_argument("--ledger")
    parser.add_argument("--runner", help="Python file exposing call(toolset, tool, args)")
    parser.add_argument("--hooks", help="folder holding mcp_lab.py")
    parser.add_argument("--scratch-level", action="store_true", help="allow write tools on a disposable level")
    args = parser.parse_args(argv)
    try:
        call = load_call(args.runner, args.hooks)
        summary = run(args.manifest, args.out, recipes=args.recipes, ledger=args.ledger, call=call,
                      scratch_level=args.scratch_level or os.environ.get(SCRATCH_ENV) == "1")
    except (OSError, ValueError) as exc:
        sys.stderr.write("mcp_battery: %s\n" % short(exc, 300))
        return 2
    print(summary_line(summary))
    return 0


if __name__ == "__main__":
    sys.exit(cli())
