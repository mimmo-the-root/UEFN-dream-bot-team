#!/usr/bin/env python3
"""Install the kit into a NEW UEFN map, and remember whether a project is a map or a Fab product (v1.108).

Lives in ~/.claude/hooks. The kit template is ~/.claude/kit-template (a copy of project-template).

  python kit_install.py <Content folder or UEFN project root> --dry-run   # list what would be copied
  python kit_install.py <Content folder or UEFN project root> --apply     # copy it (never overwrites a file)
  python kit_install.py --kind <UEFN project root> map|fab                # remember the answer
  python kit_install.py --status <UEFN project root>                      # what is known about it

Rules: the kit is installed ONLY in a map. A Fab product is a small UEFN project whose components are
added to the customer's project later, so project-template is NEVER put in it. The answer
("map" or "fab") is kept in ~/.claude/kit-projects.json, outside the project, so the question is
asked once. Existing files are never overwritten; Claude/docs is never touched. Nothing is deleted.
"""
import importlib.util, re, json, os, shutil, sys

HOME = os.path.join(os.path.expanduser("~"), ".claude")
REGISTRY = os.path.join(HOME, "kit-projects.json")
SKIP_NAMES = {"KIT-VERSION.tmp", "__pycache__", ".git"}
SKIP_TOP = {"logs"}  # per-project data, created by the hooks


def template_dir():
    return os.environ.get("UEFN_KIT_TEMPLATE") or os.path.join(HOME, "kit-template")


def _norm(p):
    return os.path.normcase(os.path.abspath(p))


def _has_project_file(folder):
    try:
        return any(n.endswith(".uefnproject") for n in os.listdir(folder))
    except OSError:
        return False


def plugin_layout_root(folder):
    """T-1064: the project root when `folder` is exactly <root>/Plugins/<name> or <root>/Plugins/<name>/Content and
    <root> holds the .uefnproject; else None. No other depth qualifies. Same rule in the template's uefn_guard.py."""
    plugin = os.path.abspath(folder)
    if os.path.basename(plugin).lower() == "content":
        plugin = os.path.dirname(plugin)
    plugins = os.path.dirname(plugin)
    if os.path.basename(plugins).lower() != "plugins":
        return None
    root = os.path.dirname(plugins)
    return root if _has_project_file(root) else None


def is_uefn_project(folder):
    folder = os.path.abspath(folder)
    return (_has_project_file(folder) or _has_project_file(os.path.dirname(folder))
            or plugin_layout_root(folder) is not None)


def _content_of(root):
    """The Content folder of the project at `root`. Without <root>/Content, an old-layout project keeps it in a plugin:
    the plugin named like the project, else the only one. None when several plugins and none matches: never guess."""
    normal = os.path.join(root, "Content")
    if os.path.isdir(normal):
        return normal
    plugins = os.path.join(root, "Plugins")
    try:
        found = {n: os.path.join(plugins, n, "Content") for n in sorted(os.listdir(plugins))}
        names = {os.path.splitext(n)[0].lower() for n in os.listdir(root) if n.endswith(".uefnproject")}
    except OSError:
        return normal
    found = {n: c for n, c in found.items() if os.path.isdir(c)}
    if not found:
        return normal
    names.add(os.path.basename(root).lower())
    named = [c for n, c in found.items() if n.lower() in names]
    if named:
        return named[0]
    return next(iter(found.values())) if len(found) == 1 else None


def find_uefn_root(base):
    """(root, content) for a folder of a UEFN project (root, Content, plugin folder or plugin Content), or None."""
    base = os.path.abspath(base)
    root = plugin_layout_root(base)
    if root:
        content = base if os.path.basename(base).lower() == "content" else os.path.join(base, "Content")
        if os.path.isdir(content):
            return root, content
    for cand in (base, os.path.dirname(base)):
        if _has_project_file(cand):
            content = _content_of(cand)
            return (cand, content) if content else None
    return None


def load_registry():
    try:
        return json.load(open(REGISTRY, encoding="utf-8"))
    except Exception:
        return {}


def name_looks_fab(root):
    """True when the project folder name has FAB as a word (root_FAB_example, Fab-Pack, my.fab)."""
    return bool(re.search(r"(^|[^a-z0-9])fab([^a-z0-9]|$)", os.path.basename(os.path.abspath(root)), re.I))


def registered_kind(root):
    return load_registry().get(_norm(root), {}).get("kind")


def get_kind(root):
    """map / fab as the owner chose it; when nothing was chosen, a folder called ..._FAB_... counts as a Fab product."""
    return registered_kind(root) or ("fab" if name_looks_fab(root) else None)


def set_kind(root, kind):
    if kind not in ("map", "fab"):
        raise ValueError("kind must be map or fab")
    reg = load_registry()
    reg[_norm(root)] = {"kind": kind, "name": os.path.basename(os.path.abspath(root))}
    os.makedirs(os.path.dirname(REGISTRY), exist_ok=True)
    json.dump(reg, open(REGISTRY, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def kit_installed(content):
    return os.path.isfile(os.path.join(content, "Claude", "hooks", "kit_sync.py")) and os.path.isfile(os.path.join(content, "CLAUDE.md"))


def plan(content, tpl=None):
    """Files of the template that are missing in `content` (relative paths)."""
    tpl = tpl or template_dir()
    out = []
    for base, dirs, files in os.walk(tpl):
        rel_base = os.path.relpath(base, tpl)
        dirs[:] = [d for d in dirs if d not in SKIP_NAMES and not (rel_base == "Claude" and d in SKIP_TOP)]
        for f in files:
            if f in SKIP_NAMES:
                continue
            rel = os.path.normpath(os.path.join(rel_base, f))
            if not os.path.exists(os.path.join(content, rel)):
                out.append(rel)
    return sorted(out)


def apply(content, tpl=None):
    tpl = tpl or template_dir()
    done = []
    for rel in plan(content, tpl):
        dst = os.path.join(content, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(tpl, rel), dst)  # copy only, never replaces an existing file (plan() skips those)
        done.append(rel)
    # v1.124.70: write the explicit kit marker. Only the installer writes it, never a sync:
    # a foreign folder that merely looks like a kit project stays untouched.
    marker = os.path.join(content, "Claude", "KIT-UEFN-PROJECT")
    if not os.path.exists(marker):
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "w", encoding="utf-8") as f:
            f.write("UEFN kit project\nthis folder was registered by the kit installer (kit_install.py)\n")
        done.append("Claude/KIT-UEFN-PROJECT")
    done += ["protection rule " + r for r in _protect(content, tpl)]
    return done


def _protect(content, tpl):
    """T-878: the same protection deny rules an update adds (kit_sync.add_protection_rules); never fails the install."""
    try:
        path = os.path.join(tpl, "Claude", "hooks", "kit_sync.py")
        sys.path.append(os.path.dirname(path))
        spec = importlib.util.spec_from_file_location("kit_sync_install", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.add_protection_rules(content, tpl)
    except Exception:  # noqa: BLE001 - the first session start adds them anyway
        return []


def _start_fab_console(root):
    """Start the console of a Fab product (its own lab, port 8766 or the next free one) and say where it is; never fails. The kit's template console is NOT this one."""
    here = os.path.dirname(os.path.abspath(__file__))
    lab = os.path.join(here, "fab_lab.py")
    try:
        sys.path.insert(0, here)
        import fab_lab
        url = fab_lab.autostart(root)
    except Exception:
        url = None
    if url:
        return "console of this Fab product: running at %s (opened in the browser); do not start another and do not use the kit-template console" % url
    return ("console of this Fab product: could not start it by itself; run in the background `python \"%s\" console \"%s\"` (use `py -3` if `python` is not found) "
            "and tell the owner the address it prints. A Fab product has no Claude/hooks console: this one reads the product from the profile lab." % (lab, root))


def main(argv):
    if not argv:
        print(__doc__); return 2
    if argv[0] == "--kind":
        if len(argv) < 3:
            print("usage: --kind <UEFN project root> map|fab"); return 2
        set_kind(argv[1], argv[2]); print("remembered: %s = %s" % (argv[1], argv[2]))
        if argv[2] == "fab":   # the owner answered "Fab product" in this session: its console starts NOW, not only at the next session start
            print(_start_fab_console(argv[1]))
        return 0
    if argv[0] == "--status":
        r = find_uefn_root(argv[1]) if len(argv) > 1 else None
        if not r:
            print("not a UEFN project"); return 1
        print("root=%s kind=%s kit_installed=%s" % (r[0], get_kind(r[0]) or "unknown", kit_installed(r[1]))); return 0
    r = find_uefn_root(argv[0])
    if not r:
        print("not a UEFN project folder (no .uefnproject next to Content)"); return 1
    root, content = r
    if get_kind(root) == "fab":
        print("this is a Fab product: the kit is NOT installed in it (components get added to the customer's project)")
        print("its console is not the kit's: start it with `python fab_lab.py console \"%s\"` from the profile hooks folder (the session hook does it by itself)" % root); return 3
    if not os.path.isdir(os.path.join(os.path.expanduser("~"), ".claude")) or not os.path.isdir(template_dir()):
        print("kit template not found: run update-my-profile.cmd from the kit first"); return 4
    os.makedirs(content, exist_ok=True)
    files = plan(content)
    if "--apply" in argv:
        done = apply(content)
        set_kind(root, "map")
        print("installed %d file(s) into %s; next: read Claude/SETUP-INSTRUCTIONS.md and run it" % (len(done), content)); return 0
    print("dry-run: %d file(s) would be copied into %s (nothing written)" % (len(files), content))
    for f in files[:12]:
        print("  " + f.replace(os.sep, "/"))
    if len(files) > 12:
        print("  ... and %d more" % (len(files) - 12))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
