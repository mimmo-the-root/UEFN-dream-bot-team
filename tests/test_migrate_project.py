"""One-time migration of an old Claude Code project folder to the OpenCode layout."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(ROOT, "tools", "migrate-project-to-opencode.py")
d = tempfile.mkdtemp(prefix="oc-migrate-")
try:
    p = os.path.join(d, "Content")
    os.makedirs(os.path.join(p, ".claude", "commands"))
    os.makedirs(os.path.join(p, "Claude", "docs"))
    open(os.path.join(p, "Claude", "docs", "STATUS.md"), "w", encoding="utf-8").write("keep me\n")
    open(os.path.join(p, "CLAUDE.md"), "w", encoding="utf-8").write("# Game\n\nRules: see ~/.claude/CLAUDE.md and `.claude/commands/learn-map.md`.\n<!-- KIT:BEGIN relay -->\n<!-- KIT:END relay -->\n")
    open(os.path.join(p, ".claude", "commands", "kit-update.md"), "w", encoding="utf-8").write("Run `python Claude/hooks/kit_sync.py`.\n")
    json.dump({"hooks": {"Stop": []}}, open(os.path.join(p, ".claude", "settings.json"), "w", encoding="utf-8"))
    r = subprocess.run([sys.executable, TOOL, p], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not os.path.exists(os.path.join(p, "CLAUDE.md"))
    md = open(os.path.join(p, "AGENTS.md"), encoding="utf-8").read()
    assert "~/.config/opencode/AGENTS.md" in md and ".opencode/commands/learn-map.md" in md and "KIT:BEGIN relay" in md
    assert os.path.isfile(os.path.join(p, ".opencode", "commands", "kit-update.md"))
    assert not os.path.exists(os.path.join(p, ".claude", "settings.json"))
    assert os.path.isfile(os.path.join(p, ".opencode", "plugins", "dream-team", "index.ts"))
    assert os.path.isfile(os.path.join(p, ".opencode", "plugins", "dream-team", "bridge.py"))
    cfg = json.load(open(os.path.join(p, "opencode.json"), encoding="utf-8"))
    assert cfg["mcp"]["servers"]["unreal-mcp"]["type"] == "remote"
    assert open(os.path.join(p, "Claude", "docs", "STATUS.md"), encoding="utf-8").read() == "keep me\n"
    backups = os.listdir(os.path.join(p, "Claude", "logs", "kit-backup"))
    assert any(os.path.isfile(os.path.join(p, "Claude", "logs", "kit-backup", b, "settings.json")) for b in backups)
    # safe to run again
    r2 = subprocess.run([sys.executable, TOOL, p], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r2.returncode == 0
    print("ok migrate project")
finally:
    shutil.rmtree(d, ignore_errors=True)
