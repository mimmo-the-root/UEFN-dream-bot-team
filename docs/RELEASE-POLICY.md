# Release policy: how a change reaches the stable branch (T-156)

Why: Cod and OpenCode work fast and alone, and twice a stale copy or an unreviewed change undid good work (kit-sync overwrote the console pages, a restart brought back the old server). This policy makes a regression hard to ship and easy to undo.

## Who does what
- **Cod and OpenCode** work directly on branch `main`: no branches and no worktrees (owner rule: branches and later merges waste time and tokens). Every finished task gets its own version and ends with one line `COMMITTED pkg-NNN main <sha> tests <passed>/<total>` in `plan/FEEDBACK-FROM-COD.md`.
- **The planner** reviews what landed on `main`, one package at a time, in the order of the roadmap. Tags and roadmap closing are the planner's.
- **The owner** is the only one who publishes: push, tag on GitHub, GitHub Release, `publish.cmd`. No agent runs them.

## The path of one change
1. Work on `main`, with its own tests; `python tests/run_all.py` before the commit.
2. Planner reads the diff of the commit (file list first); with no branches there is nothing to cherry-pick.
3. Gate: full suite, `tools/check_gate_rules.py`, `tools/check_parity.py`, `tools/check_done_reachable.py`, `docs_lint`. The number of passing steps must not go down against `plan/gate-baseline.json` (T-157 enforces it). Before cutting a release the planner reads the promoted lessons in `docs/RELEASE-LESSONS.md` (the relay plan prints them as `release_lessons`).
4. Only then the roadmap row becomes Done, with `--gate-pass` and the sha.
5. A release is a local tag on a stable commit that passed the gate, the parity check and the owner-PC smoke (T-158). Rollback = go back to the previous tag.
6. A GitHub Release is cut by the owner from a tag, never from a branch head. The planner prepares the notes from `docs/RELEASE-CONTRACT.md` and the smoke result.

## Protected files (a change needs the planner's review, never an auto-merge)
`Claude/hooks/relay_plan.py`, `Claude/hooks/task_status.py`, `Claude/hooks/kit_sync.py`, `Claude/hooks/agent-console-server.py`, `Claude/hooks/agent-console-server.ps1`, `Claude/hooks/session-start-reminder.ps1`, `Claude/hooks/console_restart.py`, `tests/run_all.py`, `.claude/settings.json`, `tools/release_gate.py`.

## Rules that stop the known regressions
- The Lab changes only from a tagged stable (kit-sync one way, T-158). A fix made directly in the Lab is lost at the next sync unless it is also committed in the kit.
- A console page that changes bumps its `kit-console-rev`, so an older template can never overwrite it.
- After editing kit files, the owner runs `update-my-profile.cmd` before restarting the console; the restart is done only with `python Claude/hooks/console_restart.py` (`/riavvia-server`).
- The suite count is a ratchet: it can only go up. A removed test needs a dated line in `docs/DECISIONS.md`.
- Windows-only breakage is found by the Windows suite (T-134) before a tag, not after.
