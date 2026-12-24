#!/usr/bin/env python3
"""kit_doctor.py - diagnose (and with --fix repair) the common kit problems of ONE project. Zero AI tokens.

Usage (from the project folder): python Claude/hooks/kit_doctor.py [--fix] [--project DIR]
Prints one line per check: OK / FIXED / PROBLEM / NOT ASSESSED (a check that could not run), then a one-line summary. Never deletes anything.
Env UEFN_KIT_TEMPLATE and UEFN_HOME (profile dir, default ~/.claude) exist for tests.
"""
import json, os, re, subprocess, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_sync  # noqa: E402


def load_on_startup_check(path=None):
    """UEFN opens on the home screen unless 'Load on Startup' is 'Most Recent Project'; then a relaunch after a crash cannot reopen the project.
    Returns (status, text), or None when the UEFN settings file is not there (UEFN not installed or never started)."""
    try:
        import uefn_session as us
        path = path or us.settings_file()
        if not os.path.isfile(path):
            return None
        text = us.read_text(path)
        val = us.ini_get(text, us.SECTION, us.LOAD_KEY)
    except Exception:  # noqa: BLE001  the doctor must never fail because of this
        return None
    if (val or "").strip().lower() in ("lastproject", "mostrecentproject", "true", "1"):
        return ("OK", "UEFN opens the most recent project at start, so a relaunch after a crash can reopen it.")
    return ("NOTE", "UEFN opens on the home screen at start, so the kit cannot reopen your project after a crash. "
            "Set Editor Preferences > Loading & Saving > Load on Startup to Most Recent Project (or, with UEFN closed: python Claude/hooks/uefn_session.py set-load-on-startup LastProject).")


DEBUG_FLAGS = ["exchange_log", "problems_log", "pending_tests", "task_status_log", "router_error_log", "safety_samples"]
DEBUG_DEFAULTS = {"exchange_log": True, "problems_log": True, "pending_tests": True, "task_status_log": True, "router_error_log": True, "safety_samples": False}


def debug_flags_check(project):
    """T-091: prints the six debug flags of Claude/config/kit-settings.json (missing or broken file = defaults). Returns (status, text)."""
    flags, note = dict(DEBUG_DEFAULTS), ""
    p = os.path.join(project, "Claude", "config", "kit-settings.json")
    if os.path.isfile(p):
        try:
            dbg = json.load(open(p, encoding="utf-8")).get("debug", {})
            for k in DEBUG_FLAGS:
                if isinstance(dbg.get(k), bool):
                    flags[k] = dbg[k]
        except (ValueError, OSError, AttributeError):
            note = " (settings file is broken, defaults shown)"
    else:
        note = " (no settings file, defaults shown)"
    return ("NOTE" if "broken" in note else "OK", "Debug flags: " + ", ".join("%s=%s" % (k, "on" if flags[k] else "off") for k in DEBUG_FLAGS) + note)


PROCESS_MATCH = "pipeline_guardian|agent-console-server|watchdog"
PS_BODY = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '%s' } | "
           "Select-Object @{n='pid';e={$_.ProcessId}}, @{n='ppid';e={$_.ParentProcessId}}, "
           "@{n='started';e={$_.CreationDate.ToString('s')}}, @{n='cmd';e={$_.CommandLine}} | ConvertTo-Json -Compress" % PROCESS_MATCH)
_SUPERVISOR_CACHE = None


def process_inspect_command():
    if os.name == "nt":
        return 'powershell -NoProfile -Command "%s"' % PS_BODY
    return "ps -eo pid=,ppid=,lstart=,args= | grep -E '%s'" % PROCESS_MATCH


def anonymize(text):
    text = str(text or "")
    home = os.path.expanduser("~")
    if home and len(home) > 3:
        text = re.sub(re.escape(home), "***anonymized***", text, flags=re.I)
    return re.sub(r"[\w.+-]+@[\w.-]+\.\w+", "***anonymized***", text)


def normalize_processes(rows):
    out = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        cmd = " ".join(str(row.get("cmd") or row.get("CommandLine") or row.get("args") or "").split())
        if "Get-CimInstance Win32_Process" in cmd or "ps -eo pid" in cmd:
            continue
        cmd = anonymize(cmd)
        low = cmd.lower()
        if not any(k in low for k in ("pipeline_guardian", "agent-console-server", "watchdog")):
            continue
        out.append({"pid": row.get("pid") or row.get("ProcessId") or "?",
                    "ppid": row.get("ppid") or row.get("ParentProcessId") or "",
                    "started": row.get("started") or row.get("created") or row.get("CreationDate") or "?",
                    "cmd": cmd})
    return out


def supervisor_processes():
    global _SUPERVISOR_CACHE
    fake = os.environ.get("UEFN_KIT_DOCTOR_PROCESSES")
    if fake:
        try:
            with open(fake, encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                raw = raw.get("processes") or raw.get("procs") or []
            return normalize_processes(raw)
        except (OSError, ValueError, TypeError):
            return []
    if _SUPERVISOR_CACHE is not None:
        return _SUPERVISOR_CACHE
    try:
        if os.name == "nt":
            out = subprocess.run(["powershell", "-NoProfile", "-Command", PS_BODY], capture_output=True, text=True, timeout=60).stdout.strip()
            data = json.loads(out) if out else []
            if isinstance(data, dict):
                data = [data]
        else:
            out = subprocess.run(["ps", "-eo", "pid=,ppid=,lstart=,args="], capture_output=True, text=True, timeout=30).stdout
            data = []
            for line in out.splitlines():
                parts = line.split(None, 7)
                if len(parts) >= 8:
                    data.append({"pid": parts[0], "ppid": parts[1], "started": " ".join(parts[2:7]), "cmd": parts[7]})
        _SUPERVISOR_CACHE = normalize_processes(data)
    except Exception:
        _SUPERVISOR_CACHE = []
    return _SUPERVISOR_CACHE


def is_guardian(proc):
    cmd = str(proc.get("cmd") or "").lower()
    return "pipeline_guardian" in cmd and "supervise" in cmd


def guardian_roots(procs):
    guardians = [p for p in procs if is_guardian(p)]
    ids = {str(p["pid"]) for p in guardians}
    return [p for p in guardians if str(p.get("ppid") or "") not in ids]


def supervisor_check(project):
    procs = supervisor_processes()
    roots = guardian_roots(procs)
    consoles = [p for p in procs if "agent-console-server" in str(p.get("cmd") or "").lower()]
    watchdogs = [p for p in procs if "watchdog" in str(p.get("cmd") or "").lower() and not is_guardian(p)]
    rows = []
    for p in procs:
        kind = "guardian" if is_guardian(p) else ("console" if p in consoles else "watchdog")
        rows.append("%s pid %s started %s: %s" % (kind, p["pid"], p["started"], p["cmd"]))
    text = "Supervisory processes (%d guardian, %d console, %d watchdog): %s" % (
        len(roots), len(consoles), len(watchdogs), "; ".join(rows) or "none")
    if len(roots) > 1:
        text += " MORE THAN ONE GUARDIAN."
    text += " Inspect with: %s" % process_inspect_command()
    if len(roots) > 1:
        text += " Owner command if you want the kit to keep the newest: python tools/guardian_watch.py --lab <lab> --apply"
    return ("PROBLEM" if len(roots) > 1 else "OK"), text


def guardian_launcher_check(project):
    """T-795: a hand-written START-KIT-GUARDIAN*.cmd in the lab's plan/ folder that points to a folder that does not exist
    (an old machine's paths). The console Start ignores these files; the doctor says which one to delete."""
    plan = os.path.join(project, "Claude", "plan")
    bad = []
    try:
        names = sorted(n for n in os.listdir(plan) if n.upper().startswith("START-KIT-GUARDIAN") and n.lower().endswith(".cmd"))
    except OSError:
        names = []
    for name in names:
        try:
            with open(os.path.join(plan, name), encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        for m in re.finditer(r"[A-Za-z]:[\\/][^\s\"'<>|*?]*", text):
            if not os.path.exists(m.group(0).rstrip("\\/")):
                bad.append((name, m.group(0)))
                break
    if bad:
        return "PROBLEM", ("Guardian launcher: %s points to a folder that does not exist (%s). Delete %s; the console Start builds the command itself."
                           % (bad[0][0], bad[0][1], ", ".join(os.path.join("Claude", "plan", n) for n, _ in bad)))
    return "OK", "Guardian launcher: %s." % ("no hand-written launcher in Claude/plan" if not names else "%d launcher file(s), every path exists (Start ignores them anyway)" % len(names))


def temp_worktree_check(project):
    base = os.path.join(project, ".git", "worktrees")
    stale = []
    if os.path.isdir(base):
        for name in sorted(os.listdir(base)):
            if not (name.startswith("integrate-") or name.startswith("tmp-")):
                continue
            target = ""
            try:
                with open(os.path.join(base, name, "gitdir"), encoding="utf-8", errors="replace") as f:
                    target = f.read().strip()
            except OSError:
                pass
            if not target or not os.path.exists(target):
                stale.append(name)
    if stale:
        return "PROBLEM", ("Temp worktrees: leftover %s under .git/worktrees. Owner command from the project folder: git worktree prune"
                           % ", ".join(stale))
    return "OK", "Temp worktrees: none under .git/worktrees. Owner command to review: git worktree list"


def check(project, fix=False):
    out = []  # (status, text)
    add = lambda s, t: out.append((s, t))
    home = os.environ.get("UEFN_HOME") or os.path.join(os.path.expanduser("~"), ".claude")
    tpl = kit_sync.template_dir()

    # 1. kit versions
    pv = kit_sync._read_version(project)
    tv = kit_sync._read_version(tpl) if os.path.isdir(tpl) else ""
    if not os.path.isdir(tpl):
        add("PROBLEM", "No kit copy in your profile (%s). Run update-my-profile.cmd from your kit folder." % tpl)
    elif not pv:
        add("PROBLEM", "This project has no kit version file. Run /kit-update.")
    elif kit_sync._newer(tv, pv):
        if fix:
            try:
                kit_sync.run(project)
                add("FIXED", "Project updated from kit %s to %s (reload the console page and open a new session)." % (pv, tv))
            except Exception as e:  # noqa: BLE001
                add("PROBLEM", "Update from %s to %s failed: %s" % (pv, tv, e))
        else:
            add("PROBLEM", "Project is on kit %s, your profile has %s. Run /kit-update (or /kit-doctor --fix)." % (pv, tv))
    elif kit_sync._newer(pv, tv):
        add("PROBLEM", "Project (%s) is newer than your profile kit (%s). Run update-my-profile.cmd from your kit folder." % (pv, tv))
    else:
        add("OK", "Kit version %s, same as your profile." % pv)

    # 2. managed files that differ or are missing (reported only; the update fixes them)
    if os.path.isdir(tpl):
        bad = []
        for rel, full in kit_sync._walk(tpl):
            if any(rel.startswith(m) or rel == m for m in kit_sync.MANAGED):
                mine = os.path.join(project, rel)
                if not os.path.isfile(mine) or kit_sync._norm_hash(mine) != kit_sync._norm_hash(full):
                    bad.append(rel)
        if bad and not (tv and pv and kit_sync._newer(tv, pv)):
            add("PROBLEM", "%d kit file(s) differ from your profile copy (e.g. %s). Run /kit-update." % (len(bad), bad[0]))
        elif not bad:
            add("OK", "Kit files match your profile copy.")

    # 3. .verse backups would break the UEFN build
    stray = []
    for base, _, files in os.walk(os.path.join(project, "Claude", "logs")):
        stray += [os.path.join(base, f) for f in files if f.endswith(".verse")]
    if stray:
        if fix:
            kit_sync.neutralize_backups(project)
            add("FIXED", "%d .verse backup copy(ies) renamed to .verse.bak (UEFN compiles every .verse)." % len(stray))
        else:
            add("PROBLEM", "%d .verse backup copy(ies) under Claude/logs would break the UEFN build. /kit-doctor --fix renames them." % len(stray))
    else:
        add("OK", "No compilable .verse copies in Claude/logs.")

    # 4. settings.json valid + reminder hook
    sp = os.path.join(project, ".claude", "settings.json")
    if not os.path.isfile(sp):
        add("PROBLEM", "No .claude/settings.json: hooks are not active. Run /kit-update.")
    else:
        try:
            json.load(open(sp, encoding="utf-8"))
            if fix:
                notes = kit_sync.repair_settings(project)
                add("FIXED" if notes else "OK", notes[0] if notes else "Hook settings are valid.")
            else:
                add("OK", "Hook settings are valid JSON.")
        except ValueError as e:
            add("PROBLEM", "settings.json is not valid JSON (%s). Hooks are off; restore it or run /kit-update." % e)

    # 5. second brain path
    cm = os.path.join(home, "CLAUDE.md")
    try:
        m = re.search(r"\*\*Second brain path\*\*:\s*`([^`]*)`", open(cm, encoding="utf-8").read())
    except OSError:
        m = None
    if not m:
        add("OK", "Second brain: not configured (feature off).")
    elif m.group(1).strip() == "<SECOND_BRAIN_PATH>":
        add("OK", "Second brain: off (placeholder). Set the path in ~/.claude/CLAUDE.md rule 11 to enable it.")
    elif os.path.isfile(os.path.join(m.group(1), "CLAUDE.md")) and os.path.isdir(os.path.join(m.group(1), "wiki")):
        add("OK", "Second brain vault found.")
        wk = os.path.join(m.group(1), "wiki")
        if not os.path.isdir(os.path.join(wk, "kit")):
            add("NOTE", "Second brain: the kit's own knowledge is not in the vault yet. Copy second-brain-template/wiki/kit/ into %s (the helpers then answer 'how does the kit do this?' from it)." % wk)
        if not os.path.isfile(os.path.join(wk, "hot.md")):
            add("NOTE", "Second brain: no wiki/hot.md yet. The librarian writes it after the next compile or handoff; until then sessions start without the short cache.")
        if not os.path.isfile(os.path.join(home, "skills", "second-brain-query", "scripts", "vault_check.py")):
            add("NOTE", "Second brain: the free checks are missing (~/.claude/skills/second-brain-query). Run update-my-profile.cmd.")
    else:
        add("PROBLEM", "Second brain path %s is not a valid vault (needs CLAUDE.md and wiki/). Fix rule 11 in ~/.claude/CLAUDE.md." % m.group(1))

    # 6. docs format
    try:
        import docs_lint
        issues = docs_lint.lint(project)
        if issues:
            add("PROBLEM", "Docs format: %d issue(s), first: %s. Ask planner-docs to fix them." % (len(issues), issues[0]))
        else:
            add("OK", "Docs format is valid.")
    except Exception:  # noqa: BLE001
        add("NOT ASSESSED", "Docs format: the check could not run, so the docs are unchecked (not a pass).")

    # 7. secrets file kept out of git
    if os.path.isfile(os.path.join(project, ".mcp.json")) and os.path.isdir(os.path.join(project, ".git")):
        gi = os.path.join(project, ".gitignore")
        txt = open(gi, encoding="utf-8").read() if os.path.isfile(gi) else ""
        if ".mcp.json" not in txt:
            if fix:
                with open(gi, "a", encoding="utf-8", newline="\n") as f:
                    f.write(("\n" if txt and not txt.endswith("\n") else "") + ".mcp.json\n")
                add("FIXED", ".mcp.json added to .gitignore (it can hold a token).")
            else:
                add("PROBLEM", ".mcp.json may hold a token and is not in .gitignore. /kit-doctor --fix adds it.")
        else:
            add("OK", ".mcp.json is ignored by git.")

    # 8. MCP map (one per computer): a note, never a problem
    import time
    mdir = os.environ.get("UEFN_KIT_MCP_DIR") or os.path.join(home, "skills", "mcp-tool-contracts", "references", "map")
    latest = os.path.join(mdir, "latest.json")
    lasterr = None
    try:
        lasterr = json.load(open(os.path.join(mdir, "auto.json"), encoding="utf-8")).get("last_error")
    except (OSError, ValueError, AttributeError):
        pass
    if lasterr:
        add("NOTE", "The automatic MCP map failed on %s: %s. Run /mcp-snapshot to see it." % (lasterr.get("when", "?"), lasterr.get("text", "")))
    elif not os.path.isfile(latest):
        add("NOTE", "No map of UEFN's MCP tools yet. The kit makes it by itself the first time a session starts with UEFN open (or run /mcp-snapshot).")
    else:
        stamp = os.path.getmtime(latest)
        try:
            stamp = max(stamp, json.load(open(os.path.join(mdir, "auto.json"), encoding="utf-8")).get("last_full", 0))
        except (OSError, ValueError, AttributeError):
            pass
        age = (time.time() - stamp) / 86400.0
        if age > 30:
            add("NOTE", "The MCP map is %d days old: UEFN has not been open at a session start since. Open UEFN and start a session, or run /mcp-snapshot." % int(age))
        else:
            add("OK", "MCP map is recent (%d days)." % int(age))
    # 8b. guard files against the saved map (v1.124.104): a note, never a problem
    try:
        import guard_names
        gr = guard_names.stale(os.path.join(mdir, "latest.json"), HERE)
        if gr is None:
            add("NOT ASSESSED", "Guard files: no saved tool map, so the names in mcp-avoid.json and mcp-rejection-hints.json are unchecked.")
        else:
            gbad = [k for ks in gr[0].values() for k in ks]
            if gbad:
                add("NOTE", "Guard files name %d tool(s) the saved tool map does not have (e.g. %s). Run tests/test_guard_names.py in the kit repo." % (len(gbad), gbad[0]))
            else:
                add("OK", "Guard files: every tool name exists in the saved tool map.")
    except Exception as e:  # never let a side check break the doctor
        add("NOT ASSESSED", "Guard files check could not run (%s)." % type(e).__name__)
    # traces of other projects in the assets (v1.110): a warning, never a block
    try:
        import importlib.util
        mp = os.path.join(home, "hooks", "map_trace.py")
        if os.path.isfile(mp):
            sp = importlib.util.spec_from_file_location("map_trace", mp)
            mt = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mt)
            r = mt.find_root(project)
            kind = ""
            try:
                import kit_install
                kind = kit_install.get_kind(r) if r else ""
            except Exception:
                pass
            if r and kind != "fab":
                fnd, _n = mt.scan(r)
                if fnd:
                    add("NOTE", "%d asset(s) keep traces of other projects (copied by hand). Run  python %s %s --apply  to record it in BUGS.md." % (len(fnd), mp, project))
    except Exception:
        pass
    ls = load_on_startup_check()
    if ls:
        add(*ls)
    try:  # lab-only permission block (T-085): warn when opted in but missing
        sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
        import lab_permissions
        w = lab_permissions.check_missing(project)
        if w:
            add("NOTE", w)
    except Exception:  # tools/ is absent in an installed project: skip silently
        pass
    try:
        for s, tx in five_needs(project):
            add(s, tx)
    except Exception:  # never break the doctor
        pass
    add(*debug_flags_check(project))
    try:  # T-809: deny rules v2 must be in force
        import deny_rules
        miss = deny_rules.missing(project)
        add("OK", "Deny rules v2 are all in force.") if not miss else add("PROBLEM", "Deny rules missing: %s. Run /kit-update or add them to .claude/settings.json (see Claude/config/deny-rules.json)." % ", ".join(miss))
    except Exception:
        pass
    try:  # T-817: the path guard hook must be registered and its roots file readable
        import path_guard
        miss = path_guard.missing(project)
        add("OK", "Path guard is on (best effort for Bash).") if not miss else add("PROBLEM", "Path guard: %s. Run /kit-update." % miss)
    except Exception:
        pass
    try:  # T-815: broad, stale or push allow rules
        import allow_rules
        for s, tx in allow_rules.check(project):
            add(s, tx)
    except Exception:
        pass
    add(*supervisor_check(project))
    add(*temp_worktree_check(project))
    add(*guardian_launcher_check(project))
    return out


def five_needs(project):
    """v1.115: the five needs of a project, each critical or recommended, with the remedy in plain words.
    Returns [(status, text)] with status OK / PROBLEM (critical) / NOTE (recommended). Skipped when the project has no Claude/docs folder."""
    import time as _t
    docs = os.path.join(project, "Claude", "docs")
    if not os.path.isdir(docs):
        return []
    out = []
    def add(ok, critical, name, good, bad):
        out.append(("OK" if ok else ("PROBLEM" if critical else "NOTE"), "%s: %s" % (name, good if ok else bad)))
    rd = lambda n: open(os.path.join(docs, n), encoding="utf-8", errors="replace").read() if os.path.isfile(os.path.join(docs, n)) else ""
    road = rd("ROADMAP.md")
    rows = [l for l in road.splitlines() if re.match(r"^\|\s*T-\d+", l)]
    done = [l for l in rows if re.match(r"^\|[^|]*\|[^|]*\|\s*done", l, re.I)]
    # 1 instructions (critical)
    cm = os.path.join(project, "CLAUDE.md")
    add(os.path.isfile(cm) and "KIT:BEGIN" in open(cm, encoding="utf-8", errors="replace").read(), True, "Instructions",
        "the project rules are in place.", "the project has no kit rules (CLAUDE.md). Run /kit-update.")
    # 2 state (critical): a plan with tasks, and a status page that is not stale
    st = os.path.join(docs, "STATUS.md")
    age = (_t.time() - os.path.getmtime(st)) / 86400 if os.path.isfile(st) else None
    add(bool(rows) and age is not None and age <= 14, True, "State",
        "the plan has tasks and the status is fresh (%.0f day(s) old)." % (age or 0),
        "no task list yet. Run /task-list." if not rows else ("no status page. Ask Claude to write STATUS.md." if age is None else "the status page is %.0f days old. Ask Claude to refresh STATUS.md." % age))
    # 3 verification (critical once something is Done)
    ver = [n for n in ("PLAYTEST.md", "AUDIT.md", "DELIVERY-GATE.md") if os.path.isfile(os.path.join(docs, n))]
    add(not done or bool(ver), True, "Verification",
        "%s." % ("nothing is Done yet, no proof needed" if not done else "checks written: " + ", ".join(ver)),
        "%d task(s) are Done but there is no playtest, audit or delivery list. Run /environment --playtest and /audit." % len(done))
    # 4 scope (recommended): every task says how we know it works
    noacc = [l.split("|")[1].strip() for l in rows if len(l.split("|")) > 5 and not l.split("|")[4].strip()]
    add(not noacc, False, "Scope", "every task has a check that tells when it works.",
        "task(s) without a check: %s. Ask Claude to add the check." % ", ".join(noacc[:4]))
    # 5 lifecycle (critical when a command died half way; recommended handoff)
    run = os.path.join(project, "Claude", "relay", "running")
    stuck = [n for n in (os.listdir(run) if os.path.isdir(run) else []) if n.lower() != ".gitkeep" and os.path.isfile(os.path.join(run, n)) and (_t.time() - os.path.getmtime(os.path.join(run, n))) > 3600]
    add(not stuck, True, "Hand-over", "no command was left half done.",
        "a command stopped half way: %s. Ask Claude Code to finish it or write why it cannot." % ", ".join(stuck[:3]))
    hand = any(n.lower().startswith("handoff") for n in os.listdir(docs)) or os.path.isdir(os.path.join(project, "Claude", "logs", "handoff"))
    add(hand or not done, False, "Hand-over note", "a hand-over note exists.", "no hand-over note. Run /handoff at the end of a long session.")
    return out


def main():
    fix = "--fix" in sys.argv
    project = os.getcwd()
    if "--project" in sys.argv:
        project = sys.argv[sys.argv.index("--project") + 1]
    res = check(project, fix)
    for s, t in res:
        print("%-7s %s" % (s, t))
    n = sum(1 for s, _ in res if s == "PROBLEM")
    f = sum(1 for s, _ in res if s == "FIXED")
    na = sum(1 for s, _ in res if s == "NOT ASSESSED")
    print(_msg("kit_doctor.kit_doctor_problem_s_fixed") % (n, f, (", %d not assessed" % na) if na else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
