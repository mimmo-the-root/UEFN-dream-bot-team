#!/usr/bin/env python3
"""Global SessionStart hook (lives in ~/.claude/hooks, registered in ~/.claude/settings.json).
Brings ANY project that already has the kit (even a very old one, with no hook of its own) up to the
version in ~/.claude/kit-template. Silent when there is nothing to do. Never fails a session."""
import json, os, sys

def new_map_context(base, fab_only=False):
    """v1.108 (U2+U3): a UEFN project that has no kit yet. Returns the text for Claude, or None."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    try:
        import kit_install as ki
    except Exception:
        return None
    r = ki.find_uefn_root(base)
    if not r:
        return None
    root, content = r
    if ki.kit_installed(content) and not fab_only:
        return None
    kind = ki.get_kind(root)
    auto_fab = False
    if fab_only and (ki.registered_kind(root) or kind != "fab"):
        return None
    if not ki.registered_kind(root) and kind == "fab":  # v1.110: a folder called ..._FAB_... is a Fab product: no question, no template
        ki.set_kind(root, "fab")
        kind = "fab"
        auto_fab = True
    inst = 'python "%s"' % os.path.join(here, "kit_install.py")
    if kind == "fab":
        fp = os.path.join(here, "fab_pack.py")
        lab = os.path.join(here, "fab_lab.py")
        console_url = None
        try:   # the console of this product starts by itself and opens in the browser (never fails the session)
            import fab_lab
            console_url = fab_lab.autostart(root)
        except Exception:
            console_url = None
        if console_url:
            console_msg = "CONSOLE: it is already running at " + console_url + " (the kit started it and opened it in the browser): do not start a second one."
        else:
            console_msg = ("CONSOLE: the kit could not start it. At the START of your first reply, before anything else, start it yourself: "
                           "run in the background `python \"" + lab + "\" console \"" + root + "\"` (use `py -3` if `python` is not found), "
                           "and tell the owner the address it prints. If the owner already has a console open, do not start another.")
        return (("The folder name says FAB, so the kit registered this project as a Fab product by itself: tell the owner in one line (if it is a map: `%s --kind \"%s\" map`). " % (inst, root) if auto_fab else "") + "This UEFN project is registered as a FAB PRODUCT. Do NOT install the kit's project-template in it "
                "(its components are added to the customer's project later). Work on it normally. For the Fab package use "
                "the skill fab-product and the helper `python \"%s\" check|docs|zip \"%s\"` (check = Epic's upload rules, "
                "docs --apply = Documentation/ and FabListing/ inside Content/<Product>/, zip = the archive Fab wants). Run `check` before you say the package is ready. "
                "SCRIPTS: this project has no Claude/hooks, so every kit command that names `Claude/hooks/<script>.py` (skills_lib.py recipes / recipe-add, mcp_map.py, ...) is run from the profile copy in `%s` instead; the data they use is global. "
                "TOOL NAMES: never guess one: search the tool map with `py -3 <that folder>/mcp_map.py --find <keywords>` (renaming or moving an asset = AssetTools/move). "
                "RULES: scan the assets first (fab_assets.py), no assets copied by hand from other projects, no update_metadata_tags, exact parameter names, no list_properties on textures, never edit .uasset bytes or close the editor yourself (skill fab-product has the full list). "
                "FOLDERS: one folder per asset type inside Content/<Product>/ (Material, Texture, Widget_ui, Verse_device...), no asset loose in the product folder, no folder mixing kinds, Epic prefixes (M_ MI_ WBP_ T_ SM_ BP_); create each asset straight in its folder. After EVERY move or rename run Fix Up Redirectors on the product folder (skill fab-product rules 12 and 13): the kit checks both by itself. "
                "LEARNED: the lessons the owner approved from earlier Fab products are printed by `python fab_lab.py lessons` in the profile hooks folder: read them before you start. "
                "MATERIALS: when the owner confirms a material works, save it with `skills_lib.py recipe-add materials <file.json> \"<product name>\"` so the materials skill learns it. "
                "MECHANICS: before building a stand-alone device, a mechanic or a map template, look for a recipe: `skills_lib.py recipes mechanics <keyword>` and follow it (devices, settings, wiring, Verse files, assets, verify). When the owner confirms one works, run `fab_lab.py draft-recipe <project> \"<name>\"`, fill every TODO and save it with `skills_lib.py recipe-add mechanics <file.json> \"<product name>\"`. "
                "LESSONS: your UEFN MCP calls are recorded OUTSIDE the project (hook in the profile, folder ~/.claude/fab-lab/<Product>/), never inside it. "
                "When a material or mechanic is finished, run `python \"%s\" card \"%s\"`, fill in the TODO parts of the draft card and ask the owner whether to promote it into a skill or recipe. "
                "%s"
                % (fp, root, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit-template", "Claude", "hooks")), lab, root, console_msg))
    return ("NEW UEFN PROJECT WITHOUT THE KIT (%s). Before anything else, in your first reply: "
            "1) ask ONE question with AskUserQuestion: 'Is this a map (island) or a Fab product?' "
            "(skip it only if the owner already said which). "
            "2) If MAP: run `%s \"%s\" --dry-run`, tell the owner in one line how many files will be copied, ask for a yes, "
            "then run it again with --apply (it never overwrites a file), then read Claude/SETUP-INSTRUCTIONS.md and run it "
            "(on Windows use `py -3` if `python` is not found). The kit's hooks start working from the next session; say so. "
            "3) If FAB PRODUCT: run `%s --kind \"%s\" fab` (it also starts the console of the product and prints its address: tell the owner) and install NOTHING: a Fab product is a small UEFN project whose "
            "components are added to the customer's project, so project-template must never be put in it. "
            "The answer is remembered outside the project, so the question is not asked again."
            % (root, inst, content, inst, root))

def maybe_auto_update(tpl):
    """Once every 6 hours start a detached background check of the newest GitHub release (kit_fetch.py --auto). It never
    delays or fails the session; the new kit reaches this project at the NEXT session start. Off: set UEFN_KIT_AUTOUPDATE=0
    or create ~/.claude/kit-auto-update.off."""
    import subprocess, time
    home = os.path.join(os.path.expanduser("~"), ".claude")
    if os.environ.get("UEFN_KIT_AUTOUPDATE") == "0" or os.path.exists(os.path.join(home, "kit-auto-update.off")):
        return False
    fetch = os.path.join(tpl, "Claude", "hooks", "kit_fetch.py")
    stamp = os.path.join(home, "kit-update-check.stamp")
    if not os.path.isfile(fetch):
        return False
    try:
        try:   # v1.123.2: the first session start after the computer was switched on checks at once, then every 6 hours; a failed check is retried
            sys.path.insert(0, os.path.dirname(fetch))
            import update_clock
            if not update_clock.due(home):
                return False
            update_clock.attempt(home)
        except ImportError:   # an older profile without update_clock.py: the old rule, every 6 hours
            if os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 6 * 3600:
                return False
            with open(stamp, "w") as f:
                f.write(str(time.time()))
    except OSError:
        return False
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "close_fds": True}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
    else:
        kw["start_new_session"] = True
    subprocess.Popen([sys.executable, fetch, "--auto"], **kw)
    return True

def is_uefn_project(folder):
    """(v1.124.70) True when `folder` is a UEFN project root or its Content folder: a .uefnproject
    file sits in the folder itself or in its parent."""
    ki = _kit_install()
    return bool(ki and ki.is_uefn_project(folder))


def _kit_install():
    """kit_install.py lives next to this hook in the profile: one rule for both (T-1064)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import kit_install
        return kit_install
    except Exception:
        return None


def has_marker(folder):
    """(v1.124.70) True when the kit installer wrote the explicit marker in this folder.
    The marker is NEVER created by a sync: only the installer writes it."""
    folder = os.path.abspath(folder)
    for cand in (folder, os.path.join(folder, "Claude")):
        if os.path.isfile(os.path.join(cand, "KIT-UEFN-PROJECT")):
            return True
    return False


def eligible_for_sync(folder):
    """(v1.124.70) The kit acts only on UEFN projects: a .uefnproject file in the folder or its
    parent, or the explicit marker written by the kit installer. A foreign folder that merely has
    Claude/hooks and CLAUDE.md is left byte for byte alone."""
    return is_uefn_project(folder) or has_marker(folder)


def router_guard():
    """T-1061: Cod must never be stuck on a router that is not there. If the user's settings point at this computer and
    nothing answers (reboot, crash, killed router), start the router; if it cannot start, remove its address."""
    import subprocess, time, urllib.request
    try:
        with open(os.path.join(os.path.expanduser("~"), ".claude", "settings.json"), encoding="utf-8-sig") as f:
            base = str((json.load(f).get("env") or {}).get("ANTHROPIC_BASE_URL") or "")
    except (OSError, ValueError, AttributeError):
        return
    port = os.environ.get("DREAM_ROUTER_PORT", "8787")
    if base != "http://127.0.0.1:%s" % port:
        return

    def up():
        try:
            urllib.request.urlopen(base + "/health", timeout=1).close()
            return True
        except OSError:
            return False
    here = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(here, "dream_router.py")
    if up():
        return
    if os.path.isfile(script):
        kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "close_fds": True}
        if os.name == "nt":
            kw["creationflags"] = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
        else:
            kw["start_new_session"] = True
        subprocess.Popen([sys.executable, script, "serve"], **kw)
        for _ in range(10):
            time.sleep(0.5)
            if up():
                return
        subprocess.run([sys.executable, script, "release"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        return
    # no router on this computer any more: remove the address it left
    path = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")
    with open(path, encoding="utf-8-sig") as f:
        data = json.load(f)
    data["env"].pop("ANTHROPIC_BASE_URL", None)
    if data["env"].get("ANTHROPIC_AUTH_TOKEN", "").startswith("dream-router"):
        data["env"].pop("ANTHROPIC_AUTH_TOKEN")
    if not data["env"]:
        data.pop("env")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(path + ".tmp", path)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    try:
        router_guard()
    except Exception:
        pass
    base = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    tpl = os.path.join(os.path.expanduser("~"), ".claude", "kit-template")
    sync = os.path.join(tpl, "Claude", "hooks", "kit_sync.py")
    try:
        maybe_auto_update(tpl)
    except Exception:
        pass
    if not os.path.isfile(sync):
        return 0
    project = None
    candidates = [base, os.path.join(base, "Content"), os.path.dirname(base)]
    ki = _kit_install()
    found = ki.find_uefn_root(base) if ki else None
    if found:   # T-1064: a session opened in the project root of an old layout: the kit sits in the plugin Content
        candidates.append(found[1])
    for c in candidates:
        if os.path.isdir(os.path.join(c, "Claude", "hooks")) and os.path.isfile(os.path.join(c, "CLAUDE.md")):
            if eligible_for_sync(c):
                project = c
                break
            else:
                # Folder has kit files but is not a UEFN project and has no marker: leave it alone.
                return 0
    if project:  # a project that already has the kit but is called ..._FAB_... and was never classified: it is a Fab product
        ctx = new_map_context(project, fab_only=True)
        if ctx:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
            return 0
    if not project:
        ctx = new_map_context(base)
        if ctx:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
        return 0
    sys.path.insert(0, os.path.dirname(sync))
    os.environ["CLAUDE_PROJECT_DIR"] = project
    os.environ.setdefault("UEFN_KIT_TEMPLATE", tpl)
    import kit_sync
    kit_sync.HERE = os.path.dirname(sync)
    return kit_sync.main()

try:
    sys.exit(main())
except Exception:
    sys.exit(0)
