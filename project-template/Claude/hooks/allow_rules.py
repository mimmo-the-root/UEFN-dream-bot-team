"""allow_rules.py - kit_doctor check: permissions.allow rules that are too broad, stale, or allow a git push.

Reads the user settings and the project settings. Changes nothing."""
import json, os, re

BROAD = re.compile(r"^(Bash|PowerShell)(\((\*|(python3?|py|py -3|node|bash|sh|cmd|powershell|pwsh|git)(:\*| ?\*))\))?$")
PUSH = re.compile(r"^(Bash|PowerShell)\(git (.*\s)?push\b")
SCRIPT = re.compile(r"""(?<![^\s"'(])[^\s"'():]*(?::[\\/])?[^\s"'():*]*[\\/][^\s"'():*]+\.(?:py|ps1|sh|cmd)(?![\w.])""")
SECRET = re.compile(r"(?i)((?:key|token|secret|password|authorization)[\w-]*\s*[=:]\s*)[^\s)]+|\b(?:sk|ghp|gho|github_pat|AIza)[-_A-Za-z0-9]{12,}")


def safe(rule, home):
    """The rule as it can be printed: no key values, no home folder path."""
    rule = SECRET.sub(lambda m: (m.group(1) or "") + "***", rule)
    for h in (home, home.replace("\\", "/")):
        rule = rule.replace(h, "~")
    return rule[:90]


def check(project, home=None):
    """[(status, text)] for kit_doctor."""
    home = home or os.path.expanduser("~")
    files = [("user settings", os.path.join(home, ".claude", "settings.json")),
             ("project settings", os.path.join(project, ".claude", "settings.json")),
             ("project local settings", os.path.join(project, ".claude", "settings.local.json"))]
    out, read = [], 0
    for name, path in files:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8-sig") as f:
                perms = json.load(f).get("permissions") or {}
            rules = perms.get("allow") or []
            # a rule may be meant for one of the extra working folders, so a script found there is not stale
            bases = [project] + [os.path.join(project, d) for d in perms.get("additionalDirectories") or [] if isinstance(d, str)]
        except (OSError, ValueError, AttributeError, TypeError):
            out.append(("NOT ASSESSED", "Allow rules: the %s file could not be read." % name))
            continue
        read += 1
        push, broad, stale = [], [], []
        for r in (x for x in rules if isinstance(x, str)):
            if PUSH.match(r):
                push.append(r)
            elif BROAD.match(r):
                broad.append(r)
            elif r.startswith(("Bash(", "PowerShell(")):
                paths = [p for p in SCRIPT.findall(r) if "$" not in p and "%" not in p and not p.startswith("~")]
                if paths and not any(os.path.isfile(os.path.join(b, p)) for b in bases for p in paths):
                    stale.append(r)
        for status, found, what in (("PROBLEM", push, "lets git push run without asking"),
                                    ("NOTE", broad, "too broad, it lets any command through"),
                                    ("NOTE", stale, "stale, the script it names is not there")):
            if found:
                out.append((status, "Allow rules in the %s: %d %s (e.g. %s). Remove by hand in /permissions." % (name, len(found), what, safe(found[0], home))))
    if read and not out:
        out.append(("OK", "Allow rules: none too broad, stale or allowing a push."))
    return out
