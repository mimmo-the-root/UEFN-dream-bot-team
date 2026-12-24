#!/usr/bin/env python3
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
DEFAULT_RECIPES = ROOT / "user-level-skills" / "mcp-tool-contracts" / "references" / "areas" / "recipes.json"
MAX_LINES = 10
STOP = {"a", "an", "and", "are", "can", "do", "does", "for", "from", "get", "how", "i", "in", "is", "it", "me", "my", "of", "on", "or", "the", "to", "what", "which", "with"}


def load(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("recipes file must hold a JSON object")
    return data


def words(text):
    return re.findall(r"[a-z0-9]+", str(text or "").lower())


def terms(query):
    return [word for word in words(query) if len(word) > 1 and word not in STOP]


def searchable(name, recipe):
    pieces = [name]
    for key in ("note", "cleanup"):
        pieces.append(recipe.get(key, ""))
    for key in ("needs", "args", "args43"):
        value = recipe.get(key)
        if isinstance(value, dict):
            pieces.extend(value.keys())
        elif isinstance(value, (list, tuple)):
            pieces.extend(str(item) for item in value)
    return " ".join(str(piece) for piece in pieces)


def score(name, recipe, query_terms):
    name_words = set(words(name))
    other_words = set(words(searchable(name, recipe)))
    total = 0
    matched = 0
    for term in query_terms:
        points = 0
        if term in name_words:
            points = 12
        elif any(term in word for word in name_words):
            points = 8
        if term in other_words:
            points += 4
        elif any(term in word for word in other_words):
            points += 2
        if points:
            matched += 1
            total += points
    if not matched:
        return 0
    return total + matched * 3


def find(recipes, query, limit=MAX_LINES):
    query_terms = terms(query)
    if not query_terms:
        return []
    ranked = []
    for name, recipe in recipes.items():
        points = score(name, recipe, query_terms)
        if points:
            ranked.append((-points, name))
    ranked.sort()
    return [name for _, name in ranked[:min(max(int(limit), 1), MAX_LINES)]]


def describe(name, recipe):
    note = " ".join(str(recipe.get("note") or "").split())[:300] or "no note recorded"
    status = str(recipe.get("status") or "unverified")
    access = "write" if recipe.get("writes") else "read"
    return "%s: %s\nstatus: %s; access: %s" % (name, note, status, access)


def recipes_path(args):
    value = args.recipes or os.environ.get("MCP_RECIPES") or str(DEFAULT_RECIPES)
    return Path(value).expanduser()


def build_parser():
    parser = argparse.ArgumentParser(description="Search UEFN MCP recipes without loading the whole catalog")
    subs = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--recipes", help="path to recipes.json (default: the kit catalog)")

    p_find = subs.add_parser("find", parents=[common], help="print up to 10 matching recipe names, one per line")
    p_find.add_argument("query", nargs="+", help="what you want to do, as a question or keywords")
    p_find.add_argument("--limit", type=int, default=MAX_LINES, help="maximum names to print (capped at 10)")

    p_show = subs.add_parser("show", parents=[common], help="print a short description of one recipe")
    p_show.add_argument("name")

    p_schema = subs.add_parser("schema", parents=[common], help="print the full JSON of one recipe")
    p_schema.add_argument("name")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    path = recipes_path(args)
    try:
        recipes = load(path)
    except (OSError, ValueError) as exc:
        sys.stderr.write(_msg("mcp_recipe.cannot_read_recipes") % exc)
        return 2

    if args.command == "find":
        for name in find(recipes, " ".join(args.query), args.limit):
            print(name)
        return 0

    key = args.name
    if key not in recipes:
        sys.stderr.write(_msg("mcp_recipe.unknown_recipe") % key)
        return 1
    recipe = recipes[key]
    if args.command == "show":
        print(describe(key, recipe))
    else:
        print(json.dumps(recipe, indent=2, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
