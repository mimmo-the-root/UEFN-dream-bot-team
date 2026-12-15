# Cod activity hook (T-111) on OpenCode

`Claude/hooks/cod_activity.py` appends one JSON line per event to `Claude/logs/cod-activity.jsonl` (newest 2000 lines kept):
`time, ts, event, tool, ok, blocked, reason (first 200 chars, only for a denial or blocked call), pkg, worker, session, token`.
`tools/watchdog.py` reads that file (and `plan/FEEDBACK-FROM-COD.md`) to tell busy, idle and blocked apart.
It never fails, never blocks and prints nothing. Switch off with `UEFN_COD_ACTIVITY=0`.

The OpenCode plugin bridge (`.opencode/plugins/dream-team/bridge.py`) calls it on every tool completion
(`tool.after`) and on session/subagent/stop events, translating OpenCode tool names to the ones the script expects.
There is no `.claude/settings.json` hook configuration any more: the automation lives in the OpenCode plugin
(`.opencode/plugins/dream-team/index.ts`).

Events wired through the bridge: `tool.before` / `tool.after` (completed or failed), `session.stop`,
`subagent.stop`, `session.error` and `permission.event`.

The watchdog starts every run with `UEFN_PACKAGE_ID`, `COD_PACKAGE_ID`, `UEFN_RUN_TOKEN`, `CLAUDE_SESSION_ID` and
`UEFN_WORKER=opencode`; the hook writes them on every row and renews only a lease with the same token and session.
A hook with no token never renews a lease, so tool calls from the owner's chat cannot keep an old package alive.

Schedule `python tools/watchdog.py --lab <LAB>` every 5 minutes (or let the pipeline guardian run it). Add `--dry-run`
to see what it would do.
