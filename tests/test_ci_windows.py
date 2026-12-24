#!/usr/bin/env python3
"""T-820: pull requests run the fast tests on Windows, and every gate file has an owner line."""
import glob, os, subprocess, sys

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rd(*parts):
    with open(os.path.join(root, *parts), encoding="utf-8") as f:
        return f.read()


def ok(cond, what):
    if not cond:
        print("FAIL: " + what)
        sys.exit(1)


job = rd(".github", "workflows", "tests.yml").split("  fast-windows:")[-1].split("  release-gate:")[0]
for line in ("if: github.event_name == 'pull_request'", "runs-on: windows-latest", "run: python tests/run_all.py --fast"):
    ok(line in job, "workflow job misses: " + line)

r = subprocess.run([sys.executable, os.path.join(root, "tests", "run_all.py"), "--fast", "--list"],
                   capture_output=True, text=True, timeout=60)
steps = r.stdout.split()
every = {os.path.basename(p) for p in glob.glob(os.path.join(root, "tests", "test_*.py"))}
listed = {l.split("#")[0].split(":")[0].strip() for l in rd("tools", "fast-tests.txt").splitlines()} - {""}
ok(r.returncode == 0, "--list failed: " + r.stderr[-300:])
ok(set(steps) & every == listed & every, "--fast does not run exactly the listed tests")
for name in ("privacy_scan", "validate_skills", "token_budget", "test_t816_done.py"):
    ok(name in steps, "--fast dropped " + name)

owned = [l.split()[0] for l in rd(".github", "CODEOWNERS").splitlines() if l.startswith("/")]
for path in owned:
    ok(glob.glob(os.path.join(root, path.strip("/"))), "CODEOWNERS names nothing: " + path)
for path in ("/publish.ps1", "/tools/release_gate.py", "/tests/acceptance/", "/project-template/Claude/hooks/on-stop.py", "/.github/"):
    ok(path in owned, "no owner line for " + path)
print("ok: Windows fast job and gate file owners")
