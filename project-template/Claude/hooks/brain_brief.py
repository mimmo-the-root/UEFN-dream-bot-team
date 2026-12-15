#!/usr/bin/env python3
"""brain_brief.py - the second brain, wired into OpenCode. No AI tokens. Silent and harmless when the second brain is off.

  python brain_brief.py start        SessionStart hook: prints wiki/hot.md and how many raw sources wait to be ingested,
                                     runs daily free checks (links, dups, stats, status, clippings count).
  python brain_brief.py after-edit   PostToolUse hook (Edit|Write): when a page under <vault>/wiki was just written, runs the free checks
                                      (broken links, quotes that are not in their raw file). Exit code 2 sends the problems back to Claude
                                      in the same turn, so the page is fixed before the work moves on.
  python brain_brief.py turn          UserPromptSubmit hook: prints plan/HOT.md (at most 40 lines) at EVERY turn for Cod, even while
                                      the second brain is off. The cache is written by hooks/hot_update.py.

The vault is $SECOND_BRAIN, else the "Second brain path" in ~/.config/opencode/AGENTS.md (rule 11). While that is still the placeholder, the vault modes are silent; the turn cache is not.
Everything is best effort: a failure here never blocks a session.
"""
import json, os, re, subprocess, sys

HOME = os.environ.get("UEFN_HOME") or os.path.join(os.path.expanduser("~"), ".config", "opencode")
CHECK = os.path.join(HOME, "skills", "second-brain-query", "scripts", "vault_check.py")
UPKEEP = os.path.join(os.path.dirname(__file__), "brain_upkeep.py")


def _project_vault():
    """The vault written in this project's Claude/brain-vault.txt (one line, a folder path); "" when absent. Same file ensure-brain.ps1 reads."""
    try:
        t = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brain-vault.txt"), encoding="utf-8").read().strip().strip('"')
        return t if t and t != "<SECOND_BRAIN_PATH>" else ""
    except OSError:
        return ""


def vault():
    p = os.environ.get("SECOND_BRAIN", "") or _project_vault()
    if not p:
        m = None
        for fn in ("AGENTS.md", "CLAUDE.md"):
            try:
                m = re.search(r"\*\*Second brain path\*\*:\s*`([^`]*)`", open(os.path.join(HOME, fn), encoding="utf-8").read())
                break
            except OSError:
                continue
        if not m:
            return ""
        p = m.group(1)
    if not p or p == "<SECOND_BRAIN_PATH>" or not os.path.isdir(p):
        return ""
    return os.path.abspath(p)


def run(*args):
    r = subprocess.run([sys.executable, CHECK, *args, "--vault", V], capture_output=True, text=True, timeout=25, errors="replace")
    return r.returncode, (r.stdout or "").strip()


def free_checks():
    """Run daily free checks via brain_upkeep.py"""
    if not os.path.isfile(UPKEEP):
        return None
    try:
        r = subprocess.run([sys.executable, UPKEEP, "free", "--vault", V], capture_output=True, text=True, timeout=30, errors="replace")
        return r.stdout.strip() if r.stdout.strip() else None
    except Exception:
        return None


def start():
    hot = run("hot")[1]
    status = run("status")[1].splitlines()
    out = ["Second brain is on: %s" % V,
           "Read order: wiki/hot.md (below) -> wiki/index.md -> the thematic wiki-index -> only then the page. Never read the vault for general coding questions."]
    if hot:
        out += ["--- wiki/hot.md ---", hot]
    else:
        out.append("(no wiki/hot.md yet: second-brain-librarian writes it, a dozen lines, after the next compile or handoff)")
    if status:
        out.append("Ingest: " + status[-1])

    # Run daily free checks
    fc = free_checks()
    if fc:
        out.append("Free checks: " + fc)

    print("\n".join(out))
    return 0


def hot_turn():
    """Inject the HOT plan cache at every Cod turn. Read-only, bounded, independent of the vault."""
    project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    path = os.path.join(project, "Claude", "plan", "HOT.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = [line.rstrip("\r\n") for line in handle][:39]
    except OSError:
        return 0
    if lines:
        sys.stdout.write("--- plan/HOT.md (every turn) ---\n" + "\n".join(lines) + "\n")
    return 0


def after_edit():
    try:
        path = (json.load(sys.stdin).get("tool_input") or {}).get("file_path") or ""
    except ValueError:
        return 0
    if not path:
        return 0
    f, w = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.join(V, "wiki") + os.sep)
    if not f.startswith(w) or not f.endswith(".md"):
        return 0
    problems = []
    rc, o = run("quotes")
    if rc == 2:
        problems += [l for l in o.splitlines() if not l.startswith("quotes:")]
    rc, o = run("links")
    problems += [l for l in o.splitlines() if "->" in l]
    if problems:
        sys.stderr.write("Second brain checks failed after writing %s:\n%s\nFix the page now (the checks cost no tokens).\n" % (os.path.relpath(path, V), "\n".join(problems[:15])))
        return 2
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "turn":
        sys.exit(hot_turn())
    try:
        V = vault()
        if not V or not os.path.isfile(CHECK) or mode not in ("start", "after-edit"):
            sys.exit(0)
        sys.exit(start() if mode == "start" else after_edit())
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
