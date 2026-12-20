import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESET = ROOT / "reset-lab.ps1"

import shutil
if not shutil.which("powershell"):  # reset-lab.ps1 is the Windows script: the Linux runner has no Windows PowerShell
    print("ok reset_lab (skipped: Windows PowerShell not installed)")
    sys.exit(0)

ok = True


def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond


def make_zip(folder, name, extra_root=False):
    z = folder / name
    with zipfile.ZipFile(z, "w") as fh:
        fh.writestr("FakeLab/FakeLab.uefnproject", "{}")
        fh.writestr("FakeLab/a.txt", "hello")
        if extra_root:
            fh.writestr("stray.txt", "not part of the clean Lab")
    digest = hashlib.sha256(z.read_bytes()).hexdigest().upper()
    return z, digest


def write_manifest(z, digest):
    Path(str(z) + ".sha256").write_text(digest + "\n", encoding="utf-8", newline="\n")


def preflight(projects, z, env=None, with_projects=True, script=RESET):
    args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)]
    if with_projects:
        args += ["-Projects", str(projects)]
    args += ["-LabName", "FakeLab", "-Zip", str(z), "-PreflightOnly"]
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def base_env(**overrides):
    env = dict(os.environ)
    for key in ("DREAM_HOME", "DREAM_PROJECT_DIR", "DREAM_PROJECT", "DREAM_KIT_DIR", "DREAM_DEBUG", "RESOLVER_STATE"):
        env.pop(key, None)
    env.update(overrides)
    return env


def write_registry(home, projects_map):
    home.mkdir(parents=True, exist_ok=True)
    (home / "machine.json").write_text(json.dumps({"kit_dir": str(ROOT), "projects": projects_map}, indent=2),
                                       encoding="utf-8", newline="\n")


def make_stub_kit(folder, projects_map):
    kit = folder / "kit"
    (kit / "tools").mkdir(parents=True)
    shutil.copy2(RESET, kit / "reset-lab.ps1")
    state = folder / "resolver.json"
    state.write_text(json.dumps({"projects": projects_map}), encoding="utf-8", newline="\n")
    (kit / "tools" / "machine_paths.py").write_text(
        "import json, os, sys\n"
        "sys.argv\n"
        "with open(os.environ['RESOLVER_STATE'], encoding='utf-8') as fh:\n"
        "    sys.stdout.write(json.dumps(json.load(fh)))\n",
        encoding="utf-8", newline="\n")
    return kit, state


with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    projects = root / "Projects"
    lab = projects / "FakeLab"
    (lab / "Content" / "Claude" / "hooks").mkdir(parents=True)
    (lab / "FakeLab.uefnproject").write_text("{}", encoding="utf-8")


    good, digest = make_zip(root, "clean-good.zip")
    write_manifest(good, digest)
    r = preflight(projects, good)
    out = r.stdout + r.stderr
    check("clean zip passes the guard", r.returncode == 0 and "restore guard OK" in out and "Preflight only" in out)

    bad_hash, _ = make_zip(root, "clean-bad-hash.zip")
    write_manifest(bad_hash, "0" * 64)
    r = preflight(projects, bad_hash)
    out = r.stdout + r.stderr
    check("hash mismatch refuses the restore", r.returncode != 0 and "hash mismatch" in out)

    bad_count, count_digest = make_zip(root, "clean-bad-count.zip", extra_root=True)
    write_manifest(bad_count, count_digest)
    r = preflight(projects, bad_count)
    out = r.stdout + r.stderr
    check("count mismatch refuses the restore", r.returncode != 0 and "Nothing was mirrored." in out)

    check("no Lab was overwritten", (lab / "FakeLab.uefnproject").read_text(encoding="utf-8") == "{}")

    home = root / "home"
    write_registry(home, {"FakeLab": str(lab)})
    r = preflight(projects, good, env=base_env(DREAM_HOME=str(home)), with_projects=False)
    out = r.stdout + r.stderr
    check("-Projects resolves from machine.json", r.returncode == 0 and "restore guard OK" in out and str(projects) in out)

    debug_env = base_env(DREAM_HOME=str(home), DREAM_DEBUG="1")
    r = preflight(projects, good, env=debug_env, with_projects=False)
    out = r.stdout + r.stderr
    check("debug reports resolver only with DREAM_DEBUG=1", r.returncode == 0 and "[reset-lab] projects path resolved via machine_paths" in out)

    quiet_env = base_env(DREAM_HOME=str(home))
    r = preflight(projects, good, env=quiet_env, with_projects=False)
    out = r.stdout + r.stderr
    check("no debug without DREAM_DEBUG=1", r.returncode == 0 and "[reset-lab]" not in out)

    stub_kit, state = make_stub_kit(root / "stub", {})
    stub_script = stub_kit / "reset-lab.ps1"
    missing_env = base_env(RESOLVER_STATE=str(state))
    r = preflight(projects, good, env=missing_env, with_projects=False, script=stub_script)
    out = r.stdout + r.stderr
    check("missing registration stops without a default", r.returncode != 0 and "no projects path for FakeLab" in out and "restore guard OK" not in out)

    r = preflight(projects, good, env=missing_env, with_projects=True, script=stub_script)
    out = r.stdout + r.stderr
    check("explicit -Projects still works", r.returncode == 0 and "restore guard OK" in out)

    stale = root / "stale" / "FakeLab"
    stub_kit2, state2 = make_stub_kit(root / "stale", {"FakeLab": str(stale)})
    r = preflight(projects, good, env=base_env(RESOLVER_STATE=str(state2)), with_projects=False,
                  script=stub_kit2 / "reset-lab.ps1")
    out = r.stdout + r.stderr
    check("invalid registered path stops without guessing", r.returncode != 0 and "no projects path for FakeLab" in out)

    source = RESET.read_text(encoding="utf-8")
    check("no hardcoded projects default in source", "C:\\UEFN_Progetti" not in source)

    check("no Lab was overwritten by default resolution", (lab / "FakeLab.uefnproject").read_text(encoding="utf-8") == "{}")

sys.exit(0 if ok else 1)
