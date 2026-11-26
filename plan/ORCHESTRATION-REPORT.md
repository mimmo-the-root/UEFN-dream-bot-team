# R13 orchestration loop report (T-203, pkg-446)

Measured 2026-11-26 from evidence on disk. Privacy: no user names or home paths.

## Plain statement about the run
- T-200 is Done (pkg 340) and T-201 is Done (pkg 344), but T-202 (automatic merge on a trial branch) was still To do in ROADMAP.md and its package (444) was still in relay/running when this was written.
- So the loop was NOT run as the package describes (split -> fill by max_parallel -> automatic trial merge -> no manual cherry-pick). What follows measures what the loop did in practice: packages 393-449 ran with parallel agents, and merges were done by the integrate driver/guardian into release/stable-1.124.60 (commit subjects "Merge r1/pkg-NNN (auto-integrate)").

## The four numbers
| Number | Value | Counting rule |
|---|---|---|
| Split count | not measured | tools/pkg_split.py (T-200) exists, but neither orchestrator.log nor watchdog.log nor any result file records a pkg_split run or how many packages it wrote. Counting packages by header would be an estimate. |
| Parallel count | 46 of 52 | Files numbered 393-449 in relay/done (52, each has a matching result in relay/outbox) whose header says `parallel: yes` (6 say `no`). Whole done folder for context: 305 files, 222 yes, 59 no, 24 no header. Peak simultaneous: logs/watchdog.log shows "5 running of 5" once (also "3 of 5" once, "1 of 5" nine times) in the lines that record slots. |
| Merged count | 31 distinct packages in 393-449 (83 auto-integrate merge commits in total on the branch: 21 on 11-25, 62 on 11-26) | `git log --merges --grep=auto-integrate release/stable-1.124.60` in the kit repo; package ids taken from the "Merge r1/pkg-NNN" subject, filtered to 393-449, de-duplicated. Hand merges and "-s ours" mark commits are not counted. |
| Owner interventions | not measured | No log marks owner actions. Candidates only: FEEDBACK-FROM-COD.md has 55 DECISION lines and 1 BLOCKED line; PROBLEMS-FROM-COD.md has 0 DECISION/BLOCKED lines. The DECISION lines are worker choices (NOFIT, who owns a package, branch names), not owner actions; only 2 mention the owner and both cite an earlier owner decision. The one BLOCKED line (worktree add refused by the safety classifier) was resolved by the worker with a corrected path. Upper bound of owner-needed events seen in these files: 1 (not confirmed as owner action). |

## Orchestration evidence (logs)
- logs/orchestrator.log: 500 lines, 397 with a `moved=` field; 394 say `moved=nothing`, 3 moved packages (6 promotions later>inbox, 2 running>later). The log is capped and de-duplicated, so these are not totals of the whole period.
- logs/watchdog.log: 7541 lines; 13 requeue events (9 distinct packages) of the form "requeued NNN (Cod idle / OpenCode silent / no lease)"; requeues are one count per package mention.
- Requeue reasons seen: idle or silent worker, no lease and no owner (attempt 1 -> 2). No requeue was caused by a failed trial-branch merge, because T-202 is not in place.

## Manual work still needed
- Merges into the stable branch went through a driver/guardian run plus planner steps, not through the trial branch of T-202. The "no manual cherry-pick" acceptance of T-203 therefore cannot be claimed.

## What closes this row
Re-run this report after T-202 is Done and one batch of R13 packages has been split, promoted by max_parallel and merged on the trial branch, with the split count logged.
