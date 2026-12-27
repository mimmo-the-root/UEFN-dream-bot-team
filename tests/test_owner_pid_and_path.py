#!/usr/bin/env python3
"""T-841: two bugs that switched the automatic pipeline off by itself. (1) ensure-pipeline.ps1 must match the project path with
either slash (C:/x vs C:\\x), else it thinks no guardian is alive and writes STOP. (2) relay_claim.py must not register its own
short-lived pid as lease owner: the owner is the long-lived session (first ancestor that is not a shell/python), or 0 = unknown."""
import os
import re
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import relay_lease as rl  # noqa: E402
import relay_claim as rc  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


# 1. the path pattern of ensure-pipeline.ps1, rebuilt the same way in python
src = open(os.path.join(HOOKS, "ensure-pipeline.ps1"), encoding="utf-8").read()
check("hook builds a slash-agnostic path pattern", "-split '[\\\\/]+'" in src and "-join '[\\\\/]+'" in src)


def pattern(project_dir):
    parts = re.split(r"[\\/]+", project_dir.rstrip("\\/"))
    return "[\\\\/]+".join(re.escape(p) for p in parts)


cmd = r'python.exe C:\tools\pipeline_guardian.py supervise --project C:\UEFNProjects\root_example_a\Content'
for pd in ("C:/UEFNProjects/root_example_a/Content", "C:\\UEFNProjects\\root_example_a\\Content", "c:/uefnprojects/root_example_a/content/"):
    check("path %s matches guardian command line" % pd, re.search(pattern(pd), cmd, re.I) is not None)
check("another project does not match", re.search(pattern("C:/UEFNProjects/other/Content"), cmd, re.I) is None)

# 2. owner pid
table = {100: (1, "claude"), 200: (100, "bash"), 300: (200, "python3"), 400: (300, "python")}
check("owner = first non-shell ancestor", rl.session_pid(start=400, table=table) == 100, str(rl.session_pid(start=400, table=table)))
check("unknown chain -> 0", rl.session_pid(start=999, table={}) == 0)
os.environ["UEFN_OWNER_PID"] = "4242"
check("UEFN_OWNER_PID wins", rl.session_pid(start=400, table=table) == 4242)
del os.environ["UEFN_OWNER_PID"]

lab = tempfile.mkdtemp(prefix="t841_")
os.makedirs(os.path.join(lab, "relay", "inbox"))
open(os.path.join(lab, "relay", "inbox", "901-t-901-x.md"), "w").write("id: 901\n")
name, _ = rc.claim(lab, "901")
lease = rl.read_lease(lab, name)
check("claim does not register its own pid", lease.get("pid") != os.getpid(), str(lease.get("pid")))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
