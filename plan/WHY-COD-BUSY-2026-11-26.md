# WHY-COD-BUSY 2026-11-26 (T-270 / pkg-468)

## Root cause (confirmed)
- `tools/watchdog.py` treated shared heartbeat files (`Claude/logs/agent-console-session.json`, `Claude/logs/agent-console-tokens.json`) as Cod liveness on every run. Those files are touched by any session/tool call, including OpenCode, so Cod appeared `busy (quiet_min=0-1)` while OpenCode was active.
- Secondary causes addressed: activity rows with no `pkg` and rows attributable to OpenCode runs could pollute Cod liveness/blocking decisions; interactive Cod with an open idle window but no tool call for >N minutes was treated as active.

## Fix (pkg-468, branch r1/pkg-468)
- `cod_attributed_rows(...)`: ignore rows without pkg for Cod attribution, ignore foreign/OpenCode-owned package rows, ignore rows whose agent/session are known OpenCode.
- Shared hb fallback only when `cod-activity.jsonl` is missing or has no row in last 24h; otherwise Cod liveness uses Cod-attributed rows + Cod outbox files.
- Interactive idle threshold: `COD_INTERACTIVE_IDLE_MIN=5`; Cod with no tool call for >=5 min is idle (unless recent block/parallel stall rules apply).
- OpenCode wake: stale `HEARTBEAT-opencode.md` > idle_min with startable packages and no live pid restarts; heartbeat freshness is the OpenCode signal (not shared hb).
- Tests added in `tests/test_watchdog.py` for: OpenCode-only activity, interactive idle, real Cod activity, two starts in a row, stale OpenCode heartbeat restart.

## Real activity log attribution (Content/Claude/logs/cod-activity.jsonl, last 200 rows at 2026-11-26 15:30:32)
Source: `C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\cod-activity.jsonl` (2000 rows total; analyzed tail 200).

By attributed worker/source (heuristic by package ownership in relay):
- opencode: 129 rows (pkgs 463-t-265-integrate-round-3, 468-t-270-why-cod-looks-busy, 464-t-266-enable-model-keeper, 467/463 opencode packages)
- cod-or-other: 63 rows (pkgs 462-t-264-docs-after-integration, 458-t-260-flow-dots-default-on, 465-t-267-integration-throughput, 461-t-263-t178-golden-rejects)
- unknown/no-pkg: 8 rows

By pkg (top):
- 463-t-265-integrate-round-3: 94
- 468-t-270-why-cod-looks-busy: 35
- 464-t-266-enable-model-keeper: 20
- 462-t-264-docs-after-integration: 15
- 458-t-260-flow-dots-default-on: 14
- 465-t-267-integration-throughput: 13
- (none): 8
- 461-t-263-t178-golden-rejects: 1

By event: PostToolUse 172, PostToolUseFailure 17, Stop 7, SubagentStop 4.
By tool: Bash 95, Read 55, Glob 30, (none) 11, Edit 3, Agent 2, Grep 2, SubagentHandback 1, ToolSearch 1.

## Decision
DECISION: Shared agent-console heartbeat files are not used as Cod liveness when recent cod-activity rows exist; unknown/no-pkg rows are not counted as Cod ownership attribution, but are not treated as OpenCode either except by explicit marker. This keeps Cod-start behavior conservative while preventing OpenCode-caused false busy.
