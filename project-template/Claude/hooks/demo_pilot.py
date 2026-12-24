#!/usr/bin/env python3
"""Pilot demo (v1.114): the Chicken Roundup example shipped with the kit. Engine of /demo and of the Docs page button.

  python Claude/hooks/demo_pilot.py list
  python Claude/hooks/demo_pilot.py copy [Content folder]          # to Claude/docs/demo-chicken-roundup/  (your files are untouched)
  python Claude/hooks/demo_pilot.py load [Content folder]          # to Claude/docs/ of a NEW EMPTY test project; a previous demo run is moved to _to_delete first

Never overwrites: a file that already exists is skipped and reported. `load` refuses when GAME-SPEC.md, PLAN.md or ROADMAP tasks exist."""
import os, shutil, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "reference", "demo-chicken-roundup")


def files():
    try:
        return sorted(f for f in os.listdir(SRC) if f.endswith(".md"))
    except OSError:
        return []


def docs(base):
    return os.path.join(base, "Claude", "docs") if os.path.isdir(os.path.join(base, "Claude")) else os.path.join(base, "docs")


def put(dest, names):
    os.makedirs(dest, exist_ok=True)
    done, skipped = [], []
    for n in names:
        t = os.path.join(dest, n)
        if os.path.exists(t):
            skipped.append(n)
        else:
            shutil.copyfile(os.path.join(SRC, n), t)
            done.append(n)
    return done, skipped


def started(d):
    for n in ("GAME-SPEC.md", "PLAN.md"):
        if os.path.isfile(os.path.join(d, n)):
            return n
    try:
        t = open(os.path.join(d, "ROADMAP.md"), encoding="utf-8").read()
    except OSError:
        return ""
    return "ROADMAP.md" if "| T-0" in t else ""


def is_demo(d):
    """True when the GAME-SPEC.md in this docs folder is the pilot's own (a previous demo run)."""
    try:
        return "Chicken Roundup" in open(os.path.join(d, "GAME-SPEC.md"), encoding="utf-8").read(2000)
    except OSError:
        return False


def park_previous(base, d):
    """Move the files of a previous demo run (spec, plan, tasks, the old copy folder) to _to_delete, never delete them."""
    import to_delete
    names = ["GAME-SPEC.md", "CONSTITUTION.md", "PLAN.md", "ROADMAP.md", "PLAYTEST.md", "demo-chicken-roundup"]
    return to_delete.park(base, [os.path.join(d, n) for n in names if os.path.exists(os.path.join(d, n))])["moved"]


def main(argv):
    cmd = argv[0] if argv else "list"
    base = next((a for a in argv[1:] if not a.startswith("--")), os.getcwd())
    names = files()
    if not names:
        print(_msg("demo_pilot.the_demo_files_are_missing"))
        return 1
    if cmd == "list":
        print(_msg("demo_pilot.pilot_demo_chicken_roundup") + "\n".join("  " + n for n in names))
        return 0
    d = docs(base)
    if cmd == "copy":
        done, skipped = put(os.path.join(d, "demo-chicken-roundup"), names)
    elif cmd == "load":
        s = started(d)
        if s and is_demo(d):
            moved = park_previous(base, d)
            print(_msg("demo_pilot.a_previous_demo_was_here") % len(moved))
            s = ""
        if s:
            print(_msg("demo_pilot.this_project_already_has_the") % s)
            return 1
        done, skipped = put(d, [n for n in names if n != "README.md"])
    else:
        print(__doc__)
        return 2
    print("Copied: %s" % (", ".join(done) or "nothing"))
    if skipped:
        print(_msg("demo_pilot.skipped_already_there") % ", ".join(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
