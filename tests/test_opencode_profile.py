"""OpenCode profile installer: native ~/.config/opencode layout, DeepSeek default, MCP, plugins, base rules."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
home = tempfile.mkdtemp(prefix="oc-profile-")
try:
    env = dict(os.environ, UEFN_HOME=home, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "install-opencode-profile.py")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=180)
    assert r.returncode == 0, r.stdout + r.stderr
    for rel in ("AGENTS.md", "agents/coder.md", "commands/spec.md", "skills/genre/materials/SKILL.md",
                "plugins/dream-team/index.ts", "plugins/dream-team/bridge.py",
                "plugins/uefn-dream-team-global/index.ts", "plugins/uefn-dream-team-global/bridge.py",
                "kit-template/AGENTS.md", "kit-template/opencode.json", "kit-template/.opencode/commands/kit-update.md",
                "kit-template/.opencode/plugins/dream-team/index.ts",
                "opencode.json", "hooks/kit_install.py", "hooks/pipeline_guardian.py", "tools/watchdog.py"):
        assert os.path.exists(os.path.join(home, rel)), "missing " + rel
    cfg = json.load(open(os.path.join(home, "opencode.json"), encoding="utf-8"))
    assert cfg["model"] == "deepseek/deepseek-chat", cfg
    assert cfg["mcp"]["servers"]["unreal-mcp"]["url"] == "http://127.0.0.1:8000/mcp", cfg
    assert any("uefn-dream-team-global" in str(x) for x in cfg["plugins"]), cfg
    ag = open(os.path.join(home, "AGENTS.md"), encoding="utf-8").read()
    assert "base-rules" in ag and "second-brain-session" in ag and "kit-self-update" in ag
    coder = open(os.path.join(home, "agents", "coder.md"), encoding="utf-8").read()
    assert "mode: subagent" in coder and "model: deepseek/deepseek-chat" in coder and "memory:" not in coder
    # merge keeps existing user settings, second run is safe
    cfg["theme"] = "my-theme"
    json.dump(cfg, open(os.path.join(home, "opencode.json"), "w", encoding="utf-8"), indent=2)
    r2 = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "install-opencode-profile.py")],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=180)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    cfg2 = json.load(open(os.path.join(home, "opencode.json"), encoding="utf-8"))
    assert cfg2.get("theme") == "my-theme" and cfg2["plugins"].count(cfg2["plugins"][0]) == 1
    print("ok opencode profile")
finally:
    shutil.rmtree(home, ignore_errors=True)
