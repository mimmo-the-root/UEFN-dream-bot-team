#!/usr/bin/env python3
"""path_guard.py - T-817 path guard. PreToolUse hook on Write, Edit, MultiEdit, NotebookEdit and Bash.
Native Windows has no sandbox, so the rule "no files outside the kit or the project" is a key, not a request.

Refuses (exit 2, message on stderr) a write whose target is outside the allowed roots, or is a new folder or a copy of a project
inside the UEFN projects folder. Allowed roots come from ONE place, Claude/config/path-roots.json (env KIT_PATH_ROOTS names another
file, used by the tests): {project}, {project_root} (the folder that holds Content), {additional} (permissions.additionalDirectories
of the project settings, which is where the kit repo is), {vault} (second brain: $SECOND_BRAIN or the path in ~/.claude/CLAUDE.md),
{home}, plain paths, and "home_allow" = kit-managed names under ~/.claude.

Bash is BEST EFFORT: the hook sees only the text of the command. It checks redirect targets (> >> 2> &>), cp mv copy move xcopy
robocopy install ln, tee touch mkdir truncate, sed -i, curl -o, wget -O/-P, unzip -d, tar -C, git clone, and the PowerShell cmdlets
Copy-Item Move-Item Out-File Set-Content Add-Content New-Item Expand-Archive Invoke-WebRequest. It does NOT see a path built from a
variable, a path written by a script (python -c, a .py file), or anything a program decides to write. A target it cannot resolve is allowed.

Fails open: a missing or broken config, bad input or any error allows the call. Switch off with UEFN_KIT_GUARDS=0 or UEFN_KIT_PATH_GUARD=0.
No AI, no network, stdlib only."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NULLS = ("/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty", "nul", "con", "$null")
WRITE_TOOLS = {"write": "file_path", "edit": "file_path", "multiedit": "file_path", "notebookedit": "notebook_path"}
CP_LIKE = ("cp", "mv", "copy", "move", "xcopy", "robocopy", "install", "ln", "rsync", "ren", "rename")
FLAG_SLASH = re.compile(r"^/[A-Za-z?]+(:.*)?$")  # cmd.exe style flag such as /E or /MIR, never a path like /c/x


def _nc(p):
    return os.path.normcase(os.path.normpath(p))


def inside(p, root):
    return p == root or p.startswith(root.rstrip("\\/") + os.sep)


def project_dir():
    p = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.abspath(os.path.join(HERE, "..", ".."))
    return os.path.abspath(p)


def _json(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _vault():
    v = os.environ.get("SECOND_BRAIN", "")
    if v:
        return v
    try:
        t = open(os.path.join(os.path.expanduser("~"), ".claude", "CLAUDE.md"), encoding="utf-8", errors="replace").read()
    except OSError:
        return ""
    m = re.search(r"Second brain path\*\*:\s*`([^`]+)`", t)
    return m.group(1) if m and "<" not in m.group(1) else ""


def load(project):
    """Returns (roots, projects_folder, home_allowed) as normalised absolute paths, or None when there is no usable config."""
    cfg = _json(os.environ.get("KIT_PATH_ROOTS") or os.path.join(project, "Claude", "config", "path-roots.json"))
    if not isinstance(cfg, dict) or not cfg.get("roots"):
        return None
    home = os.path.expanduser("~")
    pr = os.path.dirname(project) if os.path.basename(project).lower() == "content" else project
    toks = {"{project}": [project], "{project_root}": [pr], "{home}": [home], "{vault}": [_vault()]}
    s = _json(os.path.join(project, ".claude", "settings.json")) or {}
    toks["{additional}"] = list((s.get("permissions") or {}).get("additionalDirectories") or [])

    def expand(items):
        out = []
        for it in items or []:
            for v in toks.get(it, [it]):
                if v and "{" not in v:
                    out.append(_nc(os.path.abspath(os.path.expanduser(v))))
        return out
    roots = expand(cfg.get("roots"))
    pf = expand([cfg.get("projects_folder") or ""]) or [_nc(os.path.dirname(pr))]
    hc = os.path.join(home, ".claude")
    allowed = [_nc(os.path.join(hc, n)) for n in cfg.get("home_allow") or []]
    return roots, pf[0], allowed


def resolve(raw, cwd):
    """Raw text of a target -> normalised absolute path, or '' when it cannot be known from the text (allowed)."""
    t = (raw or "").strip().strip("\"'")
    if not t or t.lower() in NULLS or t.startswith("&") or t == "-":
        return ""
    home = os.path.expanduser("~")
    temp = os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp"
    for k, v in (("$HOME", home), ("${HOME}", home), ("%USERPROFILE%", home), ("$USERPROFILE", home), ("$env:USERPROFILE", home),
                 ("$TEMP", temp), ("$TMP", temp), ("%TEMP%", temp), ("$env:TEMP", temp), ("${TMPDIR}", temp), ("$TMPDIR", temp)):
        if t.startswith(k):
            t = v + t[len(k):]
            break
    if t == "~" or t.startswith(("~/", "~\\")):
        t = home + t[1:]
    if re.search(r"[$`*?]|%\w+%|\$\(", t) or "{" in t:
        return ""  # variable, glob or substitution: not knowable from text
    if os.name == "nt":
        if t == "/tmp" or t.startswith("/tmp/"):
            t = temp + t[4:]
        m = re.match(r"^/([A-Za-z])(/.*)?$", t)
        if m:
            t = m.group(1).upper() + ":" + (m.group(2) or "/")
    if not os.path.isabs(t):
        t = os.path.join(cwd, t)
    return _nc(os.path.abspath(t))


def verdict_path(target, cfg, project):
    """'' to allow, or the reason to refuse, for one resolved target path."""
    roots, pf, home_ok = cfg
    if any(inside(target, r) for r in roots) or any(inside(target, h) for h in home_ok):
        return ""
    msg = "Refused by the kit (path guard): %s is outside the allowed folders (this project, the kit, the second brain vault, the kit-managed files in ~/.claude). " % target
    if inside(target, pf):
        near = [os.path.basename(r) for r in roots if os.path.dirname(r) == pf and os.path.basename(target[len(pf):].lstrip("\\/").split(os.sep)[0]).startswith(os.path.basename(r))]
        msg = ("Refused by the kit (path guard): %s is a new folder inside the UEFN projects folder%s. A copy or a backup of a UEFN project does not go there. " %
               (target, " (it looks like a copy of %s)" % near[0] if near else ""))
    return msg + "Write inside the project instead; park what you must keep in _to_delete/<yyyymmdd-hhmmss>/. Do not work around this refusal (no Temp, no Downloads, no other drive)."


# ---- Bash: text only, best effort -------------------------------------------------------------------------------------------

def _strip_heredocs(cmd):
    out, i = [], 0
    lines = cmd.split("\n")
    pending = []
    for ln in lines:
        if pending:
            if ln.strip() == pending[0]:
                pending.pop(0)
            continue
        out.append(ln)
        for m in re.finditer(r"<<-?\s*(['\"]?)([A-Za-z_][\w]*)\1", ln):
            pending.append(m.group(2))
    return "\n".join(out)


def lex(cmd):
    """Splits a command into segments; each is (words, redirect_targets). Quotes are respected, > inside quotes is text."""
    segs, words, reds = [], [], []
    cur, has, i, n = [], False, 0, len(cmd)
    want_red = False

    def flush():
        nonlocal cur, has, want_red
        if has:
            w = "".join(cur)
            if want_red:
                reds.append(w)
                want_red = False
            else:
                words.append(w)
        cur, has = [], False

    def end_seg():
        nonlocal words, reds, want_red
        flush()
        want_red = False
        if words or reds:
            segs.append((words, reds))
        words, reds = [], []

    while i < n:
        c = cmd[i]
        if c in "\"'":
            j = cmd.find(c, i + 1)
            j = n if j < 0 else j
            cur.append(cmd[i + 1:j]); has = True
            i = j + 1
            continue
        if c in " \t":
            flush(); i += 1; continue
        if c in ";\n|" or (c == "&" and not cmd.startswith("&>", i)):
            end_seg()
            i += 1
            while i < n and cmd[i] in "&|": i += 1
            continue
        if c == ">" or cmd.startswith("&>", i):
            if has and "".join(cur).isdigit():
                cur, has = [], False  # 2> : the digit is the fd, not a word
            else:
                flush()
            i += 2 if c == "&" else 1
            while i < n and cmd[i] in ">|": i += 1
            if i < n and cmd[i] == "&":  # >&2 : fd duplication, not a file
                i += 1
                while i < n and (cmd[i].isdigit() or cmd[i] == "-"): i += 1
                continue
            while i < n and cmd[i] in " \t": i += 1
            want_red = True
            continue
        if c == "<":
            flush(); i += 1
            while i < n and cmd[i] in "<-": i += 1
            while i < n and cmd[i] in " \t": i += 1
            j = i  # the input word is not a write target: read and drop it
            while j < n and cmd[j] not in " \t\n;|&": j += 1
            i = j
            continue
        cur.append(c); has = True; i += 1
    end_seg()
    return segs


def _args(words):
    """Non-option arguments of a command (options start with - ; cmd.exe /X flags are dropped too)."""
    return [w for w in words if not w.startswith("-") and not FLAG_SLASH.match(w)]


def _opt(words, *names):
    for k, w in enumerate(words):
        for nm in names:
            if w == nm and k + 1 < len(words):
                return words[k + 1]
            if nm.startswith("--") and w.startswith(nm + "="):
                return w.split("=", 1)[1]
    return ""


def _ps_param(words, *names):
    low = [w.lower() for w in words]
    for k, w in enumerate(low):
        if w.rstrip(":") in names and k + 1 < len(words):
            return words[k + 1]
    return ""


def targets_of(cmd, cwd):
    """Yields (raw_target, cwd_for_it) for every write target the text of a Bash command shows."""
    out = []
    for words, reds in lex(_strip_heredocs(cmd)):
        for r in reds:
            out.append((r, cwd))
        k = 0
        while k < len(words) and re.match(r"^[A-Za-z_]\w*=", words[k]):
            k += 1
        while k < len(words) and words[k].lower() in ("sudo", "command", "env", "time", "nohup", "builtin"):
            k += 1
        if k >= len(words):
            continue
        name = re.sub(r"\.exe$", "", os.path.basename(words[k].replace("\\", "/")).lower())
        rest = words[k + 1:]
        a = _args(rest)
        if name == "cd" and a:
            d = resolve(a[0], cwd)
            if d:
                cwd = d
        elif name in CP_LIKE:
            t = _opt(rest, "-t", "--target-directory")
            if t:
                out.append((t, cwd))
            elif name == "robocopy" and len(a) >= 2:
                out.append((a[1], cwd))
            elif len(a) >= 2:
                out.append((a[-1], cwd))
        elif name in ("tee", "touch", "mkdir", "truncate"):
            out.extend((x, cwd) for x in a if not (name == "truncate" and x.isdigit()))
        elif name in ("sed", "perl") and any(w.startswith("-i") or w == "--in-place" for w in rest) and len(a) >= 2:
            out.append((a[-1], cwd))
        elif name == "curl":
            t = _opt(rest, "-o", "--output", "--output-dir")
            if t:
                out.append((t, cwd))
        elif name == "wget":
            t = _opt(rest, "-O", "--output-document", "-P", "--directory-prefix")
            if t:
                out.append((t, cwd))
        elif name == "unzip":
            t = _opt(rest, "-d")
            if t:
                out.append((t, cwd))
        elif name == "tar":
            t = _opt(rest, "-C", "--directory")
            if t:
                out.append((t, cwd))
        elif name == "git" and len(a) >= 3 and a[0] == "clone":
            out.append((a[-1], cwd))
        elif name in ("copy-item", "cpi", "move-item", "mi"):
            t = _ps_param(rest, "-destination", "-dest")
            if t:
                out.append((t, cwd))
            elif len(a) >= 2:
                out.append((a[1], cwd))
        elif name in ("out-file", "set-content", "add-content", "new-item", "tee-object", "expand-archive", "invoke-webrequest", "iwr", "invoke-restmethod", "irm"):
            t = _ps_param(rest, "-filepath", "-path", "-literalpath", "-destinationpath", "-outfile")
            if t:
                out.append((t, cwd))
            elif a and name in ("out-file", "set-content", "add-content", "tee-object"):
                out.append((a[0], cwd))
    return out


def missing(project):
    """'' when the hook is registered in the project settings.json and the roots file is usable, else what is wrong (for kit_doctor)."""
    if load(project) is None:
        return "Claude/config/path-roots.json is missing or has no roots"
    s = _json(os.path.join(project, ".claude", "settings.json")) or {}
    for e in (s.get("hooks") or {}).get("PreToolUse", []):
        if any("path_guard.py" in h.get("command", "") for h in e.get("hooks", [])):
            return ""
    return "the PreToolUse hook path_guard.py is not in .claude/settings.json"


def verdict(tool, ti, cwd=None, project=None):
    """'' to allow the call, or the reason to refuse it."""
    project = project or project_dir()
    cfg = load(project)
    if cfg is None:
        return ""
    cwd = cwd or os.getcwd()
    key = WRITE_TOOLS.get(str(tool).lower())
    if key:
        raw = [(str(ti.get(key) or ""), cwd)]
    elif str(tool).lower() == "bash":
        raw = targets_of(str(ti.get("command") or ""), cwd)
    else:
        return ""
    for r, c in raw:
        p = resolve(r, c)
        if p:
            why = verdict_path(p, cfg, project)
            if why:
                return why
    return ""


def main():
    try:
        if os.environ.get("UEFN_KIT_GUARDS") == "0" or os.environ.get("UEFN_KIT_PATH_GUARD") == "0":
            return 0
        d = json.loads(sys.stdin.read() or "{}")
        why = verdict(d.get("tool_name") or "", d.get("tool_input") or {}, d.get("cwd") or None)
    except Exception:
        return 0  # a guard that breaks must never block the work
    if why:
        sys.stderr.write(why + "\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
