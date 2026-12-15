# Dream Team OpenCode plugin

This plugin connects OpenCode to the UEFN Dream Team Python tooling in
`Claude/hooks/`. It uses the OpenCode V2 plugin API (`Plugin.define` /
`setup(ctx)`) and a small Python bridge (`bridge.py`) so the existing Python
hooks stay the single source of behaviour.

## Hooks translated

| OpenCode hook | Claude Code equivalent | Scripts |
|---|---|---|
| `session.hook("context")` (first request) | SessionStart | `kit_sync`, `session-start-reminder`, `brain_brief start`, `short_cache` |
| `session.hook("prompt")` | UserPromptSubmit | `brain_brief turn`, `island_code_capture` |
| `permission.hook("evaluate")` | PreToolUse allow/ask/deny | `mcp_readonly_allow` |
| `tool.hook("execute.before")` | PreToolUse | `read_guard`, `mcp_heavy_guard`, `editor_lock`, `task_progress_auto`, `agent-console-log`, `skill-consult` |
| `tool.hook("execute.after")` | PostToolUse / PostToolUseFailure | `task_progress_auto`, `mcp_work_log`, `mcp_reconnect`, `repeat_guard`, `docs_lint`, `plan_check`, `brain_brief after-edit`, `skill_read_log`, `after-playtest`, `cod_activity` |
| `session` lifecycle events | SubagentStop / Stop / SessionEnd | `agent-console-*`, `task_gate_auto`, `claim_guard`, `telemetry_run`, `learn-nudge` |
| `session.hook("retry")` | StopFailure | hook kept for custom access/rate-limit policies |

## Tool-name mapping

OpenCode tool IDs are mapped to the names the existing hooks expect:
`read→Read`, `write→Write`, `edit→Edit`, `patch→MultiEdit`, `shell→Bash`,
`subagent→Task`, `question→AskUserQuestion`, and
`unreal-mcp_<tool>→mcp__unreal-mcp__<tool>`.
`read`/`write`/`edit` input keys are mapped (`path→file_path`,
`oldString→old_string`, ...).

## Configuration

Project `opencode.json` configures the MCP server with `codemode: false` so
UEFN tools reach the plugin as direct `unreal-mcp_<tool>` tools and the guards
can see their arguments.

`bridge.py` can be run directly for testing:
`python bridge.py tool.before < payload.json`.
