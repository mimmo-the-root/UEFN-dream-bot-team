#!/usr/bin/env python3
"""Print a script from Claude/mcp-scripts/ ready to pass to execute_tool_script (T-174).

  mcp_script.py --list
  mcp_script.py NAME [--arg key=value ...]     value is JSON when it parses, else a string
The printed script defines ARGS and run(); execute_tool_script runs run() and returns compact JSON."""
import json
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

DIR = Path(__file__).resolve().parent.parent / "Claude" / "mcp-scripts"


def names():
    return sorted(p.stem for p in DIR.glob("*.py"))


def parse_args(items):
    args = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise ValueError("bad --arg %r (use key=value)" % item)
        try:
            args[key] = json.loads(value)
        except ValueError:
            args[key] = value
    return args


def render(name, args):
    path = DIR / (name + ".py")
    if not path.is_file():
        raise ValueError("unknown script %r; known: %s" % (name, ", ".join(names())))
    text = path.read_text(encoding="utf-8")
    head, _, rest = text.partition("\n")
    return "%s\nARGS = json.loads(%r)\n%s" % (head, json.dumps(args), rest)


def main(argv):
    if len(argv) < 2 or argv[1] == "--list":
        print("\n".join(names()))
        return 0
    items = []
    rest = argv[2:]
    i = 0
    while i < len(rest):
        if rest[i] == "--arg" and i + 1 < len(rest):
            items.append(rest[i + 1])
            i += 2
        else:
            print(_msg("mcp_script.bad_argument") + rest[i], file=sys.stderr)
            return 2
    try:
        print(render(argv[1], parse_args(items)))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
