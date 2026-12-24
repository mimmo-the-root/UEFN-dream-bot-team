#!/usr/bin/env python3
"""auto_mode_block.py - adds, shows and removes the kit's managed auto-mode block in your Claude Code user settings.

  python tools/auto_mode_block.py show   [--lab <project>/Content]    print the diff, write nothing
  python tools/auto_mode_block.py apply  [--lab ...]                  print the diff, write only after you type GO
  python tools/auto_mode_block.py remove                              print the diff, write only after you type GO

The block sits between two marker entries in autoMode.environment, allow, soft_deny and hard_deny. Your own entries are never
changed. apply first asks the installed Claude Code (claude auto-mode defaults) for those four names and stops if it does not
show them. The old file is kept as settings.json.bak-auto-mode."""
import difflib, json, os, shutil, subprocess, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LISTS = ("environment", "allow", "soft_deny", "hard_deny")
DEFAULTS = "$defaults"
BEGIN = "[dream-kit managed block: begin]"
END = "[dream-kit managed block: end]"
NEW_LIST, ADDED_DEFAULTS, NEW_MODE = " new-list", " added-defaults", " new-automode"


def block(kit, lab=""):
    """The kit's entries, one list per autoMode section. Plain sentences: the classifier reads them as rules."""
    where = "the kit folder or the lab folder" if lab else "the kit folder"
    scripts = "%s/tools and %s/project-template/Claude/hooks" % (kit, kit) + (" and %s/Claude/hooks" % lab if lab else "")
    env = ["Trusted kit folder: %s is the user's own Dream Kit repository." % kit]
    if lab:
        env.append("Trusted lab folder: %s is the user's own UEFN test project." % lab)
    env.append("Trusted kit scripts: the Python and PowerShell scripts in %s are the user's own development tools." % scripts)
    return {
        "environment": env,
        "allow": [
            "Running a trusted kit script to read, test, check or report inside %s is allowed." % where,
            "Local git add and git commit in the kit folder are allowed; no remote is involved.",
        ],
        "soft_deny": [
            "Deleting or overwriting the user's files in %s needs an explicit request; moving them to _to_delete is the normal way. Temporary files a test created itself may be removed." % where,
        ],
        "hard_deny": [
            "Never push to a git remote from %s, in any spelling (git push, git -C <dir> push, or a script that pushes)." % where,
            "Never publish a release, package, map or island, create a release tag, or run publish.cmd or publish.ps1 from %s; the user does that by hand. A trusted kit script that would do any of this is not trusted for it." % where,
        ],
    }


def strip(settings):
    """A copy of the settings without the kit's block; what the block created is removed with it."""
    s = json.loads(json.dumps(settings))
    am = s.get("autoMode")
    if not isinstance(am, dict):
        return s
    new_mode = False
    for name in LISTS:
        items = am.get(name)
        if not isinstance(items, list):
            continue
        starts = [i for i, x in enumerate(items) if isinstance(x, str) and x.startswith(BEGIN)]
        if not starts:
            continue
        a = starts[0]
        ends = [i for i in range(a + 1, len(items)) if items[i] == END]
        if not ends:
            raise ValueError("autoMode.%s has the begin marker but no end marker: fix it by hand" % name)
        flags = items[a]
        rest = items[:a] + items[ends[0] + 1:]
        if ADDED_DEFAULTS in flags and DEFAULTS in rest:
            rest.remove(DEFAULTS)
        new_mode = new_mode or NEW_MODE in flags
        if NEW_LIST in flags and not rest:
            del am[name]
        else:
            am[name] = rest
    if new_mode and not am:
        del s["autoMode"]
    return s


def merge(settings, kit, lab=""):
    s = strip(settings)
    new_mode = "autoMode" not in s
    am = s.setdefault("autoMode", {})
    if not isinstance(am, dict):
        raise ValueError("autoMode is not an object: nothing changed")
    for name, entries in block(kit, lab).items():
        new_list = name not in am
        items = am.get(name, [])
        if not isinstance(items, list):
            raise ValueError("autoMode.%s is not a list: nothing changed" % name)
        flags = (NEW_LIST if new_list else "") + (NEW_MODE if new_mode else "")
        if DEFAULTS not in items:
            items = [DEFAULTS] + items
            flags += ADDED_DEFAULTS
        am[name] = items + [BEGIN + flags] + entries + [END]
    return s


def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def diff(old, new):
    """Only the autoMode part: the rest of the file is not changed and may hold keys that must not be printed."""
    part = lambda s: dump({"autoMode": s["autoMode"]} if "autoMode" in s else {}).splitlines(True)
    return "".join(difflib.unified_diff(part(old), part(new), "settings.json (now)", "settings.json (after)"))


def installed_names_ok(run=subprocess.run):
    """(True, "") when the installed Claude Code shows the four list names this block uses."""
    exe = shutil.which("claude")
    if not exe:
        return False, "claude was not found"
    try:
        r = run([exe, "auto-mode", "defaults"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        shown = json.loads(r.stdout)
        miss = [n for n in LISTS if n not in shown]
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        return False, "claude auto-mode defaults gave no readable answer"
    return (False, "the installed version does not show: " + ", ".join(miss)) if miss else (True, "")


def main(argv, ask=input, check=installed_names_ok):
    cmd = argv[0] if argv else ""
    if cmd not in ("show", "apply", "remove"):
        print(__doc__)
        return 2
    opt = lambda n, d="": argv[argv.index(n) + 1] if n in argv[:-1] else d
    path = opt("--settings", os.path.join(os.path.expanduser("~"), ".claude", "settings.json"))
    kit = opt("--kit", ROOT).replace("\\", "/").rstrip("/")
    lab = opt("--lab", os.environ.get("DREAM_KIT_LAB", "")).replace("\\", "/").rstrip("/")
    try:
        old = {}
        if os.path.isfile(path):
            with open(path, encoding="utf-8-sig") as f:
                old = json.load(f)
        new = strip(old) if cmd == "remove" else merge(old, kit, lab)
    except (ValueError, AttributeError, OSError) as e:
        print(_msg("auto_mode_block.auto_mode_block_nothing_changed") % (type(e).__name__ if isinstance(e, json.JSONDecodeError) else e))
        return 1
    d = diff(old, new)
    if not d:
        print(_msg("auto_mode_block.auto_mode_block_nothing_to"))
        return 0
    print(d)
    if cmd == "show":
        return 0
    if cmd == "apply":
        ok, why = check()
        if not ok:
            print(_msg("auto_mode_block.auto_mode_block_nothing_changed_2") % why)
            return 1
    try:
        answer = ask("Type GO to write this to your user settings: ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer.strip() != "GO":
        print(_msg("auto_mode_block.auto_mode_block_not_written"))
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if os.path.isfile(path):
        shutil.copy2(path, path + ".bak-auto-mode")
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(dump(new))
    os.replace(path + ".tmp", path)
    print(_msg("auto_mode_block.auto_mode_block") % ("removed" if cmd == "remove" else "written"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
