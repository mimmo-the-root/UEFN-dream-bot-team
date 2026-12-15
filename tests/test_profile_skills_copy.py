"""Profile skill copy (T-142): the skill-copy step of update-my-profile.cmd copies every kit skill
into <profile>/.claude/skills, skips learned local/ and pack/ folders, and is safe to run twice.

Run: python tests/test_profile_skills_copy.py
     python -m pytest tests/test_profile_skills_copy.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KIT_SKILLS = os.path.join(REPO, "user-level-skills")
HELPER = os.path.join(REPO, "tools", "copy-profile-skills.py")
COMMAND = os.path.join(REPO, "tools", "install-opencode-profile.py")
SKIP = {"local", "pack"}


def skill_files(root):
    """SKILL.md paths under root, excluding learned local/ and pack/ folders."""
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in SKIP]
        if "SKILL.md" in files:
            found.append(os.path.relpath(os.path.join(folder, "SKILL.md"), root).replace("\\", "/"))
    return sorted(found)


def snapshot(root):
    state = {}
    for folder, dirs, files in os.walk(root):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(folder, name)
            stat = os.stat(path)
            with open(path, "rb") as handle:
                state[os.path.relpath(path, root).replace("\\", "/")] = (stat.st_size, stat.st_mtime_ns, handle.read())
    return state


def copy(src, profile):
    result = subprocess.run([sys.executable, HELPER, src, os.path.join(profile, ".config", "opencode")],
                            capture_output=True, text=True)
    assert result.returncode == 0, "skill-copy step failed: %s" % (result.stdout + result.stderr)
    return result.stdout.strip()


def test_command_uses_the_tested_skill_copy_step():
    with open(COMMAND, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    assert "copy-profile-skills.py" in text, "the profile installer does not call the tested skill-copy step"
    assert "/XD local pack" not in text, "the old robocopy skill-copy step is still present"


def test_every_kit_skill_copied_local_and_pack_skipped_second_run_unchanged():
    expected = skill_files(KIT_SKILLS)
    assert expected, "no kit skills found"
    with tempfile.TemporaryDirectory(prefix="profile-skills-copy-") as tmp:
        src = os.path.join(tmp, "user-level-skills")
        shutil.copytree(KIT_SKILLS, src)
        for skip_name in sorted(SKIP):
            probe = os.path.join(src, "animation", skip_name, "probe-skill")
            os.makedirs(probe)
            with open(os.path.join(probe, "SKILL.md"), "w", encoding="utf-8", newline="\n") as handle:
                handle.write("---\nname: probe-skill\ndescription: A learned skill that must never reach the profile.\n---\n")

        profile = os.path.join(tmp, "profile")
        os.makedirs(profile)
        first = copy(src, profile)
        match = re.search(r"skills copied: (\d+)", first)
        assert match, "skill-copy step did not print the count: %s" % first
        printed = int(match.group(1))
        print("skills copied: %d (kit SKILL.md count: %d)" % (printed, len(expected)))
        assert printed == len(expected), "printed count differs from the kit SKILL.md count"

        dest = os.path.join(profile, ".config", "opencode", "skills")
        assert skill_files(dest) == expected, "the copied skills differ from the kit skills"
        for skip_name in sorted(SKIP):
            assert not os.path.exists(os.path.join(dest, "animation", skip_name)), "%s folder was copied" % skip_name
        assert not os.path.exists(os.path.join(dest, "genre", "roguelike", "pack")), "kit pack folder was copied"

        before = snapshot(dest)
        second = copy(src, profile)
        assert snapshot(dest) == before, "the second run changed the profile"
        assert "skills copied: %d" % len(expected) in second, "second run printed a different count"


def main():
    test_command_uses_the_tested_skill_copy_step()
    test_every_kit_skill_copied_local_and_pack_skipped_second_run_unchanged()
    print("PROFILE SKILL COPY OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
