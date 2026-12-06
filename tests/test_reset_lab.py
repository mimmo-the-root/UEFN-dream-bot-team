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


def preflight(projects, z):
    return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(RESET),
                           "-Projects", str(projects), "-LabName", "FakeLab", "-Zip", str(z), "-PreflightOnly"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    projects = root / "Projects"
    lab = projects / "FakeLab"
    lab.mkdir(parents=True)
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

sys.exit(0 if ok else 1)
