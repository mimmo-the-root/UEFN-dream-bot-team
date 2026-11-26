# T-281 [OpenCode] Cod stutter analysis — 2026-11-26

Analysis only. No `tools/`, hooks, `config/` or `tests/` file was changed. Window: 2026-11-24 19:53 – 2026-11-26 19:53 local. Evidence: `Claude/logs/watchdog.log`, `Claude/logs/cod-activity.jsonl`, `Claude/logs/guardian-watch.jsonl`, `Claude/logs/current-route.json`, and the kit files on `r1/pkg-479` at `1d41a0e945cc7dc83acb4b665f174f65799d9935`.

Labels: **measured** = read from a log or file; **inferred** = follows from measured code/log facts; **guessed** = not provable from the logs.

## Top 3 findings

1. **Measured:** the OpenCode wake cursor is created once and never renewed. `tools/watchdog.py:643-645` writes `cursor.moved_at = now`; no code calls `relay_lease.renew()` for `oc-wake` (`relay_lease.renew_running()` at `project-template/Claude/hooks/cod_activity.py:155-162` renews Cod packages only). Every wake therefore becomes "frozen" after `OC_FROZEN_MIN = 20` (`tools/watchdog.py:65,564-577`) even while the heartbeat is current. That produced 14 replacements between 12:33 and 19:35, 8 of them with a heartbeat 0–1 minutes old.
2. **Measured:** two decisions still own "may run now". `relay_plan` decides what is claimable, but `tools/watchdog.py:721-737` recomputes `parallel_ok`, `parked`, `slow`, `start_guard` and `cod=busy/idle` locally; `tools/watchdog.py:402-438` also requeues while `project-template/Claude/hooks/relay_lease.py:290-329` requeues on its own lease clock. Both paths can put the same package back and start it again.
3. **Measured:** the guardian overlap was never resolved. `guardian-watch.jsonl` shows the last `killed-old` at 00:45 and then 165 `multiple, this one is the oldest: the newer guardian cleans up` notices through 19:51. `watchdog.log` has up to 10 identical lines in the same minute and 2864 `none (Cod busy)` lines out of 2951 relevant lines; many "starts" are duplicate decisions by overlapping cycles, not real restarts.

## Measured counts

| Item | Count | Reading |
|---|---:|---|
| Relevant watchdog lines in window | 2951 | filtered for start/stop/block/requeue/wake/route keywords |
| `none (Cod busy)` | 2864 | 97% of relevant lines; mostly duplicates from overlapping guardians |
| `started ...` fragments | 59 | not unique processes: `408` appears 11 times, `460` 10 times, `317` 4, `356` 4 |
| Requeue fragments | 21 | Cod idle, OpenCode silent, no lease/no owner, lease frozen |
| `replaced frozen wake and woke opencode` | 14 | every one tied to the stale `oc-wake` cursor |
| `woke opencode` (all) | 25 | includes the 14 replacements |
| `SLOW` lines | 11 raw / 3 unique minutes | 317-t-134-windows-suite at 10:35, 10:38, 10:44 |
| `START FAILED` | 2 | 23:12 and 23:17, both `name 'lab_dir' is not defined` |
| `abandoned` | 1 | 459-t-261 at 15:03, attempt 3 |
| Cod activity rows | 1999 | 1865 PostToolUse, 94 PostToolUseFailure, 24 Stop, 16 SubagentStop |
| `blocked` activity rows | 0 | blocks_1h stayed 0 in the watchdog lines sampled |

## Timeline of stutters

| Time | Observed stutter | Exact firing check | Cause | Owner / duplicate path |
|---|---|---|---|---|
| 11-24 20:23–20:48 | `started 312`, then `started 313`; 10 identical `none (Cod busy)` lines per cycle | `tools/watchdog.py:760-763` | Measured: normal serial starts; the repeated lines are guardian duplication, not new work | Guardian supervisor / duplicate watchdog cycles |
| 11-25 10:35–10:44 | `SLOW 317 ... quiet 95/98/103 min, kept running`; 2 running, inbox empty | `tools/watchdog.py:714,725-728` | Measured: long quiet with running package; slow rule holds the package and starts next when a slot frees | Watchdog slow rule / no duplicate, but no owner cursor for the slow run |
| 11-25 18:47 | `requeued 356/360/362 (Cod idle 36 min)`, `requeued 364 (OpenCode silent 110 min)`, `started 356`, `woke opencode` | `tools/watchdog.py:426-437`; `relay_lease.py:271-287` | Measured: Cod last event was a Stop 36 min old; OpenCode heartbeat 110 min old. Two lease clocks acted in one cycle | Watchdog expiry + lease expiry; duplicate clocks |
| 11-25 20:49 | `requeued 300/361/362 (Cod idle 20 min)`, then `started 300` | `ABANDON_MIN=20` at `tools/watchdog.py:46,432` | Measured: headless Cod turns ended with packages left in `running/`; requeue immediately restarted one | Watchdog `back()` / `relay_lease._requeue()` duplicate |
| 11-25 23:12, 23:17 | `START FAILED 379/380 ... name 'lab_dir' is not defined`; starts only at 23:22 and 23:48 | `tools/watchdog.py:827-829` start exception path | Inferred: an older running watchdog/guardian copy had a missing `lab_dir`; current `r1/pkg-479` watchdog has no such name, so the bad code is not in the release tip | Launcher/runner / no second decider found in current code |
| 11-26 01:51–19:51 | 165 guardian `multiple` notices; last kill 00:45; duplicate watchdog lines | `guardian-watch.jsonl` | Measured: older and newer guardians stayed alive together for ~18 h | Guardian supervisor / watchdog lock only serializes cycles, it does not make one guardian |
| 11-26 03:04–05:29 | `started 408` 11 times with `inbox=0 running=1`; budget detail says `weekly_used_pct=60.0 block_pct=50.0 action=block` but start is `provider=free:opencode/default` | `tools/watchdog.py:815-821`; `model_route.py:139-172`; `budget_governor.py:147-153` | Measured: `model_route` correctly chose free at 60%; the "action=block" text is budget detail, not a second veto. Repeated starts are duplicate guardian cycles with one running package | `model_route` owns route / watchdog repeats budget text; no route bug |
| 11-26 09:13, 10:18 | `requeued ... to inbox (no lease, no owner, attempt 1 -> 2)`; 10:18 immediately `started 431` | `relay_lease.py:313-329`; `watchdog.py:809-825` | Measured: packages entered `running/` without a lease; lease orphan rule sent them back, watchdog claimed at once | Lease keeper / watchdog start path duplicates the same decision |
| 11-26 12:33–19:35 | 14 `replaced frozen wake and woke opencode`; PID and session change every time; heartbeat often 0–1 min old | `watchdog.py:564-577` | Measured: `oc-wake` cursor never moves, so 20-min freeze timer always expires | OpenCode wake owner / `HEARTBEAT-opencode.md` mtime is a second freshness signal |
| 11-26 14:17, 14:52, 15:03 | `459` lease frozen 43 min, then 35 min, then abandoned at attempt 3 | `relay_lease.py:290-310` | Measured: Cod lease cursor stopped; attempt counter reached 3. At 14:38/15:24 the same event also requeued OpenCode packages via frozen wake | Lease keeper / watchdog `requeue_oc_running()` duplicates the mover |
| 11-26 16:22–17:09 | `started 460` 10 times with `reason=Cod_idle_..._no_tool_call` and `running=1` | `watchdog.py:740-743,760-763` | Measured: `quiet_min` grows while a package is in `running/`; `cod=busy` blocks normal starts but parallel/requeue paths act on the same state | Watchdog liveness / lease cursor and heartbeat mtime duplicate liveness |
| 11-26 17:20–17:39 | `started 473`, then `requeued 473 (lease frozen 13 min, attempt 1 -> 2)`, then `started 473` again | `relay_lease.py:305`; `watchdog.py:815` | Measured: new Cod run did not move its lease inside 13 min; lease expiry restarted it | Lease keeper / watchdog start path |
| 11-26 19:14, 19:35 | `replaced frozen wake ... provider=free:opencode route.source=model_route route.reason=no hea...`, heartbeat 17 and 0 min old | `watchdog.py:649-658` | Measured: route was healthy enough to start, wake was killed only because the cursor was stale | OpenCode wake / heartbeat file + wake registry disagree |

## Owner / duplicate table

| Decision | Single owner to keep | Current duplicate paths | Evidence |
|---|---|---|---|
| Which package may start | `relay_plan` start decision; watchdog only executes it | `watchdog.py:661-668` `claimable()`, `:714-737` `parallel_ok`/`parked`/`start_guard`, `:776-825` local start | Measured: same package `started` 11 and 10 times |
| Which worker is alive | One lease cursor per worker, renewed by that worker's own tool-call hook | `HEARTBEAT-opencode.md` mtime, `oc_wake.cursor`, `cod-activity.jsonl` mtime, outbox file mtimes | Measured: 14 replacements with current heartbeat; `cod_activity.py:155-162` renews Cod only |
| Who moves a package | `relay_lease` only, for both workers | `watchdog.py:414-438` `back()`, `:520-532` `requeue_oc_running()`, orchestrator legacy `shutil.move` | Measured: "no lease, no owner", "lease frozen", "frozen wake replaced" requeues in same cycles |
| Which model runs | `model_route` only | `watchdog.py:781-821` appends budget detail already present in route detail | Measured: `route.source=model_route`; pkg-478 proved 11/11 one-decider checks. This duplicate is log text only, not a second veto |
| Who supervises the loop | One pipeline guardian with an exclusive lock | `guardian-watch.jsonl` 165 `multiple` notices after last `killed-old` | Measured: duplicate watchdog lines per minute |
| Activity attribution | `cod_activity.py` row must carry `worker` | Package name is inferred from env or newest `running/` file (`cod_activity.py:5-7,53-65`); OpenCode rows are labelled with Cod package ids | Measured: rows at 19:53 labelled `479` were produced by this OpenCode session |

## Smallest proposal, with one fault point

Keep `model_route` as it is (pkg-472/478 already made it the single route decider). Apply four code changes in one release:

| # | Change | One owner after the change | Test plan |
|---|---|---|---|
| C1 | Move `parallel_ok`, `parked`, `slow`, `start_guard` and the claim choice into one `relay_plan.start_decision(worker)` result; watchdog executes `start`/`requeue`/`wake`/`hold` and appends `decision_id + reason` only. | `relay_plan` decides; watchdog executes. | Unit: every branch returns exactly one decision with a reason. Integration: run two watchdog cycles against one inbox; one claim, one `started` line. Re-run `tests/test_watchdog.py`, `test_watchdog_parallel.py`, `test_claim_follows_plan.py`. |
| C2 | Let the OpenCode wake lease be renewed by the same activity hook: add `worker` to each `cod_activity.jsonl` row and call `relay_lease.renew(lab, "oc-wake", worker="opencode")` on tool calls from that worker. Remove `HEARTBEAT-opencode.md` mtime from wake freshness; keep heartbeat for the console only. | `relay_lease` cursor decides liveness for both workers. | Unit: moving cursor survives >20 min with no restart; frozen cursor with live pid still replaces once; heartbeat-only freshness never restarts. Re-run `tests/test_wake_replace.py`, `test_watchdog.py` stale-heartbeat cases. |
| C3 | Route every running→inbox/later/abandoned move through `relay_lease._requeue()`; delete watchdog local `back()` and `requeue_oc_running()` bodies, keeping them as thin callers if needed. Orchestrator must not move `running/` packages. | `relay_lease` is the only package mover. | Unit: orphan, frozen lease and frozen wake produce one requeue each; third attempt abandons once. Integration: duplicate cycles do not double-attempt. Re-run lease/watchdog tests. |
| C4 | Make the guardian lock exclusive and fail closed: an instance that cannot own the lock exits; no "newer cleans up" state may persist. Keep the watchdog log at one line per cycle. | One guardian supervises; one watchdog cycle per interval. | Unit/process: start two guardians, only one writes `guardian-watch.jsonl`; kill holder and confirm takeover. Check `watchdog.log` has one line per minute in a 10-minute smoke run. |

## What the owner must decide

- Measured: no open design question remains; the recommended decision is to approve C1–C4 for the next release. **DECISION proposed:** `relay_plan` owns "may run now", `relay_lease` owns liveness and package movement, `model_route` stays the only route decider, and one guardian owns supervision.
- If the owner chooses a smaller release, C2 is the highest-value single change: it removes 14 of the 14 observed OpenCode wake replacements in this window.

## Verification performed

- Read-only Python summaries of `watchdog.log` (48 h), `cod-activity.jsonl` (48 h), `guardian-watch.jsonl` (48 h), `watchdog.py`, `relay_lease.py`, `cod_activity.py`, `model_route.py`, `budget_governor.py`, and prior results `468`/`469`/`478`.
- No suite was run because this package changes no code; the release suite evidence remains `312/312` from pkg-478 on `1d41a0e945cc7dc83acb4b665f174f65799d9935`.
- Personal identifiers from raw log paths are anonymized here as `%USERPROFILE%`.
