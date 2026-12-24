"""tools/copy-profile-skills.py - skill-copy step of update-my-profile.cmd (T-142).

Cross-platform replacement for:
    robocopy "<kit>\\user-level-skills" "<profile>\\.claude\\skills" /E /XD local pack

Usage: python tools/copy-profile-skills.py <kit user-level-skills> <profile .claude folder>

Learned folders named local or pack are never copied. A second run leaves identical files
untouched, so it does not change the profile. Prints one line: skills copied: N
"""
import os
import shutil
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

SKIP = {"local", "pack"}


def identical(source, target):
    if os.path.getsize(source) != os.path.getsize(target):
        return False
    with open(source, "rb") as a, open(target, "rb") as b:
        return a.read() == b.read()


def copy_skills(src, profile):
    if not os.path.isdir(src):
        raise SystemExit("source skills folder not found: %s" % src)
    dst = os.path.join(profile, "skills")
    os.makedirs(dst, exist_ok=True)
    for folder, dirs, files in os.walk(src):
        dirs[:] = sorted(name for name in dirs if name not in SKIP)
        rel = os.path.relpath(folder, src)
        target = dst if rel == os.curdir else os.path.join(dst, rel)
        os.makedirs(target, exist_ok=True)
        for name in sorted(files):
            source_file = os.path.join(folder, name)
            target_file = os.path.join(target, name)
            if os.path.isfile(target_file) and identical(source_file, target_file):
                continue
            shutil.copy2(source_file, target_file)
    return sum(1 for folder, _, files in os.walk(dst) if "SKILL.md" in files)


def main(argv):
    if len(argv) != 3:
        print(_msg("copy-profile-skills.usage_copy_profile_skills_py"))
        return 2
    print(_msg("copy-profile-skills.skills_copied") % copy_skills(argv[1], argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
