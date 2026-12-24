"""Kit version 1.RELEASE.TASK: tools/next_version.py computes it from the roadmap release of the task, and
tools/bump_version.py takes the number from it (a typed number is refused without --exact)."""
import os, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import next_version as nv

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


check("same release raises the last number", nv.next_version("1.125.0", "P0-R32", "P0-R32") == ("1.125.1", "P0-R32"))
check("new release raises the middle and resets the last", nv.next_version("1.124.162", "P0-R31", "P0-R32") == ("1.125.0", "P0-R32"))
check("releases compare as numbers", nv.next_version("1.125.3", "P0-R9", "P0-R10") == ("1.126.0", "P0-R10"))
check("a new phase is a new release", nv.next_version("1.125.3", "P0-R32", "P1-R1") == ("1.126.0", "P1-R1"))
check("an older release counts in the current one", nv.next_version("1.125.3", "P0-R32", "P0-R31") == ("1.125.4", "P0-R32"))
check("Later counts in the current release", nv.next_version("1.125.3", "P0-R32", "Later") == ("1.125.4", "P0-R32"))
check("a bad version is refused", refused(lambda: nv.next_version("1.125", "P0-R32", "P0-R32")))
check("a bad release is refused", refused(lambda: nv.next_version("1.125.0", "P0-R32", "R33")))

with tempfile.TemporaryDirectory() as d:
    rm = os.path.join(d, "ROADMAP.md")
    with open(rm, "w", encoding="utf-8") as f:
        f.write("| ID | Title | Status | Acceptance | Priority | Release | Type | Source |\n"
                "| T-001 | a | To do | replaces P0-R9 things | P0 | P0-R33 | feature | planner |\n"
                "| T-002 | b | To do | x | P0 | - | feature | planner |\n")
    check("the release is read from the task row", nv.task_release("T-001", rm) == "P0-R33")
    check("a row without a release is refused", refused(lambda: nv.task_release("T-002", rm)))
    check("an unknown task is refused", refused(lambda: nv.task_release("T-999", rm)))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "next_version.py"), "--task", "T-001", "--roadmap", rm],
                       capture_output=True, text=True)
    cur = open(nv.VERSION_FILE, encoding="utf-8").read().strip()
    rel = open(nv.RELEASE_FILE, encoding="utf-8").read().strip()
    check("the command prints the next version", r.returncode == 0 and r.stdout.strip() == nv.next_version(cur, rel, "P0-R33")[0])

check("kit-release.txt names a release", bool(nv.RELEASE.match(open(nv.RELEASE_FILE, encoding="utf-8").read().strip())))
r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "bump_version.py"), "9.9.9"], capture_output=True, text=True)
check("bump_version refuses a typed number without --exact", r.returncode == 2 and "--task" in r.stdout)
for p in (("project-template", "Claude", "relay", "RELAY-README.md"), ("user-level-skills", "docs-librarian", "SKILL.md"), ("tools", "watchdog.py")):
    check("the rule is written in %s" % "/".join(p), "bump_version.py --task" in open(os.path.join(ROOT, *p), encoding="utf-8").read())

print("ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
