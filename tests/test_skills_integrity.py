"""Structural integrity checks for every SKILL.md in user-level-skills.

Run: python tests/test_skills_integrity.py
     python -m pytest tests/test_skills_integrity.py
Override the scanned tree with UEFN_SKILLS_INTEGRITY_ROOT and
UEFN_SKILLS_INTEGRITY_REGISTRY (used by the broken-skill proof).
"""
import json
import os
import re
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_ROOT = os.path.join(REPO, "user-level-skills")
DEFAULT_REGISTRY = os.path.join(REPO, "project-template", "Claude", "community", "kit-skills.json")
ROOT = os.environ.get("UEFN_SKILLS_INTEGRITY_ROOT", DEFAULT_ROOT)
REGISTRY = os.environ.get("UEFN_SKILLS_INTEGRITY_REGISTRY", DEFAULT_REGISTRY)
HARD_SKILL = 12000
SKIP = {"local", "pack", "official", "references", "examples", "__pycache__"}


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        k = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if k:
            fm[k.group(1)] = k.group(2).strip()
    return fm


def skill_dirs(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        if "SKILL.md" in files:
            yield d


def check_tree(root=ROOT, registry=REGISTRY):
    errors, names, genre_names = [], [], []
    for d in sorted(skill_dirs(root)):
        rel = os.path.relpath(d, root).replace("\\", "/")
        with open(os.path.join(d, "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        fm = frontmatter(text)
        if fm is None:
            errors.append("%s: SKILL.md has no frontmatter" % rel)
            continue
        folder = os.path.basename(d)
        name = fm.get("name", "")
        if name != folder:
            errors.append("%s: name must equal folder (expected %r, got %r)" % (rel, folder, name))
        names.append(name or folder)
        desc = fm.get("description", "")
        if len(desc) < 20:
            errors.append("%s: description missing or too short" % rel)
        elif len(desc) > 1024:
            errors.append("%s: description over 1024 chars" % rel)
        if "<" in desc or ">" in desc:
            errors.append("%s: description must not contain angle brackets" % rel)
        if len(text) > HARD_SKILL:
            errors.append("%s: SKILL.md is %d chars (cap %d)" % (rel, len(text), HARD_SKILL))
        if rel.startswith("genre/"):
            if fm.get("genre_slug") != folder:
                errors.append("%s: genre_slug must equal folder" % rel)
            genre_names.append(folder)
        for m in re.finditer(r"\]\((?!https?:|#|mailto:)([^)\s#]+)\)", text):
            target = m.group(1)
            if not os.path.exists(os.path.normpath(os.path.join(d, target))):
                errors.append("%s: broken link -> %s" % (rel, target))
        for line in text.splitlines():
            if re.search(r"(?i)\bcreate\b", line):
                continue
            for m in re.finditer(r"(?<![\w/.-])(references/[A-Za-z0-9_./-]+\.md)", line):
                if not os.path.exists(os.path.join(d, m.group(1))):
                    errors.append("%s: missing file %s" % (rel, m.group(1)))
    for name in sorted({n for n in names if names.count(n) > 1}):
        errors.append("duplicate skill name %s" % name)
    with open(registry, encoding="utf-8") as f:
        listed = json.load(f).get("skills") or []
    if len(listed) != len(set(listed)):
        errors.append("kit-skills.json has duplicate names")
    expected, actual = set(genre_names), set(listed)
    for name in sorted(expected - actual):
        errors.append("kit-skills.json is missing genre skill %s" % name)
    for name in sorted(actual - expected):
        errors.append("kit-skills.json lists unknown genre skill %s" % name)
    return errors, len(names), len(genre_names)


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def make_broken_skill(tmp):
    d = os.path.join(tmp, "broken-skill")
    os.makedirs(d, exist_ok=True)
    _write(os.path.join(d, "SKILL.md"),
           "---\nname: wrong-name\ndescription: A deliberately broken skill used by the integrity test.\n---\n\n"
           "See [missing](missing-reference.md) and references/absent.md.\n")
    _write(os.path.join(tmp, "kit-skills.json"), '{"skills": []}\n')
    return d


def test_all_skills_pass_integrity():
    errors, count, genres = check_tree()
    assert not errors, "skill integrity failures:\n" + "\n".join(errors)
    assert count > 0 and genres > 0, "no skills found"


def test_broken_skill_is_reported_by_name():
    with tempfile.TemporaryDirectory(prefix="skill-integrity-") as tmp:
        make_broken_skill(tmp)
        errors, _, _ = check_tree(tmp, os.path.join(tmp, "kit-skills.json"))
        named = [e for e in errors if e.startswith("broken-skill:")]
        assert named, "broken skill was not reported: %s" % errors


def main():
    if len(sys.argv) == 3:
        errors, count, genres = check_tree(sys.argv[1], sys.argv[2])
        print("checked %d skills (%d genre)" % (count, genres))
        for e in errors:
            print("FAIL " + e)
        print("%d integrity error(s)" % len(errors))
        return 1 if errors else 0
    test_all_skills_pass_integrity()
    test_broken_skill_is_reported_by_name()
    print("SKILL INTEGRITY OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
