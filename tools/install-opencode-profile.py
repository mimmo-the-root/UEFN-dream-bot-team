#!/usr/bin/env python3
"""install-opencode-profile.py - install the kit into the user's OpenCode profile.

Target profile (default): ~/.config/opencode  (override: UEFN_HOME or OPENCODE_HOME)

What it does (safe to run again; never deletes learned skills):
  1. Copies project-template/ to <profile>/kit-template/
  2. Copies user-level-agents/*.md to <profile>/agents/
  3. Copies user-level-commands/*.md to <profile>/commands/
  4. Copies user-level-skills/ to <profile>/skills/ (preserving local/ and pack/)
  5. Installs AGENTS.md (base rules 1-15) from user-level-memory/ + kit-rules/
  6. Copies profile hooks and helper tools
  7. Installs the project plugin under <profile>/plugins/dream-team and a small
     global plugin under <profile>/plugins/uefn-dream-team-global
  8. Merges <profile>/opencode.json: default DeepSeek model, MCP server, global plugin

Stdlib only. Prints one line per step.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def profile_dir():
    return (os.environ.get("UEFN_HOME") or os.environ.get("OPENCODE_HOME")
            or os.path.join(os.path.expanduser("~"), ".config", "opencode"))


def copytree(src, dst, skip=()):
    if not os.path.isdir(src):
        return 0
    count = 0
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in skip and d != "__pycache__"]
        rel = os.path.relpath(base, src)
        target = dst if rel == os.curdir else os.path.join(dst, rel)
        os.makedirs(target, exist_ok=True)
        for fn in files:
            if fn.endswith((".pyc", ".pyo")):
                continue
            s, d = os.path.join(base, fn), os.path.join(target, fn)
            if os.path.isfile(d):
                try:
                    if os.path.getsize(s) == os.path.getsize(d) and open(s, "rb").read() == open(d, "rb").read():
                        continue
                except OSError:
                    pass
            shutil.copy2(s, d)
            count += 1
    return count


def copy_flat_files(src, dst, exts=(".py", ".md")):
    if not os.path.isdir(src):
        return 0
    os.makedirs(dst, exist_ok=True)
    n = 0
    for fn in sorted(os.listdir(src)):
        if not fn.endswith(exts):
            continue
        s, d = os.path.join(src, fn), os.path.join(dst, fn)
        try:
            if os.path.isfile(d) and open(s, "rb").read() == open(d, "rb").read():
                continue
        except OSError:
            pass
        shutil.copy2(s, d)
        n += 1
    return n


def run_py(rel, *args):
    script = os.path.join(ROOT, rel)
    if not os.path.isfile(script):
        return False
    r = subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        if r.stderr:
            print("  warning:", r.stderr.strip().splitlines()[-1][:200])
        return False
    return True


GLOBAL_PLUGIN_TS = r'''import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { homedir } from "node:os"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const HERE = dirname(fileURLToPath(import.meta.url))
const BRIDGE = join(HERE, "bridge.py")
const PY = process.env.UEFN_PYTHON || (process.platform === "win32" ? "python" : "python3")

function profileDir() {
  return process.env.UEFN_HOME || join(homedir(), ".config", "opencode")
}

function runBridge(event, payload, timeoutMs = 30000) {
  return new Promise((resolvePromise) => {
    if (!existsSync(BRIDGE)) return resolvePromise({})
    const project = String(payload.projectDir || process.env.CLAUDE_PROJECT_DIR || process.cwd())
    const env = {
      ...process.env,
      CLAUDE_PROJECT_DIR: project,
      UEFN_PROJECT_DIR: project,
      UEFN_HOME: profileDir(),
      UEFN_WORKER: process.env.UEFN_WORKER || "opencode",
      UEFN_KIT_OPENCODE: "1",
      PYTHONIOENCODING: "utf-8",
    }
    const child = spawn(PY, [BRIDGE, event], { cwd: project, env, stdio: ["pipe", "pipe", "pipe"] })
    let out = ""
    const timer = setTimeout(() => { try { child.kill() } catch {} ; resolvePromise({}) }, timeoutMs)
    child.stdout.on("data", (d) => (out += d.toString()))
    child.on("error", () => { clearTimeout(timer); resolvePromise({}) })
    child.on("close", () => {
      clearTimeout(timer)
      const lines = out.trim().split(/\r?\n/).filter(Boolean)
      try { resolvePromise(lines.length ? JSON.parse(lines[lines.length - 1]) : {}) } catch { resolvePromise({}) }
    })
    try { child.stdin.write(JSON.stringify(payload)); child.stdin.end() } catch { clearTimeout(timer); resolvePromise({}) }
  })
}

export default Plugin.define({
  id: "uefn-dream-team-global",
  async setup(ctx) {
    const projectDir = String(ctx.location.directory)
    const base = { global: true, projectDir, profileDir: profileDir() }
    const started = new Set()
    await ctx.session.hook("context", async (event) => {
      const sid = String(event.sessionID || "default")
      if (started.has(sid)) return
      started.add(sid)
      const res = await runBridge("global.session.start", { ...base, sessionID: sid }, 45000)
      for (const text of res.context || []) if (text) event.system.push({ type: "text", text })
    })
    await ctx.tool.hook("execute.before", async (event) => {
      await runBridge("global.tool.before", { ...base, tool: event.tool, input: event.input || {} }, 10000)
    })
    await ctx.tool.hook("execute.after", async (event) => {
      const status = event.status === "completed" ? "completed" : "error"
      const errText = status === "error" && "error" in event && event.error
        ? String((event.error as { message?: string }).message || event.error) : ""
      await runBridge("global.tool.after", { ...base, tool: event.tool, input: event.input || {}, status, error: errText }, 10000)
    })
    await ctx.session.hook("retry", async () => {})
    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          const type = String((event as { type?: string }).type || "")
          const props = (event as { properties?: Record<string, unknown> }).properties || {}
          const info = (props.info || props.session || props) as Record<string, unknown>
          const sid = String(info.id || props.sessionID || "")
          const parent = String(info.parentID || "")
          if (type.startsWith("session.") && (type.includes("idle") || type.includes("stopped") || type.includes("completed"))) {
            await runBridge(parent ? "global.subagent.stop" : "global.session.stop", { ...base, sessionID: sid }, 10000)
          }
        }
      } catch {}
    })()
    return () => controller.abort()
  },
})
'''


def merge_global_config(profile):
    path = os.path.join(profile, "opencode.json")
    data = {}
    if os.path.isfile(path):
        try:
            raw = open(path, encoding="utf-8-sig").read()
            data = json.loads(raw) if raw.strip() else {}
            if not isinstance(data, dict):
                data = {}
        except ValueError:
            print("  opencode.json exists but is not plain JSON: left untouched (add the entries manually)")
            return False
    data.setdefault("$schema", "https://opencode.ai/config.json")
    data.setdefault("model", "deepseek/deepseek-chat")
    plugins = data.setdefault("plugins", [])
    if not isinstance(plugins, list):
        plugins = data["plugins"] = []
    plugin_path = os.path.join(profile, "plugins", "uefn-dream-team-global").replace("\\", "/")
    if plugin_path not in plugins and not any(isinstance(x, dict) and x.get("package") == plugin_path for x in plugins):
        plugins.append(plugin_path)
    mcp = data.setdefault("mcp", {})
    servers = mcp.setdefault("servers", {}) if isinstance(mcp, dict) else None
    if isinstance(servers, dict) and "unreal-mcp" not in servers:
        servers["unreal-mcp"] = {"type": "remote", "url": "http://127.0.0.1:8000/mcp", "codemode": False}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return True


def install():
    profile = profile_dir()
    os.makedirs(profile, exist_ok=True)
    print("Profile: %s" % profile)

    # 1. template
    tpl = os.path.join(profile, "kit-template")
    n = copytree(os.path.join(ROOT, "project-template"), tpl, skip=("logs",))
    print("  kit template: %d file(s) copied/updated" % n)

    # 2. agents / commands
    n = copy_flat_files(os.path.join(ROOT, "user-level-agents"), os.path.join(profile, "agents"))
    print("  agents: %d file(s) copied/updated" % n)
    n = copy_flat_files(os.path.join(ROOT, "user-level-commands"), os.path.join(profile, "commands"))
    print("  commands: %d file(s) copied/updated" % n)

    # 3. skills (learned local/pack folders preserved)
    if run_py("tools/copy-profile-skills.py", os.path.join(ROOT, "user-level-skills"), profile):
        print("  skills copied (local/pack preserved)")
    else:
        print("  skills copy failed")
    if os.path.isfile(os.path.join(ROOT, "publish.ps1")):
        os.makedirs(os.path.join(profile, "skills"), exist_ok=True)
        with open(os.path.join(profile, "skills", "maintainer.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write('{"maintainer": true}\n')

    # 4. base rules
    mem = os.path.join(ROOT, "user-level-memory")
    agents_md = os.path.join(profile, "AGENTS.md")
    if run_py("tools/install-lean-profile.py", mem, profile):
        print("  AGENTS.md base rules installed")
    if run_py("tools/install-rule14.py", os.path.join(mem, "section-14-kit-self-update.md"), agents_md):
        print("  rule 14 installed")
    if run_py("tools/install-rule15.py", os.path.join(mem, "section-15-second-brain-session.md"), agents_md):
        print("  rule 15 installed")

    # 5. hooks + tools
    hooks_dir = os.path.join(profile, "hooks")
    n = copy_flat_files(os.path.join(ROOT, "user-level-hooks"), hooks_dir, exts=(".py",))
    for fn in ("brain_brief.py", "brain_upkeep.py", "short_cache.py", "brain_hot.py", "pipeline_guardian.py",
               "mcp_work_log.py", "mcp_names.py", "kit_config.py"):
        src = os.path.join(ROOT, "project-template", "Claude", "hooks", fn)
        if not os.path.isfile(src):
            src = os.path.join(ROOT, "tools", fn)
        if os.path.isfile(src):
            os.makedirs(hooks_dir, exist_ok=True)
            shutil.copy2(src, os.path.join(hooks_dir, fn))
            n += 1
    print("  profile hooks: %d file(s)" % n)
    tools_dir = os.path.join(profile, "tools")
    os.makedirs(tools_dir, exist_ok=True)
    nt = 0
    for fn in ("kit_config.py", "orchestrate.py", "watchdog.py", "pm_routine.py", "dc_auto.py", "lab_permissions.py",
               "auditor.py", "dc_rows.py", "plan_json.py", "pm_queue.py", "brain_hot.py", "progress_beat.py",
               "opencode_telemetry.py", "install-opencode-profile.py"):
        src = os.path.join(ROOT, "tools", fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(tools_dir, fn))
            nt += 1
    print("  profile tools: %d file(s)" % nt)

    # 6. project plugin + global plugin
    plugin_src = os.path.join(ROOT, "project-template", ".opencode", "plugins", "dream-team")
    plugin_dst = os.path.join(profile, "plugins", "dream-team")
    copytree(plugin_src, plugin_dst)
    gdir = os.path.join(profile, "plugins", "uefn-dream-team-global")
    os.makedirs(gdir, exist_ok=True)
    with open(os.path.join(gdir, "index.ts"), "w", encoding="utf-8", newline="\n") as f:
        f.write(GLOBAL_PLUGIN_TS)
    shutil.copy2(os.path.join(plugin_src, "bridge.py"), os.path.join(gdir, "bridge.py"))
    print("  plugins: dream-team + uefn-dream-team-global installed")

    # 7. global config merge
    if merge_global_config(profile):
        print("  opencode.json merged (DeepSeek default, unreal-mcp, global plugin)")
    print("Done. Start OpenCode in a UEFN project's Content folder (or copy project-template/ into it first).")


if __name__ == "__main__":
    install()
