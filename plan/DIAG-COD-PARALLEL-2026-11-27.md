# T-299 [OpenCode] Independent diagnosis: why Cod does not run in parallel — 2026-11-27

Read-only diagnosis. No kit `tools/`, hooks, `config/`, `tests/` or mailbox file was changed; this report is the only file written, inside worktree `C:\UEFNDreamTeamBot\.par\498` on branch `r1/pkg-498` from `release/stable-1.124.60`, full sha `6c38c69f3a484eb4b0717210299788120f8509ab`. Agent file used: `~/.claude/agents/coder.md`.

Labels: **measured** = read from a log/file; **inferred** = follows from measured code/log facts; **unproven** = not derivable from local files.

## Cycle replay

Window: `Claude/logs/watchdog.log:7582-7641` (60 cycles, 2026-11-26 17:25 → 2026-11-27 02:47). Counts: 21 `START`, 33 `IDLE_EMPTY`, 1 `NONE_BUSY`, 5 `UNAVAILABLE`.

Column notes:
- `inbox/running` are **pre→post** because a start refreshes both lists before the log line (`tools/watchdog.py:825-826,839-840`); no-start cycles have pre = post.
- `claimable` names are recovered from the `started` fragment; `? (n)` means n inbox packages were present but no start identified the first claimable name. Historical headers cannot be fully reconstructed now (489's file was rewritten and the activity file rotated).
- `since_start` is minutes since the previous `started` fragment; the first row inherits the prior start.
- `parked`: `a` = computed from surviving activity rows; `?r` = activity rows rotated out (`cod-activity.jsonl` is capped at 2000 rows, first surviving row 22:34:51).
- `parallel_ok`: `Y*` = inferred from branch + code; all 02:xx starts have pre-running = 0, so `bool(running)` at `tools/watchdog.py:721` is false.
- `+rq` = requeue fragment in the same cycle.

| # / log line | time | inbox pre→post | running pre→post | claimable | since_start | quiet_min | recent_block | parked | start_guard | parallel_ok | branch |
|---|---|---|---|---|---:|---:|---|---|---|---|---|
| 1 / 7582 | 11-26 17:25 | 2→1 | 0→1 | 473 first | 5 | 5 | N | ?r | N | N | START 473 |
| 2 / 7583 | 11-26 17:39 | 1→0 | 1→2 | 473 first | 14 | 0 | N | ?r | N | Y* | START 473 +rq |
| 3 / 7584 | 11-26 17:44 | 0→0 | 0→0 | none | 5 | 3 | N | ?r | N | N | IDLE_EMPTY |
| 4 / 7585 | 11-26 17:58 | 0→0 | 0→0 | none | 19 | 16 | N | ?r | N | N | IDLE_EMPTY |
| 5 / 7586 | 11-26 18:10 | 0→0 | 0→0 | none | 31 | 29 | N | ?r | N | N | IDLE_EMPTY |
| 6 / 7587 | 11-26 18:16 | 0→0 | 0→0 | none | 37 | 34 | N | ?r | N | N | IDLE_EMPTY |
| 7 / 7588 | 11-26 18:29 | 0→0 | 0→0 | none | 50 | 5 | N | ?r | N | N | IDLE_EMPTY |
| 8 / 7589 | 11-26 18:34 | 0→0 | 0→0 | none | 55 | 11 | N | ?r | N | N | IDLE_EMPTY +rq |
| 9 / 7590 | 11-26 18:47 | 0→0 | 0→0 | none | 68 | 24 | N | ?r | N | N | IDLE_EMPTY |
| 10 / 7591 | 11-26 18:52 | 0→0 | 0→0 | none | 73 | 29 | N | ?r | N | N | IDLE_EMPTY |
| 11 / 7592 | 11-26 18:58 | 0→0 | 0→0 | none | 79 | 34 | N | ?r | N | N | IDLE_EMPTY |
| 12 / 7593 | 11-26 19:03 | 0→0 | 0→0 | none | 84 | 39 | N | ?r | N | N | IDLE_EMPTY |
| 13 / 7594 | 11-26 19:08 | 0→0 | 0→0 | none | 89 | 45 | N | ?r | N | N | IDLE_EMPTY |
| 14 / 7595 | 11-26 19:14 | 0→0 | 0→0 | none | 95 | 50 | N | ?r | N | N | IDLE_EMPTY |
| 15 / 7596 | 11-26 19:19 | 0→0 | 0→0 | none | 100 | 56 | N | ?r | N | N | IDLE_EMPTY |
| 16 / 7597 | 11-26 19:25 | 0→0 | 0→0 | none | 106 | 61 | N | ?r | N | N | IDLE_EMPTY |
| 17 / 7598 | 11-26 19:30 | 0→0 | 0→0 | none | 111 | 66 | N | ?r | N | N | IDLE_EMPTY |
| 18 / 7599 | 11-26 19:35 | 0→0 | 0→0 | none | 116 | 72 | N | ?r | N | N | IDLE_EMPTY |
| 19 / 7600 | 11-26 19:41 | 0→0 | 0→0 | none | 122 | 77 | N | ?r | N | N | IDLE_EMPTY |
| 20 / 7601 | 11-26 19:46 | 0→0 | 0→0 | none | 127 | 83 | N | ?r | N | N | IDLE_EMPTY |
| 21 / 7602 | 11-26 20:00 | 0→0 | 0→0 | none | 141 | 96 | N | ?r | N | N | IDLE_EMPTY |
| 22 / 7603 | 11-26 20:20 | 0→0 | 0→0 | none | 161 | 117 | N | ?r | N | N | IDLE_EMPTY |
| 23 / 7604 | 11-26 20:38 | 0→0 | 0→0 | none | 179 | 135 | N | ?r | N | N | IDLE_EMPTY |
| 24 / 7605 | 11-26 20:44 | 0→0 | 0→0 | none | 185 | 2 | N | ?r | N | N | IDLE_EMPTY |
| 25 / 7606 | 11-26 20:50 | 0→0 | 0→0 | none | 191 | 8 | N | ?r | N | N | IDLE_EMPTY |
| 26 / 7607 | 11-26 20:56 | 0→0 | 0→0 | none | 197 | 14 | N | ?r | N | N | IDLE_EMPTY |
| 27 / 7608 | 11-26 21:02 | 0→0 | 0→0 | none | 203 | 20 | N | ?r | N | N | IDLE_EMPTY |
| 28 / 7609 | 11-26 21:08 | 0→0 | 0→0 | none | 209 | 26 | N | ?r | N | N | IDLE_EMPTY |
| 29 / 7610 | 11-26 21:14 | 0→0 | 0→0 | none | 215 | 32 | N | ?r | N | N | IDLE_EMPTY +rq |
| 30 / 7611 | 11-26 21:20 | 0→0 | 0→0 | none | 221 | 38 | N | ?r | N | N | IDLE_EMPTY |
| 31 / 7612 | 11-26 21:26 | 0→0 | 0→0 | none | 227 | 44 | N | ?r | N | N | IDLE_EMPTY |
| 32 / 7613 | 11-26 21:32 | 0→0 | 0→0 | none | 233 | 50 | N | ?r | N | N | IDLE_EMPTY |
| 33 / 7614 | 11-26 21:38 | 0→0 | 0→0 | none | 239 | 55 | N | ?r | N | N | IDLE_EMPTY |
| 34 / 7615 | 11-26 21:43 | 9→8 | 0→1 | 480 first | 244 | 31 | N | ?r | N | N | START 480 |
| 35 / 7616 | 11-26 21:49 | 9→8 | 0→1 | 480 first | 6 | 37 | N | ?r | N | N | START 480 |
| 36 / 7617 | 11-26 21:55 | 9→8 | 0→1 | 480 first | 6 | 43 | N | ?r | N | N | START 480 |
| 37 / 7618 | 11-26 22:01 | 9→8 | 0→1 | 480 first | 6 | 49 | N | ?r | N | N | START 480 |
| 38 / 7619 | 11-26 22:07 | 9→8 | 0→1 | 480 first | 6 | 55 | N | ?r | N | N | START 480 |
| 39 / 7620 | 11-26 22:13 | 9→8 | 0→1 | 480 first | 6 | 61 | N | ?r | N | N | START 480 |
| 40 / 7621 | 11-26 22:19 | 9→8 | 0→1 | 480 first | 6 | 67 | N | ?r | N | N | START 480 |
| 41 / 7622 | 11-26 22:25 | 9→8 | 0→1 | 480 first | 6 | 6 | N | ?r | N | N | START 480 |
| 42 / 7623 | 11-26 22:32 | 9→8 | 0→1 | 480 first | 7 | 12 | N | ?r | N | N | START 480 |
| 43 / 7624 | 11-26 22:37 | 9→8 | 0→1 | 480 first | 5 | 5 | N | ?r | N | N | START 480 |
| 44 / 7625 | 11-26 22:43 | 9→9 | 0→0 | ? (9) | 6 | 1 | N | ?r | N | N | NONE_BUSY |
| 45 / 7626 | 11-26 22:49 | 9→8 | 0→1 | 480 first | 12 | 6 | N | Na | N | N | START 480 |
| 46 / 7627 | 11-26 22:55 | 7→6 | 0→1 | 481 first | 6 | 12 | N | Na | N | N | START 481 |
| 47 / 7628 | 11-26 23:01 | 7→6 | 0→1 | 481 first | 6 | 18 | N | Na | N | N | START 481 |
| 48 / 7629 | 11-26 23:13 | 5→4 | 0→1 | 481 first | 12 | 4 | N | Na | N | N | START 481 |
| 49 / 7630 | 11-26 23:18 | 4→3 | 0→1 | 481 first | 5 | 2 | N | ?r | N | N | START 481 |
| 50 / 7631 | 11-26 23:24 | 4→4 | 0→0 | ? (4) | 6 | 7 | N | Na | N | N | UNAVAILABLE |
| 51 / 7632 | 11-26 23:30 | 4→4 | 0→0 | ? (4) | 12 | 13 | N | Na | N | N | UNAVAILABLE |
| 52 / 7633 | 11-26 23:36 | 4→4 | 0→0 | ? (4) | 18 | 19 | N | Na | N | N | UNAVAILABLE |
| 53 / 7634 | 11-26 23:41 | 4→4 | 0→0 | ? (4) | 23 | 25 | N | Na | N | N | UNAVAILABLE |
| 54 / 7635 | 11-26 23:47 | 4→4 | 0→0 | ? (4) | 29 | 30 | N | Na | N | N | UNAVAILABLE |
| 55 / 7636 | 11-27 02:18 | 0→0 | 2→2 | none | 180 | 1 | N | ?r | N | N | IDLE_EMPTY |
| 56 / 7637 | 11-27 02:24 | 0→0 | 2→2 | none | 186 | 0 | N | ?r | N | N | IDLE_EMPTY |
| 57 / 7638 | 11-27 02:30 | 2→1 | 0→1 | 489 first | 192 | 6 | N | Na | N | N | START 489 |
| 58 / 7639 | 11-27 02:35 | 3→2 | 0→1 | 489 first | 5 | 12 | N | Na | N | N | START 489 |
| 59 / 7640 | 11-27 02:41 | 4→3 | 0→1 | 489 first | 6 | 18 | N | Na | N | N | START 489 |
| 60 / 7641 | 11-27 02:47 | 4→3 | 0→1 | 489 first | 6 | 23 | N | Na | N | N | START 489 +rq |

Post-window confirmation, not counted in the 60 rows: `watchdog.log:7642-7643` at 02:52 and 02:58 starts `497` once each with `inbox=0 running=1`, the same single-start shape. All `blocks_1h=0` in the window, so `recent_block` is false throughout.

## Causes, with proof

### (a) Why 489 starts every 5 minutes and is not in `running` afterwards

1. **Measured:** watchdog starts 489 at 02:30:03, 02:35:51, 02:41:35 and 02:47:15 (`Claude/logs/watchdog.log:7638-7641`; `Claude/logs/cod-run.log:742-752`). Each cycle has pre-running = 0; the claim is one `os.replace` (`tools/watchdog.py:183-188`) and one detached `claude -p` process (`tools/watchdog.py:257-301`).
2. **Measured:** the guardian runs watchdog and `progress_probe` in the same cycle one second apart (`Claude/logs/pipeline-guardian.log`: 02:30:03/02:30:04, 02:35:52/02:35:53, 02:41:36/02:41:37, 02:47:17/02:47:18), and the probe component is configured with `--apply` (`Claude/config/kit-settings.json:63-74`).
3. **Measured:** Cod's probe movement signal is frozen. `progress_probe.py:15-20,107-115` uses the raw line count of `cod-activity.jsonl` as `cod_rows`, and `progress_probe.py:47-50` makes `cod_rows` one of Cod's two own movement signals. That file is hard-capped at 2000 rows (`project-template/Claude/hooks/cod_activity.py:32,115-128`) and currently has exactly 2000 rows. `Claude/logs/probe-state.json` has `workers.cod.last_move = 2026-11-26 20:38:36` and `alerted = true`; it never updates after the cap. `logs/cod-run.log` is not part of the fingerprint, so the four headless starts (which wrote only headers and an API-key warning) do not count as movement.
4. **Measured:** with `quiet >= stall_min=10`, the probe verdict is `STALLED` while any package waits (`progress_probe.py:118-146`), and with `--apply` it moves every running package of that worker back to inbox (`progress_probe.py:147-156`) with no lease or attempt check. Alerts are suppressed after the first one (`progress_probe.py:157-165`), which is why `Claude/plan/PROBLEMS-FROM-COD.md` has only the 21:43 Cod STALLED line. That is the immediate loop: watchdog moves inbox→running, probe moves running→inbox one second later.
5. **Measured:** `Claude/relay/lease/489.json` still says `worker: cod`, `state: claimed`, `claimed_at = 02:47:15`, `cursor.calls = 0`, while the package is back in `relay/inbox`. The watchdog's own requeue path cannot explain this loop: it needs `ABANDON_MIN=20` plus a Stop/SubagentStop last event (`tools/watchdog.py:46,426-432`) and skips live leases (`:429-430`); 489 was quiet 6–23 minutes with a fresh lease. The 02:47 requeue fragments name 493/498 (OpenCode frozen wake), not 489.

### (b) Why only one Cod package at a time, never up to `max_parallel`

- **Measured:** `tools/watchdog.py:776` chooses `claimable(lab, inbox, plan_now)[0]` and `:809-814` claims and starts that one name. There is no loop over parallel decisions.
- **Measured:** watchdog imports the template `relay_plan` (`tools/watchdog.py:31,41,307`). That plan already lists up to `free = max_parallel - len(active)` parallel starts (`project-template/Claude/hooks/relay_plan.py:178,214-221`), but watchdog uses only its `waiting` and `max_parallel` fields (`tools/watchdog.py:717-721`), never `plan["start"]`.
- **Measured:** `parallel_ok` requires `bool(running)` (`tools/watchdog.py:721`). In the replay, pre-running is 0 on every 02:xx start and on the 21:43–22:37 repeats; whenever a package does stay in running, the probe moves it back before the next cycle. The branch that could start a second parallel package therefore never sees a running package.
- **Measured:** `idle_min=10` is the `run()` default (`tools/watchdog.py:671`) and gates `parallel_ok` via `since_start >= idle_min` (`:721`); `START_GUARD_MIN=3` adds a second brake (`:49,737`). Consecutive starts at 21:49–22:37 and 02:35–02:47 have `since_start` 5–6 minutes, so both gates are false.
- **Measured:** the five `UNAVAILABLE` cycles at 23:24–23:47 (`watchdog.log:7631-7635`) came from a transient live watchdog version that called lab `start_decision`; the release-tip watchdog has no such call. They are historical, not the cause of the current single-start behavior.
- **Measured:** `python Claude/hooks/relay_plan.py --worker opencode` returns `start: [489, 496]`, `run_now: 492`, `max_parallel: 5`; `--worker cod` returns `start: [497]`. Yet the Cod watchdog started 489 at 02:30–02:47, and 489's current header says `worker: opencode` (`Claude/relay/inbox/489-t-291-model-keeper-fix.md:6`). **Inferred:** worker ownership is not enforced end-to-end; the package file was rewritten during the window, so the exact header at each start is not fully recoverable.

### (c) Can headless `claude -p` start sub-agents? Is anything blocking it?

- **Measured:** the command template is `claude -p {do}{loop} --permission-mode acceptEdits {model}` (`tools/watchdog.py:61`) and `start_run` spawns one detached process with DEVNULL stdio (`:257-301`). `Claude/logs/cod-run.log:742-752` shows only headers and `⚠ claude.ai connectors are disabled because ANTHROPIC_API_KEY or another auth source is set and takes precedence over your claude.ai login` for the four 489 starts.
- **Measured:** the local coder workflow explicitly permits sub-agents (`~/.claude/agents/coder.md:171-223`: `coder-prep` waves and MCP sub-agents), and permissions deny only `Bash(git push *)` and `Bash(rm -rf *)` (`.claude/settings.json`; global settings have no deny/ask). No local rule blocks Task/Agent.
- **Measured:** sub-agent events exist: `cod-activity.jsonl` has `SubagentStop` at 02:09:15 with `pkg=489-t-291-model-keeper-fix, worker=cod`, plus 00:03:12/00:58:07/01:33:26 with `worker=cod` and empty pkg. No row has an `agent` field, and no 489 row appears after the 02:30+ headless starts.
- **Unproven:** that the specific `claude -p` processes started at 02:30–02:47 launched sub-agents. Local files prove neither yes nor no; no conclusion should be drawn from the 02:09 event about later runs.

### (d) Are single-start, `idle_min=10` and non-empty `running` design limits that must change?

**Measured: yes.** The three limits are explicit in code:
- one start per cycle: `tools/watchdog.py:776`;
- 10-minute serial brake: `tools/watchdog.py:671,721` plus `START_GUARD_MIN=3` at `:49,737`;
- non-empty running requirement: `bool(running)` in `parallel_ok` at `tools/watchdog.py:721`.

**Inferred:** fixing only the 479 C1 decision owner does not remove them. Lab `Claude/hooks/relay_plan.py:start_decision()` still returns one `{action,name,reason,route}` dict (`:158-163`), selects `claimable_list[0]` (`:212`) and returns one `start` decision (`:231`); 479's own test plan says "every branch returns exactly one decision" (`ANALYSIS-COD-STUTTER-2026-11-26.md:64`). Getting up to `max_parallel` runs needs a list of decisions and a mover that respects live leases.

## What the 479 report missed

- Its owner/mover table lists watchdog, `relay_lease` and orchestrator (`ANALYSIS-COD-STUTTER-2026-11-26.md:51-55`) but **not `Claude/hooks/progress_probe.py`**; the 02:xx loop is the probe moving running→inbox one second after watchdog starts.
- It did not identify the capped activity line count as the frozen Cod movement signal (`:52` attributes liveness duplication to heartbeat/cursor only). Measured cap: 2000 rows in `cod_activity.py:32,124-128`; measured `_lines()` fingerprint in `progress_probe.py:15-20,50`; measured `last_move` stuck at 20:38:36.
- Its C1 (`:64`) codifies exactly one decision per branch; the lab `start_decision` (`:158-163,212,231`) is still single-start, so C1 as written cannot fill five slots.
- It explains repeated starts as duplicate guardian cycles (`:11,39,43`). In this window there is one successful watchdog line per cycle (`pipeline-guardian.log` 02:30–02:47); repeats occur with a single watchdog.
- Its window ends 2026-11-26 19:53 (`:3`), before the 21:43–02:47 evidence with live leases and no results (489 `cursor.calls=0`, no `outbox/489*.result.md`).

## Minimal change, owned by `relay_plan.start_decision`

1. Change `Claude/hooks/relay_plan.py:start_decision()` to return a **list** of up to `max_parallel - occupied` start decisions per poll (`{worker,name,route,reason,token}`), plus one `none/held/wake` decision when nothing is startable. Derive `occupied` from live leases (`claimed`/`running` with fresh cursor) and running files, not from an empty `running` folder; remove `idle_min`, `start_guard` and non-empty-running gates from start eligibility (`:154-232`).
2. Make watchdog a pure executor: loop over the returned decisions; claim the lease/token and re-check it before `os.replace` (`tools/watchdog.py:183-188,809-814`), then call `start_run` once per decision; skip a name already claimed by another worker. Delete the local `parallel_ok/parked/slow/start_guard/cod` recomputation (`:714-737`) and the single `claimable(...)[0]` (`:776`).
3. Route every running→inbox move through the same lease owner: `Claude/hooks/progress_probe.py:147-156` must ask `relay_lease` (or the decision owner) and skip packages with a live lease/token. Replace the capped line-count movement signal (`progress_probe.py:15-20,50`; `cod_activity.py:32,124-128`) with a monotonic counter or hash of the newest rows, so a capped activity file still counts as progress.
4. Keep `model_route` as the only route decider and enforce the package `worker:` header in the decision (measured mismatch: 489 started by Cod while its header says opencode). No second decision owner.

## Verification performed

- Read-only replay of `watchdog.log:7582-7641`, lease JSONs, `cod-activity.jsonl`, `pipeline-guardian.log`, `probe-state.json`, `cod-run.log`, `progress_probe.py`, `watchdog.py`, `relay_plan.py`, and the 479 report on `r1/pkg-479`.
- No suite was run because this package changes no kit code. No kit file changed, no mailbox file moved.
