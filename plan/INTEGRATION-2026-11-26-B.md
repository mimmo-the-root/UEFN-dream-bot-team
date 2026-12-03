# Integration 2026-11-26 B (pkg-436)

Target: `release/stable-1.124.60`. Verified release tip: `a2cfb2276e6c`.
Method: `tools/integrate.py --batch 5 --min-pkg 411 --lab <project Claude folder>`, own branches `r1/pkg-436`, `r1/pkg-436-420`, `r1/pkg-436-415`, `r1/pkg-436-411`; no force, push, tag, version bump or publish. Long commands used `tools/progress_beat.py --wrap` with a scratch `--lab`, so no relay mailbox folder or heartbeat was touched.

## Branches now in the release

| Branch | Branch sha | Entered with | Note |
| --- | --- | --- | --- |
| r1/pkg-411 | 6f63a2d2f | 8566593 (Merge r1/pkg-436-411) | Red before this pass (flaky preflight); merged on `r1/pkg-436-411` (2d2888f) after the retry fix. |
| r1/pkg-415 | 2b3a574a4 | d1c229d (Merge r1/pkg-436-415) | Partial result; manual chapter conflict resolved on `r1/pkg-436-415` (4c7ae4f). |
| r1/pkg-416 | e4a105fd6 | cd700d2 | Already in the release; verified by merge-base. |
| r1/pkg-417 | b1f08a48b | b2d9732 | Already in the release; verified by merge-base. |
| r1/pkg-420 | a7b2833f7 | acf3745 (Merge r1/pkg-436-420) | Done result; flaky-test conflicts resolved on `r1/pkg-436-420` (56c627d). |
| r1/pkg-421 | 5cef0da7b | b8ddc22 | Already in the release; verified by merge-base. |
| r1/pkg-422 | 1c0651228 | 71c8858 | Already in the release; verified by merge-base. |
| r1/pkg-423 | 2b29beec3 | 725a2d7 | Contains code; entered earlier with the 410 batch. |
| r1/pkg-424 | a83a79754 | a146b76 | Already in the release; verified by merge-base. |
| r1/pkg-425 | 56de6f1de | 0b910a0 | Already in the release; verified by merge-base. |
| r1/pkg-436 | 9c91026 | e227c6a | This package's DECISION line; merge-base true. |
| r1/pkg-436-420 | 56c627d28 | acf3745 | Conflict resolution for pkg-420. |
| r1/pkg-436-415 | 4c7ae4f1e | d1c229d | Conflict resolution for pkg-415. |
| r1/pkg-436-411 | 2d2888f60 | 8566593 | Clean merge of pkg-411 on top of the retry fix. |

All rows pass `git merge-base --is-ancestor <branch> release/stable-1.124.60`. Packages 419, 428 and 429 arrived in the release while this package ran and were kept.

## Stayed red / left out

- No in-scope branch stayed red: the three red branches (411, 415, 420) were resolved and entered the release.
- `r1/pkg-438` (183af11c9): add/add conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and the architecture page; `r1/pkg-439` (f4f7e9e9d): conflict in `tools/orchestrate.py`, a protected file this package may not edit; `r1/pkg-442` (8e66d71c7) and `r1/pkg-443` (178492006): add/add conflict in `plan/FEEDBACK-FROM-OPENCODE.md`. All four were skipped by `integrate.py` as `already failed at this tip`; their outbox results have green tests but no explicit Done/Partial status, so they are left for the next integration package.
- Older branches `r1/pkg-302` (de6ed2d12, still running), `r1/pkg-314` (7781623bf), `r1/pkg-316` (7f8e7013e), `r1/pkg-320` (97e1061de), `r1/pkg-321` (511659a2c) and `r1/pkg-392-364` (1123f02ca, conflict in protected `tools/watchdog.py`) are not ancestors of the release. Their work was handled by hand in earlier releases; re-merging old commits would re-apply stale code.

## Evidence

- `python tools/integrate.py --repo C:/UEFNDreamTeamBot/.par/436 --target release/stable-1.124.60 --lab <project Claude folder> --batch 5 --min-pkg 411 --json`: exit 0; results for 438, 439, 443 and 442 are `skipped / already failed at this tip`. The merges of this package's branches are the `Merge r1/pkg-436*` commits listed above, made by the auto-integrate runs that held the lock when our first run found `integrate: another run is active`.
- Acceptance command on a clean worktree at the release tip: `python tests/run_all.py` -> `303/303 steps passed`, exit 0. The live working tree contains an untracked `tests/test_never_paid_guarantee.py` from another worker (303/304 there); it is not part of the release tip.

## Remaining manual

Planner gate only. The out-of-scope branches above need a later integration package; a parallel `r1/pkg-436-report` branch holds a similar report and was not merged here.

Agent file used: `coder.md` (`~/.claude/agents/coder.md`).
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
- `git merge-base --is-ancestor` checked for every package in the table above: all true.
- `python tests/run_all.py` on the release tip `a2cfb22` from a clean worktree: 303/303 steps passed, wrapped with `tools/progress_beat.py --lab <scratch> --worker opencode --pkg 436 --wrap`.
- No protected file was edited by this report; the report and the DECISION line are on `r1/pkg-436-report` (gate pending).
