#!/usr/bin/env python3
"""List relay after: edges that name no artifact crossing between two packages.

Usage: python tools/check_edges.py [<relay-folder>] [--strict]
Reads the queued command folders (inbox, later, running) and prints one line per
false wait. An edge is real only when the producer's `artifact:` and the
consumer's `needs:` / "Needs artifact:" name the same artifact. Exit 0 by
default so the report can be quoted; --strict exits 1 when false waits exist.
"""
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

FOLDERS = ("inbox", "later", "running")
AFTER = re.compile(r"(?:pkg-)?(\d{3,})", re.I)
FIELD = re.compile(r"^([a-z_]+):[ \t]*(.*)$", re.M | re.I)
NEEDS_TEXT = re.compile(r"Needs artifact:\s*([^\n]+)", re.I)


def read(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return fh.read()
    except OSError:
        return ""


def field(text, name):
    for key, value in FIELD.findall(text):
        if key.lower() == name.lower():
            return value.strip()
    return ""


def ids(value):
    return AFTER.findall(value or "")


def artifacts(value):
    return [part.strip().rstrip(".") for part in re.split(r"[,;]", value or "") if part.strip()]


def scan(relay):
    commands = []
    for folder in FOLDERS:
        path = os.path.join(relay, folder)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            if not name.endswith(".md"):
                continue
            text = read(os.path.join(path, name))
            number = ids(field(text, "id") or name)[0]
            needs = artifacts(field(text, "needs"))
            match = NEEDS_TEXT.search(text)
            if match:
                needs += artifacts(match.group(1).split(" from ")[0])
            needs = list(dict.fromkeys(needs))
            commands.append({"folder": folder, "name": name, "number": number, "text": text,
                             "needs": needs, "artifact": artifacts(field(text, "artifact"))})
    by_number = {}
    for command in commands:
        by_number.setdefault(command["number"], command)
    edges = []
    for command in commands:
        for dependency in ids(field(command["text"], "after")):
            producer = by_number.get(dependency)
            produced = producer["artifact"] if producer else []
            crossing = [a for a in command["needs"] if a in produced]
            if not crossing:
                edges.append({"from": "%s/%s" % (command["folder"], command["name"]),
                              "after": dependency,
                              "needs": command["needs"], "artifact": produced})
    return edges


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    strict = "--strict" in args
    args = [a for a in args if a != "--strict"]
    relay = args[0] if args else os.path.join(os.getcwd(), "Claude", "relay")
    edges = scan(relay)
    for edge in edges:
        print(_msg("check_edges.after_names_no_crossing_artifact")
              % (edge["from"], edge["after"], ", ".join(edge["needs"]) or "none",
                 ", ".join(edge["artifact"]) or "none"))
    print(_msg("check_edges.false_wait_s") % len(edges))
    return 1 if strict and edges else 0


if __name__ == "__main__":
    sys.exit(main())
