# WHY-COD-BUSY 2026-11-26 (T-270 / pkg-468)

## Root cause (confirmed)
- `tools/watchdog.py` treated the shared heartbeat files `Claude/logs/agent-console-session.json` and `Claude/logs/agent-console-tokens.json` as Cod liveness on every run. Any session's tool call touches them, including OpenCode, so Cod looked `busy (quiet_min=0-1)` while only OpenCode was working.
- Two smaller causes: activity rows with no `pkg` could be counted as Cod activity or as a classifier block, and an interactive Cod window with no tool call for several minutes still counted as active.

## Fix (branch r1/pkg-468)
- `cod_attributed_rows(...)` keeps only rows with a package that is not owned by another worker, not in the OpenCode registry and not explicitly marked as an OpenCode agent/session.
- Shared heartbeat mtimes are used only when `cod-activity.jsonl` is missing or has no row in the last 24 hours; otherwise liveness comes from Cod-attributed rows plus Cod's own outbox files.
- No-pkg rows are ignored for liveness and blocks. Cod with no attributed tool call for `COD_INTERACTIVE_IDLE_MIN=5` minutes is idle even if its window is open; recent blocks and the slow-package rule still hold.
- The watchdog log line now ends with `reason=<cause>` so every start/no-start decision says why it was made.
- OpenCode wake freshness comes only from `HEARTBEAT-opencode.md`; a heartbeat older than `OC_STALE_HB_MIN=10` minutes with startable packages and no live pid restarts it, even when `--idle-min` is shorter.
- Tests cover: OpenCode-only activity, interactive idle, real Cod activity, two starts in a row, no-pkg activity, decision reasons, and a stale OpenCode heartbeat with a short idle window.

## Real activity log attribution
Snapshot: 2026-11-26 16:04:39, `Content/Claude/logs/cod-activity.jsonl` (2000 lines total, last 200 lines read, 199 valid JSON rows). Rows carry no `agent` or `session` field; source is attributed by package ownership in the relay package headers.

By source:
- OpenCode coder-agent rows: 174 (pkgs 463-t-265-integrate-round-3 94, 468-t-270-why-cod-looks-busy 36, 469-t-271-test-integrate-batch-stalls 29, 465-t-267-integration-throughput 13, 466-t-268-close-gates-round-2 2)
- Real Cod rows: 15 (pkg 462-t-264-docs-after-integration)
- Rows without a package: 10

By event: PostToolUse 178, PostToolUseFailure 14, Stop 5, SubagentStop 2.
By tool: Bash 107, Read 49, Glob 27, none 7, Edit 3, Grep 3, Agent 2, ToolSearch 1.

## Decision
DECISION: Shared agent-console heartbeat files are not Cod liveness when the activity log has recent rows. A row without a package, a row owned by OpenCode, or a row marked with an OpenCode agent/session is never Cod activity, a Cod block, or a Cod Stop event.
