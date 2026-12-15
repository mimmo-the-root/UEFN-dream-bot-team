#!/usr/bin/env python3
"""migrate-project-to-opencode.py - one-time migration of a Claude Code kit project to OpenCode + DeepSeek.

Usage: python tools/migrate-project-to-opencode.py [PROJECT_CONTENT_DIR]

What it does (never touches Claude/docs/ or Claude/logs/ data except making a backup):
  - CLAUDE.md -> AGENTS.md (with ~/.claude paths, .claude/commands and model-free wording updated)
  - .claude/commands/*.md -> .opencode/commands/*.md
  - .claude/settings.json -> backed up under Claude/logs/kit-backup/migration-<ts>/
  - copies opencode.json (only if missing) and .opencode/plugins/dream-team from project-template/
  - removes the empty .claude folder

Run from the kit checkout (or pass the project Content folder). Safe to run again.
"""
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "project-template")


def convert_text(text):
    reps = [
        ("~/.claude/skills", "~/.config/opencode/skills"),
        ("~/.claude/agents", "~/.config/opencode/agents"),
        ("~/.claude/commands", "~/.config/opencode/commands"),
        ("~/.claude/hooks", "~/.config/opencode/hooks"),
        ("~/.claude/kit-template", "~/.config/opencode/kit-template"),
        ("~/.claude/kit-rules", "~/.config/opencode/kit-rules"),
        ("~/.claude/CLAUDE.md", "~/.config/opencode/AGENTS.md"),
        ("~/.claude", "~/.config/opencode"),
        (".claude/commands/", ".opencode/commands/"),
        (".claude/settings.json", "opencode.json"),
        ("CLAUDE.md", "AGENTS.md"),
        ("Claude Code", "OpenCode"),
        ("AskUserQuestion", "question tool"),
    ]
    for a, b in reps:
        text = text.replace(a, b)
    return text


def migrate(project, tpl=TPL):
    project = os.path.abspath(project)
    report = []
    legacy_md = os.path.join(project, "CLAUDE.md")
    agents_md = os.path.join(project, "AGENTS.md")
    if os.path.isfile(legacy_md) and not os.path.isfile(agents_md):
        text = convert_text(open(legacy_md, encoding="utf-8").read())
        with open(agents_md, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.remove(legacy_md)
        report.append("CLAUDE.md -> AGENTS.md")
    elif os.path.isfile(agents_md):
        text = convert_text(open(agents_md, encoding="utf-8").read())
        with open(agents_md, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    cmd_src = os.path.join(project, ".claude", "commands")
    cmd_dst = os.path.join(project, ".opencode", "commands")
    if os.path.isdir(cmd_src):
        os.makedirs(cmd_dst, exist_ok=True)
        moved = 0
        for fn in sorted(os.listdir(cmd_src)):
            s, d = os.path.join(cmd_src, fn), os.path.join(cmd_dst, fn)
            if os.path.isfile(s) and not os.path.exists(d):
                text = convert_text(open(s, encoding="utf-8").read())
                with open(d, "w", encoding="utf-8", newline="") as f:
                    f.write(text)
                moved += 1
            if os.path.isfile(s):
                os.remove(s)
        if moved:
            report.append(".claude/commands -> .opencode/commands (%d file(s))" % moved)

    settings = os.path.join(project, ".claude", "settings.json")
    if os.path.isfile(settings):
        backup = os.path.join(project, "Claude", "logs", "kit-backup", "migration-" + time.strftime("%Y%m%d-%H%M%S"))
        os.makedirs(backup, exist_ok=True)
        shutil.copy2(settings, os.path.join(backup, "settings.json"))
        os.remove(settings)
        report.append(".claude/settings.json backed up and removed (hooks now live in .opencode/plugins/dream-team)")
    legacy_dir = os.path.join(project, ".claude")
    if os.path.isdir(legacy_dir):
        try:
            os.rmdir(legacy_dir)  # only when empty
            report.append("removed empty .claude folder")
        except OSError:
            pass

    plugin_src = os.path.join(tpl, ".opencode", "plugins", "dream-team")
    plugin_dst = os.path.join(project, ".opencode", "plugins", "dream-team")
    if os.path.isdir(plugin_src):
        os.makedirs(plugin_dst, exist_ok=True)
        n = 0
        for base, dirs, files in os.walk(plugin_src):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            rel = os.path.relpath(base, plugin_src)
            target = plugin_dst if rel == os.curdir else os.path.join(plugin_dst, rel)
            os.makedirs(target, exist_ok=True)
            for fn in files:
                shutil.copy2(os.path.join(base, fn), os.path.join(target, fn))
                n += 1
        report.append(".opencode/plugins/dream-team installed (%d file(s))" % n)

    cfg = os.path.join(project, "opencode.json")
    if not os.path.exists(cfg) and os.path.isfile(os.path.join(tpl, "opencode.json")):
        shutil.copy2(os.path.join(tpl, "opencode.json"), cfg)
        report.append("opencode.json created from project-template")

    # convert remaining kit-managed command paths/references in the project's kit hook config files
    plan = os.path.join(project, "Claude", "config", "kit-settings.json")
    if os.path.isfile(plan):
        try:
            t = convert_text(open(plan, encoding="utf-8").read())
            open(plan, "w", encoding="utf-8", newline="").write(t)
        except OSError:
            pass
    return report


def main(argv):
    project = argv[1] if len(argv) > 1 else os.getcwd()
    if not os.path.isdir(project):
        print("not a folder: " + project)
        return 2
    report = migrate(project)
    if not report:
        print("Nothing to migrate (already OpenCode layout?)")
    else:
        for line in report:
            print("  " + line)
        print("Migration done. Start `opencode` inside %s." % project)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
