# OpenCode integration

The kit runs on **OpenCode + DeepSeek**. The old Claude Code setup and the Dream Router
(free/mixed/paid model routing) were removed. The project data folder `Claude/` and the
`CLAUDE_PROJECT_DIR` environment variable keep their names for compatibility; they are
just internal names now, not a dependency on Claude Code.

## Layout

| What | Where |
|---|---|
| Project configuration | `<project>/opencode.json` (permissions, DeepSeek default model, `mcp.servers.unreal-mcp`) |
| Project instructions | `<project>/AGENTS.md` (was `CLAUDE.md`) |
| Project commands | `<project>/.opencode/commands/` |
| Automation plugin | `<project>/.opencode/plugins/dream-team/` (`index.ts` + `bridge.py`) |
| Global profile | `~/.config/opencode/` (agents, commands, skills, `AGENTS.md`, plugins, `kit-template`, `kit-rules`, `hooks`, `tools`) |
| Global plugin | `<profile>/plugins/uefn-dream-team-global/` (registered in global `opencode.json`) |

Install the global profile with `update-my-profile.cmd` or
`python tools/install-opencode-profile.py` (override `UEFN_HOME` for a custom profile path).

## DeepSeek

OpenCode has a built-in DeepSeek provider. Set `DEEPSEEK_API_KEY` in the environment, or
run `/connect` inside OpenCode and choose DeepSeek. The project template defaults to
`deepseek/deepseek-chat` (supports tool calling). Run `opencode models deepseek` to see the
models available to your account; change `model` in `opencode.json` or an agent's `model:`
line to use another one. The legacy model strengths are mapped in `data/model-map.json`.

## How the existing Python hooks are reused

`project-template/.opencode/plugins/dream-team/index.ts` is an OpenCode V2 plugin
(`Plugin.define` / `setup(ctx)`). It registers:

- `ctx.session.hook("context")` for the first request of a session → SessionStart scripts
  (`kit_sync`, `session-start-reminder`, `brain_brief start`, `short_cache`);
- `ctx.session.hook("prompt")` → `brain_brief turn`, `island_code_capture`;
- `ctx.permission.hook("evaluate")` → PreToolUse allow/ask/deny (read-only UEFN MCP tools);
- `ctx.tool.hook("execute.before")` → PreToolUse guards (`read_guard`, `mcp_heavy_guard`,
  `editor_lock`, `task_progress_auto`, console sub-agent logging, skill consult);
- `ctx.tool.hook("execute.after")` → PostToolUse / PostToolUseFailure scripts (`docs_lint`,
  `plan_check --post-edit`, `brain_brief after-edit`, `skill_read_log`, `mcp_work_log`,
  `mcp_reconnect`, `repeat_guard`, `after-playtest`, `cod_activity`, OpenCode token snapshot);
- `ctx.session.hook("retry")` and event subscription for session/subagent lifecycle
  (SubagentStop, Stop, SessionEnd);
- `ctx.shell.hook("create.before")` to inject `CLAUDE_PROJECT_DIR`, `UEFN_PROJECT_DIR`,
  `UEFN_HOME`, `UEFN_LAB`, `UEFN_WORKER=opencode` into shell commands.

`bridge.py` translates OpenCode tool names and input keys to the Claude-shaped payloads the
Python scripts already read (`read`→`Read`, `write`→`Write`, `edit`→`Edit`, `patch`→`MultiEdit`,
`shell`→`Bash`, `subagent`→`Task`, `question`→`AskUserQuestion`, `unreal-mcp_<tool>`→
`mcp__unreal-mcp__<tool>`, `path`→`file_path`, `oldString`→`old_string`, ...). The project
`opencode.json` sets `"codemode": false` on the UEFN MCP server so each MCP call reaches the
guards as a direct `unreal-mcp_<tool>` tool.

The global plugin (`uefn-dream-team-global`) runs profile-level scripts (`kit-sync-global.py`,
`fab_lab.py`) for every project, including new projects without the kit and Fab products.

Standalone bridge test:
`python <project>/.opencode/plugins/dream-team/bridge.py tool.before < payload.json`.

## Worker / relay

- `tools/watchdog.py` starts packages with `opencode run --auto ...` (`--run-cmd` / `--oc-cmd`).
- `Claude/hooks/pieces.py` runs pieces with `opencode run --auto [--model ...]`.
- `after-playtest.ps1` / `.sh` call `opencode run --auto --agent <qa-regression|planner-docs|skill-reflector>`.
- `tools/opencode_telemetry.py` reads OpenCode's SQLite database (`opencode.db`) for provider,
  model and token counters; `opencode_telemetry.py watch` writes worker heartbeats.
- The Claude terminal-injection scripts (`limit_resume.py`, `limit-resume.ps1`, `busy-resume.ps1`,
  `limit-wake.ps1`, `cod.cmd`) were removed.

## Removed with the Dream Router

`user-level-hooks/dream_router.py`, `cod.cmd`, `dream-router.cmd`, `bandit_routing.py`,
`shadow_sampling.py`, `router_errors.py`, `model_history.py`, the router/free-model/budget
tools (`tools/model_route.py`, `router_select.py`, `mode_cost.py`, `budget_*.py`, `provider_*.py`,
`model_*.py`, `free_tokens.py`, ...), the Models page and `/models` server endpoint, and the
free-models manual chapter were deleted. `/models` now returns HTTP 410.
