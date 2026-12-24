#!/usr/bin/env python3
"""Machine-local registry of the kit and project folders.

Kit and projects live in different folders on different machines (laptop vs desktop), so nothing may hardcode them.
The registry is ~/.dream-router/machine.json (override the folder with DREAM_HOME): never committed, never synced.
refresh() runs at kit start (launcher, keeper, console): it drops stale paths and rediscovers them.
The model-health store path is NOT here: see model_health.health_path().

    python tools/machine_paths.py [project-name]     # refresh and print the registry
Debug output: set DREAM_DEBUG=1 (stderr).
"""
import json
import os
import sys
import tempfile
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

_SKIP = {"windows", "program files", "program files (x86)", "$recycle.bin", "node_modules", ".git", "appdata", "programdata"}


def _dbg(msg):
    if os.environ.get("DREAM_DEBUG") == "1":
        print(_msg("machine_paths.machine_paths") + msg, file=sys.stderr)


def _script_dir():
    return os.path.dirname(os.path.abspath(__file__))


def home_dir():
    return os.environ.get("DREAM_HOME") or os.path.join(os.path.expanduser("~"), ".dream-router")


def registry_path():
    return os.path.join(home_dir(), "machine.json")


def is_kit(path):
    """The kit repo: has project-template/ and tools/model_sweep.py (a project holds copies of tools, not project-template)."""
    return bool(path) and os.path.isdir(os.path.join(path, "project-template")) \
        and os.path.isfile(os.path.join(path, "tools", "model_sweep.py"))


def project_info(root):
    """A project root is the folder that contains Content/Claude (with hooks/ or LAB-PROJECT.txt). Returns a dict or None."""
    if not root:
        return None
    claude = os.path.join(root, "Content", "Claude")
    if os.path.isdir(os.path.join(claude, "hooks")) or os.path.isfile(os.path.join(claude, "LAB-PROJECT.txt")):
        return {"root": root, "content": os.path.join(root, "Content"), "claude": claude}
    return None


def _walk_up(start):
    p = os.path.abspath(start)
    while True:
        yield p
        parent = os.path.dirname(p)
        if parent == p:
            return
        p = parent


def _find_kit():
    for start in (os.environ.get("DREAM_KIT_DIR"), _script_dir(), os.getcwd()):
        if start:
            for p in _walk_up(start):
                if is_kit(p):
                    return p
    return None


def _find_projects():
    found = {}
    for start in (os.environ.get("DREAM_PROJECT_DIR"), os.getcwd(), _script_dir()):
        if start:
            for p in _walk_up(start):
                if project_info(p):
                    found[os.path.basename(p)] = p
                    break
    return found


def _scan(wanted, depth=2):
    """Bounded search for a project folder called `wanted` under home and the drive roots."""
    roots = [os.path.expanduser("~")]
    if os.name == "nt":
        roots += [d + ":\\" for d in "CDEFGH" if os.path.isdir(d + ":\\")]
    for root in roots:
        stack = [(root, 0)]
        while stack:
            cur, level = stack.pop()
            try:
                entries = list(os.scandir(cur))
            except OSError:
                continue
            for e in entries:
                try:
                    if not e.is_dir(follow_symlinks=False) or e.name.lower() in _SKIP:
                        continue
                except OSError:
                    continue
                if e.name == wanted and project_info(e.path):
                    return e.path
                if level + 1 < depth:
                    stack.append((e.path, level + 1))
    return None


def _load():
    try:
        with open(registry_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(reg):
    os.makedirs(home_dir(), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=home_dir(), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2)
    os.replace(tmp, registry_path())


def refresh(want=None):
    """Validate the stored paths, rediscover stale or missing ones, write back only when something changed."""
    reg = _load()
    kit = reg.get("kit_dir")
    if not is_kit(kit):
        kit = _find_kit()
        _dbg("kit_dir rediscovered: %s" % kit)
    projects = {n: p for n, p in (reg.get("projects") or {}).items() if project_info(p)}
    projects.update(_find_projects())
    if want and want not in projects:
        hit = _scan(want)
        if hit:
            projects[want] = hit
    new = {"kit_dir": kit, "projects": projects}
    if new != reg:
        _save(new)
        _dbg("registry updated: %s" % registry_path())
    return new


def get_project(name=None):
    """Return {"root","content","claude"} of a project. name: argument, else DREAM_PROJECT, else the only known project."""
    name = name or os.environ.get("DREAM_PROJECT")
    projects = refresh(name)["projects"]
    if name is None:
        if not projects:
            raise LookupError("no project found (searched DREAM_PROJECT_DIR, current folder, script folder)")
        if len(projects) > 1:
            raise LookupError("several projects, pass a name or set DREAM_PROJECT: " + ", ".join(sorted(projects)))
        name = next(iter(projects))
    info = project_info(projects.get(name))
    if not info:
        raise LookupError("project %r not found (searched DREAM_PROJECT_DIR, current folder, script folder, "
                          "home and drive roots to depth 2)" % name)
    return info


def get_kit_dir():
    kit = refresh()["kit_dir"]
    if not kit:
        raise LookupError("kit not found (searched DREAM_KIT_DIR, script folder, current folder)")
    return kit


if __name__ == "__main__":
    print(json.dumps(refresh(sys.argv[1] if len(sys.argv) > 1 else None), indent=2))
