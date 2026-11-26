# Loop analysis (T-228, Cod) - why the work loop keeps stopping, and a loop that cannot

Analysis only: no code, config or other package files changed. Evidence is from the lab logs of 2026-11-25 (times are local) and the kit
tools at 8757772. Labels: measured = read from a file; inferred = follows from measured facts; guessed = not provable from the logs.
Paths: LAB = the project's Claude/ folder; KIT = the kit repo.

## Facts of the planner, checked

| # | Planner fact | Verdict |
|---|---|---|
| 1 | Cod and OpenCode both stop for hours | confirmed (see RC1, RC3) |
| 2 | OpenCode wake blocked on a permission prompt, or two sessions fight | NOT supported: no OpenCode process exists now (tasklist, 18:53); the wake is fire-and-forget (RC3). A prompt block cannot be excluded for 16:26-16:57 |
| 3 | 356, 360, 362 sat 35 min in running/ | confirmed, and the cause is a rule, not a bug in one place (RC1) |
| 4 | Orchestrator moved 356 back 12 s after the start | confirmed (RC4); already fixed in KIT |
| 5 | Windows-only red tests test_hot_update, test_mcp_map, test_verse_map | NOT reproduced: all three print PASS on 8757772 here (measured, run read-only). They were red inside integrate runs only (RC5) |
| 6 | Nothing wakes an idle interactive session | confirmed (RC6) |

## (a) Root causes, with evidence

**RC1 - "Cod busy" cannot turn into "idle" while 3 packages are in running/ (high confidence, measured).**
KIT tools/watchdog.py `run()`: `parked = ... and len(running) < max_parallel` and `cod = "busy" if (running and not parallel_ok and not parked) ...`.
`parallel_ok` needs `stall_quiet >= stall_min (60)`. With running=3=max_parallel, `parked` is always false, so Cod is "busy" for 60 minutes
whatever happens. Proof: LAB logs/watchdog.log 18:06 to 18:42, every line `cod=busy ... running=3`, `quiet_min` growing 7, 1, 6, 11 ... 31;
logs/cod-activity.jsonl last Stop at 18:11:02 and next event 18:47:48 (36 min with no tool call). Same shape earlier: 356 started 17:20,
Stop 17:27:16; 360 started 17:31, Stop 17:59:52; 362 started 18:06, Stop 18:11:02 - each headless `claude -p` run ends its turn
(one run = one turn, no loop: DEFAULT_RUN_CMD in watchdog.py) and leaves its package in running/ with no result file.
Why the run stops early is only partly visible: 17:55-17:59 shows PostToolUseFailure on the unreal-mcp tools (ListFiles x2, FindAssets,
ListDeviceProperties) and 12 failed Read calls between 17:15 and 18:50, but every row has an empty `reason` (cod-activity.jsonl), and
blocks_1h stayed 0. Confidence that the failures cause the early Stop: low (guessed). The missing reason text is itself a defect (see (c) 8).

**RC2 - The requeue that exists fired about 16 minutes late (medium-low confidence, inferred).**
`requeue_abandoned` (commit 733db89, 17:46) should have requeued once the last event was a Stop and quiet >= 20 min, i.e. from about 18:31
(watchdog.log 18:32, 18:37, 18:42 show the condition true). The first requeue is 18:47 ("requeued 356 (Cod idle 36 min)"), the same minute a
new guardian instance started (logs/guardian-watch.jsonl 18:47:42, killed-old 2888). Most likely the running copy of the tools was older
than 17:46 until the new guardian started; not provable from the logs (guessed). Either way: a rule that can fail silently needs its own
heartbeat (see (c)).

**RC3 - OpenCode is woken but never supervised, and its "heartbeat" is written by the watchdog, not by OpenCode (high, measured).**
`wake_opencode()` starts `opencode run` with stdin/stdout/stderr = DEVNULL and keeps no pid, no log, no exit code (watchdog.py). Result:
woken 16:26, took 364 (LAB relay/outbox/HEARTBEAT-opencode.md: state working, current 364, last_poll 16:57:19, file mtime 16:57:24), then
silence; no `opencode` process exists at 18:53. The "alive" signal seen by everyone is false: `beat_opencode()` writes a
`worker_heartbeat` row from the watchdog itself every 5 min while any OpenCode package sits in running/. Proof: LAB plan/telemetry/events.jsonl
has 22 consecutive worker_heartbeat rows (16:10Z to 17:42Z) with identical counters tokens_in 42881 / tokens_out 812, and watchdog.log keeps
printing `heartbeat opencode opencode/big-pickle` until 18:42. Detection exists but acts on nothing: orchestrate.py `check_stale_heartbeat`
only writes plan/RESUME-opencode.md; logs/orchestrator.log prints `opencode stale 84 ... 110 min` every 5 min with `moved=nothing`. The only
action, `requeue_abandoned` (OC_ABANDON_MIN 45), put 364 back at 18:47 ("OpenCode silent 110 min"). Nothing replaces the dead worker except
one more fire-and-forget wake, limited to once per 15 min and only if OpenCode has packages in inbox/ (a package in running/ blocks the wake).

**RC4 - Several movers, no owner (high, measured; one part already fixed).**
Package files are moved by: watchdog.py:73 (close), :104 (claim, os.replace), :216 (requeue running to inbox); orchestrate.py:657
(shutil.move for every orchestrator move, including carry-over running to later); the /relay worker by hand (`mv`); and the planner.
They decide on different clocks: the orchestrator judged package 356 by file mtime (`mv` keeps the old date) and sent it
`running>later` at 16:06:27 and again 16:36:48, 12 s after the watchdog "started 356-t-156" (watchdog.log 16:36). KIT orchestrate.py
`package_activity_ts` now reads the watchdog start (comment in the code); the 17:20 start of 356 was not moved back (measured), so that
part is fixed. The design problem stays: a package in running/ records no owner and no lease.

**RC5 - Several loop runs at the same time (high, measured).**
logs/guardian-watch.jsonl: 58 rows; five `killed-old` events today (16:36:47, 17:21:02, 17:31:18, 18:06:57, 18:47:42) where an older pipeline guardian
of 162, 44, 10, 35 and 40 minutes ran next to a new one. During each overlap two orchestrate/watchdog cycles run. Proof of the race:
logs/watchdog.log 14:57 has the same line six times in one minute; 16:36 has `started 356-t-156` and, in the same minute, a second run saying
`none (start guard 10 min, running empty); cod=idle inbox=2 running=0`; commit 8757772 (17:50) added a watchdog lock for exactly this.
Integration failures look related: 5 `integrate: failed` against 51 `integrate: ok` in logs/orchestrator.log; the failing test names were
not logged (only the tail of the output; later commit 1dd527a names them); the same trees pass 247/247 when run alone (measured today on three
worktrees). That fits runs disturbing each other, or the Windows environment of the integrate temp worktree (inferred, low confidence). Do not
blame the three named tests: they pass now.

**RC6 - Waking works only at the start of a turn (high, inferred from the files).**
HOT.md is read by a hook on UserPromptSubmit and OPENCODE-WORKER.md says "poll every 30 s / 120 s" - but a session that has ended its turn
has no timer. An interactive Cod session only polls when a message or a scheduled wake arrives; a headless run is one turn. So the loop has
no component whose job is "make sure someone is working".

## (b) What makes a worker stop and stay stopped

Who is supposed to wake it: the guardian cycle every 5 min runs orchestrate (queue), watchdog (start Cod, wake OpenCode, requeue) and
the other components. A worker stops when (1) a headless run ends its turn with its package unfinished (RC1); (2) a woken process dies or
hangs without anyone noticing (RC3); (3) the owner's interactive session ends its turn (RC6).
When the waker fails: the watchdog's own state is the only memory (logs/watchdog-state.json), the "busy" rule blocks any start for up to
60 min (RC1), the requeue is late or silent (RC2), the stale-OpenCode detector writes a note nobody reads (RC3), and a second guardian
duplicates or contradicts decisions (RC5). Nothing escalates to the owner: PROBLEMS-FROM-COD.md is written only for 3+ classifier blocks in an hour.

## (c) A loop that is solid by construction

1. **One owner per transition.** A single process, the *queue keeper* (the existing watchdog, extended; the orchestrator stays the only one that
   plans releases), is the only code allowed to change a package state. States: queued (inbox/) -> claimed -> running -> done | abandoned.
   Orchestrator, planner and workers only *request*; the keeper applies.
2. **Claim = atomic file move plus lease record.** Claiming is `os.replace` inbox/ to running/ (already atomic on one volume) AND writing
   `relay/lease/NNN.json` {worker, pid, session, claimed_at, lease_until, attempt}. No lease file = nobody owns it = requeue at once.
3. **Heartbeat that proves work, written by the worker.** The worker renews the lease from its own tool hook (PostToolUse exists) and the record
   carries a progress token: count of tool calls plus last commit sha. A lease is alive only if the token changed in the last N minutes
   (N = 10 for Cod, 20 for OpenCode). The watchdog never writes a worker's heartbeat (RC3): `beat_opencode` becomes a *sample* with source=watchdog.
4. **Explicit timeouts with requeue, not "busy".** Remove the rule "running and not parked means busy". Busy = has a live lease. An expired lease
   returns the package to inbox/ with attempt+1; after 3 attempts it goes to `abandoned/` with the last tool errors attached and one line for the owner.
5. **Exactly-once.** The keeper holds one lock per lab (lock file with pid and start time; a dead pid is reclaimed) for the whole cycle; the
   guardian runs the keeper as one process, not three components that each move files. The `killed-old` overlaps become harmless.
6. **Wake or replace a frozen worker.** The keeper launches workers with a log file (LAB logs/worker-<id>.log), keeps the pid in the lease and
   checks `pid alive AND progress token moved`. Frozen = kill that pid only, requeue, start a fresh run with the last 20 log lines as the brief.
   A headless Cod run gets the prompt "keep taking packages until relay_plan says none", so one run is a loop, not one turn.
7. **Safe fallback when a worker cannot be woken.** After 2 failed starts: mark the worker `down` in relay/outbox/WORKERS.md, write one alert line
   (PROBLEMS plus the console banner) and keep the rest moving: its packages go back to later/ and `solo` mode lets the other worker take
   `parallel: yes` packages (the mechanism already exists in relay_plan.py).
8. **Log what failed.** Each PostToolUseFailure row stores the first 200 characters of the error (today `reason` is empty), so the next
   analysis does not have to guess.

## (d) Smallest ordered list of changes (each with its test)

1. **Log the failure reason** in cod_activity (`reason` = first 200 chars of the tool error). Test: a fake failing PostToolUse writes a non-empty reason.
2. **Fix the busy rule**: busy only if a package moved in the last `stall_min`; with running = max_parallel and the last event a Stop, treat Cod as
   idle and requeue at ABANDON_MIN. Test (test_watchdog): running=3, last Stop 25 min ago, no result file -> all 3 requeued, state never "busy".
3. **Do not fake OpenCode liveness**: `beat_opencode` writes source=watchdog and the stale detector uses only OpenCode's own file. Test: 22 frozen
   samples do not count as alive; stale 45 min -> requeue.
4. **Supervise the OpenCode wake**: log file, pid and exit code in watchdog-state; no wake while the pid is alive; kill and re-wake when frozen.
   Test: a fake command that sleeps without touching the heartbeat is killed and replaced after the limit.
5. **One lock per lab for the whole guardian cycle** (extend the T-228 lock to orchestrate + watchdog + integrate). Test: two parallel cycles,
   only one moves files; the other logs "locked".
6. **Lease files** written at claim and renewed by the hook; the watchdog reads them instead of inferring from several clocks. Test: claim writes a
   lease; an expired lease requeues once; a live one is never touched.
7. **Make the headless Cod run a loop** (prompt plus `relay_plan.py` until empty). Test: a fake runner that exits after one package is started
   again while work waits.
8. **Escalation**: `abandoned/` plus one owner line after 3 attempts. Test: the third requeue lands in abandoned/ and PROBLEMS-FROM-COD.md gets one line.
9. **Keep the failing-test names in the integrate problem line** (done in 1dd527a). Test: a failing fake test is named in the line.

## (e) What I would NOT touch

- `claim_package` (os.replace is already atomic) and the orchestrator's release planning (carry-over rules; T-211 already fixed the date bug).
- The Stop-hook nudges and HOT.md: they help sessions that are alive; they are not the failing part.
- The guardian lock and the `guardian_watch` kill-old rule: keep "newest wins", just make double cycles harmless (change 5).
- The 3-requeue limit and `PARK_MIN`: the values are fine; the rule around them is the problem.
- The tests named by the planner (test_hot_update, test_mcp_map, test_verse_map): they pass; fixing them would be guessing.
- Any code, config or relay file in this package (analysis only).
