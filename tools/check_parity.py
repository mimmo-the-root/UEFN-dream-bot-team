#!/usr/bin/env python3
"""List files that exist in the Lab but not in the kit template.

Usage:
  python tools/check_parity.py [--lab DIR] [--kit DIR] [--allow PATH]

Compares Claude/hooks and tools of the Lab with project-template/Claude/hooks and tools
of the kit. Lab-only files are printed; the command exits 1 unless every one of them is
in data/parity-allow.json. Kit-only files are reported but never fail the check.
"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SUBDIRS = ("Claude/hooks", "tools")
KIT_SUBDIRS = {"Claude/hooks": "project-template/Claude/hooks", "tools": "tools"}


def collect(root, template=False):
    """Return {relative path: absolute path} for the .py files of the two compared folders."""
    files = {}
    for sub in SUBDIRS:
        actual = KIT_SUBDIRS[sub] if template else sub
        folder = os.path.join(root, *actual.split("/"))
        if not os.path.isdir(folder):
            continue
        for name in os.listdir(folder):
            if name.endswith(".py"):
                rel = sub + "/" + name
                files[rel] = os.path.join(folder, name)
    return files


def compare(lab, kit, allowed):
    """Return (lab_only, kit_only, shared, unexpected) as sorted lists of relative paths."""
    lab_only = sorted(set(lab) - set(kit))
    kit_only = sorted(set(kit) - set(lab))
    shared = sorted(set(lab) & set(kit))
    return lab_only, kit_only, shared, [p for p in lab_only if p not in allowed]


def load_allow(path):
    """Read the allow-list. Accepts {"lab_only": [...]} and the older Lab format."""
    if not path or not os.path.isfile(path):
        return set()
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    allowed = set()
    for item in data.get("lab_only", []):
        allowed.add(item if isinstance(item, str) else item.get("path", ""))
    for item in data.get("Lab-only files", []):
        allowed.add(item.get("path", "") if isinstance(item, dict) else item)
    return {x for x in allowed if x}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab", default=os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("UEFN_LAB_ROOT") or os.getcwd())
    ap.add_argument("--kit", default=ROOT)
    ap.add_argument("--allow", default=os.path.join(ROOT, "data", "parity-allow.json"))
    args = ap.parse_args(argv)

    lab = collect(args.lab)
    kit = collect(args.kit, template=True)
    allowed = load_allow(args.allow)
    lab_only, kit_only, shared, unexpected = compare(lab, kit, allowed)

    print("Lab: %s" % args.lab)
    print("Kit: %s" % args.kit)
    print("SHARED %d" % len(shared))
    for path in lab_only:
        print("LAB-ONLY %s%s" % (path, " [allowed]" if path in allowed else ""))
    print("KIT-ONLY %d" % len(kit_only))
    if not lab_only:
        print("LAB-ONLY none")
    if unexpected:
        for path in unexpected:
            print("FAIL %s is Lab-only and not in the allow-list" % path)
        print("PARITY FAIL: %d unexpected Lab-only files" % len(unexpected))
        return 1
    print("PARITY OK: %d Lab-only files, all allowed" % len(lab_only))
    return 0


if __name__ == "__main__":
    sys.exit(main())
