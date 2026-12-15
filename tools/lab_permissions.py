#!/usr/bin/env python3
"""lab_permissions.py - temporary PRUDENT permission block for a Lab project (opt-in).

Usage: python tools/lab_permissions.py PROJECT_DIR [--remove]

Acts only when LAB-PROJECT.txt (project root or Claude/) has the line
'lab-permissions: prudent'. Otherwise it does nothing and says so.
The block only ADDS deny rules to the project's opencode.json `permissions`
list (git push, rm -rf, curl|sh, writes to keys.env, ~/.ssh and, when a second
brain path is set, edits on its raw/ folder); it allows nothing new. Other keys
of opencode.json are kept. Writes go to a temp file, then rename. The entries
really added are remembered in .opencode/lab_permissions.json so --remove takes
out exactly those. Stdlib only; touches nothing outside the project dir.
"""
import json, os, re, sys, tempfile

MARKER = "lab-permissions: prudent"
VAULT_PATH = re.compile(r"\*\*Second brain path\*\*:\s*`([^`]*)`", re.I)

# OpenCode permission rules ({action, resource, effect}); last matching rule wins.
DENY = [
    {"action": "shell", "resource": "git push *", "effect": "deny"},
    {"action": "shell", "resource": "rm -rf *", "effect": "deny"},
    {"action": "shell", "resource": "curl * | sh*", "effect": "deny"},
    {"action": "shell", "resource": "curl * | bash*", "effect": "deny"},
    {"action": "shell", "resource": "wget * | sh*", "effect": "deny"},
    {"action": "shell", "resource": "wget * | bash*", "effect": "deny"},
    {"action": "edit", "resource": "*keys.env", "effect": "deny"},
    {"action": "edit", "resource": "~/.ssh/**", "effect": "deny"},
]


def _paths(project_dir):
    root = os.path.realpath(project_dir)
    return root, os.path.join(root, "opencode.json"), os.path.join(root, ".opencode", "lab_permissions.json")


def _key(rule):
    return (rule.get("action"), rule.get("resource"), rule.get("effect")) if isinstance(rule, dict) else None


def vault_path(home=None):
    """The configured second brain path, or '' when it is unset or still the placeholder."""
    p = os.environ.get("SECOND_BRAIN", "").strip()
    if not p:
        base = home or os.environ.get("UEFN_HOME") or os.path.join(os.path.expanduser("~"), ".config", "opencode")
        m = None
        for fn in ("AGENTS.md", "CLAUDE.md"):
            try:
                with open(os.path.join(base, fn), encoding="utf-8", errors="replace") as f:
                    m = VAULT_PATH.search(f.read())
                if m:
                    break
            except OSError:
                continue
        p = m.group(1).strip() if m else ""
    return "" if p == "<SECOND_BRAIN_PATH>" else p


def vault_raw_rule(home=None):
    """Deny rule for the vault's raw folder (the owner's inbox), or None with no vault path."""
    p = vault_path(home)
    if not p:
        return None
    return {"action": "edit", "resource": "%s/raw/**" % p.replace("\\", "/").rstrip("/"), "effect": "deny"}


def rules(home=None):
    """The complete deny list for this machine: the static block plus the vault rule, if any."""
    rule = vault_raw_rule(home)
    out = [dict(r) for r in DENY]
    if rule and _key(rule) not in {_key(r) for r in out}:
        out.append(rule)
    return out


def opted_in(project_dir):
    root = os.path.realpath(project_dir)
    for rel in ("LAB-PROJECT.txt", os.path.join("Claude", "LAB-PROJECT.txt")):
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    if any(ln.strip().lower() == MARKER for ln in f):
                        return True
            except OSError:
                pass
    return False


def _inside(root, path):
    return os.path.realpath(path).startswith(root + os.sep)


def _load(path):
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("%s is not a JSON object" % path)
    return data


def _write(root, path, data):
    if not _inside(root, os.path.dirname(path)) and os.path.realpath(os.path.dirname(path)) != root:
        raise ValueError("refusing to write outside the project: " + path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def _deny_list(settings):
    perms = settings.get("permissions")
    if not isinstance(perms, list):
        return []
    return [r for r in perms if isinstance(r, dict) and r.get("effect") == "deny"]


def check_missing(project_dir, home=None):
    """Return a warning string if LAB-PROJECT.txt says prudent but the block is missing, else ''."""
    try:
        if not opted_in(project_dir):
            return ""
        _root, sp, _st = _paths(project_dir)
        have = {_key(r) for r in _deny_list(_load(sp))}
        missing = [r for r in rules(home) if _key(r) not in have]
        if missing:
            return ("LAB-PROJECT.txt asks for 'lab-permissions: prudent' but %d deny rule(s) are missing in opencode.json. "
                    "Run: python tools/lab_permissions.py %s" % (len(missing), project_dir))
    except (OSError, ValueError):
        return "lab-permissions: could not read opencode.json (check that it is valid JSON)."
    return ""


def _add(project_dir, wanted):
    root, sp, st = _paths(project_dir)
    if not _inside(root, sp):
        return False, "opencode.json resolves outside the project: nothing done."
    settings = _load(sp)
    perms = settings.get("permissions")
    if perms is None:
        perms = settings["permissions"] = []
    if not isinstance(perms, list):
        return False, "permissions is not a list: nothing done."
    have = {_key(r) for r in perms if isinstance(r, dict)}
    add = [r for r in wanted if _key(r) not in have]
    if not add:
        return False, "Block already present: no change."
    # The lab block must be the LAST matching rules (OpenCode: last matching rule wins).
    perms.extend(add)
    _write(root, sp, settings)
    try:
        prev = _load(st).get("added", [])
    except (OSError, ValueError):
        prev = []
    prev_keys = {_key(r) for r in prev}
    _write(root, st, {"added": prev + [r for r in add if _key(r) not in prev_keys]})
    return True, "Added %d deny rule(s) to opencode.json." % len(add)


def apply(project_dir, home=None):
    """Returns (changed, message)."""
    if not opted_in(project_dir):
        return False, "No 'lab-permissions: prudent' line in LAB-PROJECT.txt: nothing done."
    return _add(project_dir, rules(home))


def ensure_vault_rule(project_dir, home=None):
    """Release step: protect the vault's raw folder when a path is set, with or without lab opt-in."""
    rule = vault_raw_rule(home)
    if not rule:
        return False, "No second brain path set: no vault rule to write."
    return _add(project_dir, [rule])


def remove(project_dir):
    root, sp, st = _paths(project_dir)
    if not os.path.isfile(st):
        return False, "No block recorded: nothing to remove."
    added = {_key(r) for r in _load(st).get("added", [])}
    settings = _load(sp)
    perms = settings.get("permissions")
    if not isinstance(perms, list):
        perms = []
    keep = [r for r in perms if not (isinstance(r, dict) and _key(r) in added)]
    changed = len(keep) != len(perms)
    if changed:
        if keep:
            settings["permissions"] = keep
        else:
            settings.pop("permissions", None)
        _write(root, sp, settings)
    os.remove(st)
    return changed, "Removed the lab block." if changed else "Block was already gone."


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or any(a.startswith("--") and a != "--remove" for a in argv):
        print(__doc__.strip().splitlines()[2])
        return 2
    try:
        _c, msg = remove(args[0]) if "--remove" in argv else apply(args[0])
    except (OSError, ValueError) as e:
        print("lab_permissions: " + str(e))
        return 1
    print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
