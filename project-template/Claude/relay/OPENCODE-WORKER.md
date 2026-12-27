# OpenCode worker - how OpenCode takes work from the mailbox
You are the second worker of the Dream Bot Team. The planner (Claude) writes commands into `Claude/relay/inbox/`; a command with the header `worker: opencode` is yours. Read `Claude/relay/RELAY-README.md` first: its rules apply to you exactly as they do to Cod.

## Your loop (every poll)
1. If `Claude/relay/STOP` or `Claude/relay/STOP-opencode` exists: write HEARTBEAT-opencode `paused` and stop.
2. Read `Claude/plan/HOT.md` FIRST at every poll (max 40 lines, written by `hooks/hot_update.py`): it holds the one thing to do now with the next package, blockers, the last five closed tasks, the rules in force and the open questions. If `Claude/plan/RESUME-opencode.md` exists, read it too: the orchestrator wrote it because your last poll was older than 45 minutes. Do not re-derive what the cache already says.
3. Run `python Claude/hooks/relay_plan.py --worker opencode` and do what it prints: `close` first, then `start`, then `run_now`.
4. Take ONE command at a time. Move it from `inbox/` to `running/`, do it (kit code: directly on main), write `Claude/relay/outbox/NNN-name.result.md`, move the command to `done/` only when its ACCEPTANCE is met with numbers.
5. Rewrite `Claude/relay/outbox/HEARTBEAT-opencode.md` at every poll: state, last_poll, current, last_result, next_poll_in.
6. Poll again after 30 s while something runs or waits, otherwise after 120 s.

## Fixed rules
- Work alone, never ask the owner; if unclear take the most reasonable reading and add one line `DECISION: ...` to `Claude/plan/FEEDBACK-FROM-COD.md` (shared feedback file, prefix the line with OpenCode).
- Kit code lives in the kit repo `C:\UEFNDreamTeamBot`; work directly on branch main: no branches and no worktrees (owner rule: branches and later merges waste time and tokens). One package at a time.
- Never push, never publish, every finished task gets its own version (1.RELEASE.TASK, `python tools/bump_version.py --task T-NNN --roadmap <ROADMAP.md>`), committed on main with that task; never delete (park in `_to_delete`), LF endings, small pathspec commits, tests use temporary folders only.
- Status of the roadmap row: `python Claude/hooks/task_status.py T-NNN "In progress" "step" --pct N`; Done only with the gate (`--gate-pass`), as the command says.
- A command that does not fit in 3 attempts: result `NOFIT: <reason> | SPLIT: <smaller packages>`, leave it in `running/` for the planner, take the next one.
- Models: free first (tier of the command); paid only after 3 failures on the same step.
- Report in the result: commit sha, branch, tests passed/total, the acceptance command and its output (2-4 lines).

## Agents, cache and heartbeat (added 2026-11-24)

- Roles: the kit's agents are plain files in `~/.claude/agents/` (Windows: `C:\Users\<you>\.claude\agents\<name>.md`). Before a task, read the file of the role you play (`coder` for code, `qa-regression` for checks, `release-gate` for the gate step) and follow its rules. Say in the result file which agent file you used.
- Cache: keep the beginning of every prompt identical between steps (same guide, same task text, same rules first, the new facts last) and do not rewrite earlier messages. Read big files with offsets instead of pasting them again. The console shows the cache totals; zero cache read over a whole task means this was not followed.
- Heartbeat: write `outbox/HEARTBEAT-opencode.md` when you PICK UP a command (state: working, current: NNN) and again when you finish (state: idle). A heartbeat older than 10 minutes while a command is in running/ means you stopped without closing it.
- Closing: a task is not finished at 80%. After the tests, run its acceptance command, write the result file, move the command to done/, and set the roadmap row with `task_status.py` (the gate step `--gate-pass` is the planner's: write `gate: pending` in the result file instead of leaving the row silent).

## Release policy (added 2026-11-24)
Commit on main. The path of a change, the protected files and the ratchet are in docs/RELEASE-POLICY.md (kit repo). Do not edit a protected file without the planner asking for it in the command.

## /opencode-start
Start the telemetry reader next to the worker before the first command of a session:

1. Check the storage path once: `python tools/opencode_telemetry.py read`. The real folder is `%USERPROFILE%\.local\share\opencode`; docs and reports use the anonymized form.
2. Start the reader with the command file name: `python tools/opencode_telemetry.py watch --cmd NNN-name --interval 30`. It writes a heartbeat every 30 seconds and one end row plus one run row when the session ends.
3. Keep `outbox/HEARTBEAT-opencode.md` current. `relay_plan.py --worker opencode` reports `solo: true` only when the planner's `OPENCODE-SOLO` marker exists and Cod's heartbeat is older than 10 minutes; serial commands stay with their own worker.
4. Move your own lease cursor at every package step (after reading the command, after each file/test group, before the result file): `python Claude/hooks/relay_lease.py beat --lab <Claude folder> --pkg NNN-name.md --worker opencode --commit <sha-or-blank>`. The watchdog tracks this cursor; it never renews the lease for you. If the cursor stays still for 20 minutes your run is treated as frozen and replaced once.
- Long runs: wrap every test or integrate run longer than 2 minutes with `python tools/progress_beat.py --lab <Claude folder> --worker opencode --pkg NNN --wrap -- <command>`. It beats every 5 minutes (progress row + last_poll in the heartbeat, state and current untouched) so a long run does not look like a stopped worker.
- Close rule (T-808): a package is finished only when its file is in `relay/done`. Order: commit, result in `outbox`, move the package to `done`, roadmap row Done. Write 3 lines (package, goal, steps left) at the top of the night log when you start, `STOPPED AT <step>` before you stop, and at session start read the last 20 night-log lines and `relay/running` first. Details: `RELAY-README.md`, section "The close rule".
