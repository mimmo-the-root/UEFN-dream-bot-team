# Integration 2026-11-26 B (pkg-436)

Target: `release/stable-1.124.60`, release tip `a2cfb22` at verification time.
Method: own branches `r1/pkg-436-411`, `r1/pkg-436-415`, `r1/pkg-436-420` and the auto-integrate merges; no force, no push.

## Entered the release

| Package | Branch sha | Entered with | Note |
|---|---|---|---|
| 411 | 6f63a2d | 8566593 (Merge r1/pkg-436-411) | reconciled with 415 on `r1/pkg-436-411` (2d2888f) |
| 415 | 2b3a574 | d1c229d (Merge r1/pkg-436-415) | manual conflict rebuilt from the merged markdown (4c7ae4f) |
| 416 | e4a105f | cd700d2 | auto-integrate |
| 417 | b1f08a4 | b2d9732 | auto-integrate |
| 420 | a7b2833 | 56c627d then acf3745 | flaky-test conflict resolved by keeping the temp folder and combining both retries |
| 421 | 5cef0da | b8ddc22 | auto-integrate |
| 422 | 1c06512 | 71c8858 | auto-integrate |
| 423 | 2b29bee | 725a2d7 | has code, entered with the 410 batch |
| 424 | a83a797 | a146b76 | auto-integrate |
| 425 | 56de6f1 | 0b910a0 | auto-integrate |
| 428, 429 | 507f07c, 72b84a4 | 38f3b0b, 30d4551 | already in the live tree before this pass |
| 419 | 3c4f36e | a2cfb22 | arrived while this package ran; kept in the release |

Every branch above passes `git merge-base --is-ancestor <branch> release/stable-1.124.60`.

## Stayed red or out

- No named branch stayed red after the three conflict resolutions; no force push and no branch was dropped.
- `r1/pkg-438`, `r1/pkg-439`, `r1/pkg-442`, `r1/pkg-443` have green results but were finished after this package was written; they are left for the next integration package so the planner keeps the merge order (DECISION in `plan/FEEDBACK-FROM-OPENCODE.md`).
- `r1/pkg-302`, `r1/pkg-314`, `r1/pkg-316`, `r1/pkg-320`, `r1/pkg-321`, `r1/pkg-392-364` are older result-Done branches whose commit is not an ancestor of the release; their work was handled by hand in earlier releases (see `plan/OLD-BRANCHES-MARKED-2026-11-25.md` and the 378 result). Re-merging the branch commits would re-apply old code, so they stay out.

## Evidence

- `git merge-base --is-ancestor` checked for every package in the table above: all true.
- `python tests/run_all.py` on the release tip `a2cfb22` from a clean worktree: 303/303 steps passed, wrapped with `tools/progress_beat.py --lab <scratch> --worker opencode --pkg 436 --wrap`.
- No protected file was edited by this report; the report and the DECISION line are on `r1/pkg-436-report` (gate pending).
