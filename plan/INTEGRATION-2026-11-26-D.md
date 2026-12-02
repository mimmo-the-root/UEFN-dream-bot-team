# Integration 2026-11-26 D (pkg-463, OpenCode)

## Release ref
- before: e31ecb7910a7f53facfeae3afdc981c8d4930ea3
- after (final check 2026-11-26 16:21): 32956362c79aef4efe5075dbe278676c6a5ff0a7
- advanced: yes, by `tools/integrate.py` runs only; never pushed, tagged, bumped or published; live tree stayed on `release/stable-1.124.60`.

## Candidate check
- Dry run: `python tools/integrate.py --dry-run --repo C:/UEFNDreamTeamBot --target release/stable-1.124.60 --min-pkg 302 --batch 5`, then a real wrapped `--batch 5` run.
- Whitelist: branches with Done/Partial results and real code that were not already in the release. Explicitly excluded `r1/pkg-464` and `r1/pkg-465` (still running at pickup), `r1/pkg-459`, `r1/pkg-460`, `r1/pkg-461` (no branch and no result), NOFIT/blocked/empty results, and this package's own branch.
- Merge base: every whitelisted branch had a merge base already in the target; no force was used.
- Note: a second worker ran the same package in the same worktree at the same time and restarted the integrator several times; this worker did not start a competing run while its live lock was held.

## Branches in (in the final release history)
- r1/pkg-302 (6914c40), r1/pkg-429 (5fe683e), r1/pkg-432 (1350ba4), r1/pkg-433 (a06004b), r1/pkg-434 (78aa08f), r1/pkg-444 (b504142), r1/pkg-446 (9b2814f), r1/pkg-448 (0283e36), r1/pkg-451 (4e7d5a3), r1/pkg-453 (74c89fa), r1/pkg-456 (5c3313d), r1/pkg-457 (162d92e), r1/pkg-458 (de12d29).
- r1/pkg-436-411 merged earlier in the window (46ab9ba) and carried forward through the live-release merge.
- r1/pkg-435, r1/pkg-449, r1/pkg-454 were already ancestors of the release before this package.
- r1/pkg-465 and r1/pkg-468 were merged by other packages' integrators and are outside this package's whitelist.

## Branches red (with reason)
- r1/pkg-431: merge conflict in `tools/model_keeper.py`; not isolated here because the branch was already recorded red and no `r1/pkg-463-<n>` branch was needed by this worker.
- r1/pkg-455: suite failed 302/303, `test_heavy_guard.py` (`find_assets` with no filter is refused).
- r1/pkg-464: merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md`; explicitly excluded by this package and left alone.
- r1/pkg-314, r1/pkg-316, r1/pkg-320, r1/pkg-321, r1/pkg-392-364, r1/pkg-436-report, r1/pkg-438, r1/pkg-439, r1/pkg-442, r1/pkg-443, r1/pkg-450, r1/pkg-452: still unmerged at the final check; no integration was started against the live integrator lock.
- r1/pkg-455-436-report, r1/pkg-455-442, r1/pkg-455-450, r1/pkg-455-452, r1/pkg-463, r1/pkg-467, r1/pkg-469: branches created by other packages during the window, not in this package's whitelist.

## Suite on the tip
- `python tests/run_all.py` at 6b9dfe85cf307633f78d14cf66ada1cef30b76e4 (release tip at 16:12) in a disposable worktree: `309/309 steps passed`, exit 0.
- The tip advanced again at 16:20 by another package; the relay worker's final shared suite pass covers the last tip.
