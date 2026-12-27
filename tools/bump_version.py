#!/usr/bin/env python3
"""bump_version.py - raises the kit version in every place at once, so no page ever shows an old one.

  python tools/bump_version.py --task T-NNN [--roadmap <path to ROADMAP.md>] [--title "short title"]

The kit version is 1.RELEASE.TASK and tools/next_version.py computes it from the roadmap release of the task (same release:
last number +1; new release: middle +1, last 0). Run it once per task. --release P<n>-R<n> can replace --task.
A typed number (X.Y.Z) is refused unless --exact is given (repairs only).

Changes: project-template/Claude/KIT-VERSION, tools/kit-release.txt, the router VERSION, every agent-console*.html, README.md (the "What's new (v1.108 - vX.Y.Z)" heading), then rebuilds
the manual, the kit wiki, the kit stats and whats-new.json. Adds a "## vX.Y.Z - title" entry at the top of CHANGELOG.md when there is none
(with a title); write its notes by hand, one bullet per change, starting with [feature], [fix] or [other].
The placeholder line it writes must be replaced: tests/test_changelog_notes.py fails (and publish.ps1 stops) while it is there.
Run it whenever the kit changes in a way the owner can see. publish.ps1 refuses to publish when the versions disagree."""
import glob, os, re, subprocess, sys

import next_version

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, s):
    open(p, "w", encoding="utf-8", newline="").write(s)


def main():
    argv = sys.argv[1:]

    def opt(name):
        if name not in argv:
            return ""
        i = argv.index(name)
        value = argv[i + 1] if i + 1 < len(argv) else ""
        del argv[i:i + 2]
        return value

    title, task, release, roadmap = opt("--title"), opt("--task"), opt("--release"), opt("--roadmap")
    exact = "--exact" in argv
    a = [x for x in argv if not x.startswith("--")]
    if task or release:
        try:
            _, new, release = next_version.compute(task, release, roadmap)
        except (ValueError, OSError) as e:
            print("bump_version: %s" % e)
            return 2
    elif exact and a and re.match(r"^\d+\.\d+\.\d+$", a[0]):
        new = a[0]
    else:
        print(__doc__)
        return 2
    vp = os.path.join(ROOT, "project-template", "Claude", "KIT-VERSION")
    old = rd(vp).strip()
    if old == new:
        print("already %s" % new)
    n = 0
    files = [vp] + sorted(glob.glob(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console*.html"))) + [os.path.join(ROOT, "README.md")]
    for p in files:
        s = rd(p)
        t = re.sub(r"(?<![\d.])" + re.escape(old) + r"(?![\d.])", new, s) if p != vp else new + ("\n" if s.endswith("\n") else "")
        if t != s:
            wr(p, t)
            n += 1
    router = os.path.join(ROOT, "user-level-hooks", "dream_router.py")
    s = rd(router)
    t = re.sub(r'(?m)^VERSION = "[0-9.]+"', 'VERSION = "%s"' % new, s)
    if t != s:
        wr(router, t)
        n += 1
    if release:
        wr(next_version.RELEASE_FILE, release + "\n")
    log = os.path.join(ROOT, "CHANGELOG.md")
    c = rd(log)
    if not re.search(r"^## v" + re.escape(new) + r"\b", c, re.M):
        if not title:
            print("CHANGELOG.md has no entry for v%s: add it by hand" % new)
        else:
            c = c.replace("# Changelog\n\n", "# Changelog\n\n## v%s — %s\n\n- [other] **Notes to write.** Replace this line.\n\n" % (new, title), 1)
            wr(log, c)
    print("version %s -> %s in %d file(s)" % (old, new, n))
    # build_skills_catalog.py last: the replace above also rewrote "v<old version>" inside the skills catalog embedded in the Skills page (a skill released in the old version moved with it)
    for tool in ("build_manual.py", "build_kit_wiki.py", "build_kit_stats.py", "build_whats_new.py", "build_skills_catalog.py"):
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", tool)], cwd=ROOT, stdout=subprocess.DEVNULL)
    import new_recipes
    new_recipes.build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
