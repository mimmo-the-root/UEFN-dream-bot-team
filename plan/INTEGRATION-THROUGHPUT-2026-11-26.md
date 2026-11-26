# Integration throughput 2026-11-26 (pkg-465)

## Measured before
- Queue: 22 finished candidates in the pkg-455 result; oldest `r1/pkg-438` tip `183af11`, 5.2 h old at 14:14 local.
- The guardian is already batched: the live config runs `integrate.py --min-pkg 346 --timeout 900 --batch 5` with an orchestrate timeout of 1800 s.
- One observed batch attempted 5 branches, merged 4, failed 1 on a merge conflict, with `suite_runs=1` and `minutes=6.0` (`pkg390-batch.out`, `opencode-run.log:5724`).
- Lock waiters logged `lock_clear 380`, `lock_still_held 900`, `lock_clear 200`, `lock_clear 460` seconds; concurrent runs exit at once with `another run is active`.
- No suite hit the 900 s timeout: 0 `TIMEOUT after 900` records; `orchestrator.log` has 156 `integrate: ok` and 30 `integrate: failed`.
- Dominant cause: 16 of the 22 queued branches were recorded at their exact tip as failed only because the target release branch was checked out with local changes (`checked out in ... with local changes; not touched`). `already_failed()` treated that transient infrastructure block as a permanent red test and skipped them on every later cycle.
- 27 other recorded failures are merge conflicts and 16 are test failures; those are not changed by this fix.
- The live target worktree now has only a volatile log modification (`project-template/Claude/logs/token-ledger.json`), which `dirty()` ignores; the old dirty-target condition is gone, but the skip remained.

## Change
- `tools/integrate.py`: `already_failed()` now ignores `PROBLEMS-FROM-COD.md` rows whose reason is the transient dirty-target block. Real test and merge failures still skip. No other source file changed.

## Fake after (temporary repo)
- Before the fix, the new fake test failed: `{'r1/pkg-blocked': 'skipped', 'r1/pkg-red': 'skipped'}`.
- After the fix, targeted tests: 35/35 PASS, `ALL PASS`; `{'r1/pkg-blocked': 'merged', 'r1/pkg-red': 'skipped'}`; the retried branch's file is present and the red branch's `BAD` file is absent.
- No live release branch, guardian or protected tool was touched; no full suite run was started, per the package gate.

## Acceptance command
`python "C:\UEFNDreamTeamBot\tools\progress_beat.py" --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude" --worker opencode --pkg 465 --wrap -- python tests/test_integrate.py`

```text
PASS dirty-target block is retried, real test failure still skips: {'r1/pkg-blocked': 'merged', 'r1/pkg-red': 'skipped'}
PASS retried branch merges, red branch stays out
ALL PASS
```
