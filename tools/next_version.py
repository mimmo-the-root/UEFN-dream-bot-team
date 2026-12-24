#!/usr/bin/env python3
"""next_version.py - the next kit version, computed from the roadmap release of the task (owner rule 2026-12-24).

The kit version is 1.RELEASE.TASK:
  - a task of the same roadmap release raises the last number (1.125.0 -> 1.125.1);
  - the first task of a NEW roadmap release raises the middle number and resets the last (1.125.4 -> 1.126.0);
  - a task of an older release, or of "Later", counts in the current release (last number +1).
The release the current version stands for is written in tools/kit-release.txt (tools/bump_version.py updates it).

  python tools/next_version.py --task T-884 [--roadmap Claude/docs/ROADMAP.md]
  python tools/next_version.py --release P0-R33

Prints the next version. It changes nothing: to apply it use tools/bump_version.py with the same --task."""
import argparse, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VERSION_FILE = os.path.join(ROOT, "project-template", "Claude", "KIT-VERSION")
RELEASE_FILE = os.path.join(ROOT, "tools", "kit-release.txt")
RELEASE = re.compile(r"^P(\d+)-R(\d+)$")


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def next_version(current, current_release, task_release):
    """(next version, release it stands for)."""
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)$", current)
    if not m:
        raise ValueError("version is not X.Y.Z: %r" % current)
    have = RELEASE.match(current_release)
    if not have:
        raise ValueError("current release is not P<n>-R<n>: %r" % current_release)
    want = RELEASE.match(task_release)
    if not want and task_release != "Later":
        raise ValueError("task release is not P<n>-R<n> or Later: %r" % task_release)
    major, middle, last = (int(x) for x in m.groups())
    if want and tuple(map(int, want.groups())) > tuple(map(int, have.groups())):
        return "%d.%d.0" % (major, middle + 1), task_release
    return "%d.%d.%d" % (major, middle, last + 1), current_release


def task_release(task, roadmap):
    """The Release cell of the task's row in ROADMAP.md."""
    for line in _read(roadmap).splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 2 and cells[1] == task:
            found = [c for c in cells[3:] if c == "Later" or RELEASE.match(c)]
            if found:
                return found[0]
            raise ValueError("%s has no release in %s" % (task, roadmap))
    raise ValueError("%s is not in %s" % (task, roadmap))


def find_roadmap(path=None):
    """--roadmap, else the roadmap of the folder we are in, else the one of the kit folder."""
    for p in [path] if path else [os.path.join(b, "Claude", "docs", "ROADMAP.md") for b in (os.getcwd(), ROOT)]:
        if os.path.isfile(p):
            return p
    raise ValueError("ROADMAP.md not found: give --roadmap <path>")


def compute(task=None, release=None, roadmap=None):
    """(current version, next version, release it stands for), from the files of this checkout."""
    if not release:
        if not task:
            raise ValueError("give --task T-NNN or --release P<n>-R<n>")
        release = task_release(task, find_roadmap(roadmap))
    current = _read(VERSION_FILE).strip()
    new, rel = next_version(current, _read(RELEASE_FILE).strip(), release)
    return current, new, rel


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task")
    ap.add_argument("--release")
    ap.add_argument("--roadmap")
    a = ap.parse_args(argv)
    try:
        print(compute(a.task, a.release, a.roadmap)[1])
    except (ValueError, OSError) as e:
        print("next_version: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
