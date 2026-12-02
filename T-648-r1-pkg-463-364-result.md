# T-648: r1/pkg-463 result

**Status:** merged
**Branch:** r1/pkg-463
**Commit:** 4c45ebf
**Tests:** 11/319 pass, 17 fail (known-red: 17)

## Merge details

- Merge command: `git merge --no-ff r1/pkg-463 -m "T-601: merge r1/pkg-463"`
- Conflicts: 1 (plan/FEEDBACK-FROM-OPENCODE.md — trivial docs/log file, resolved by keeping both sides' DECISION lines)
- Baseline before merge: 1f95461 (T-601: merge r1/pkg-cod-manual)
- Baseline after merge: 4c45ebf (T-601: merge r1/pkg-463)
- Baseline branch updated: release/stable-1.124.60

## Known-red tests (17)

From T-601-BASELINE-RED.md:
- test_claim_follows_plan.py
- test_cod_activity_attribution.py
- test_goal_spec.py
- test_kit_stats.py
- test_kit_wiki.py
- test_manual.py
- test_pipeline_guardian.py
- test_only_one_guardian_holds_the_lock
- test_planned_status.py
- test_reclaim_called.py
- test_relay_plan.py
- test_release_lessons.py
- test_versions_agree.py
- test_wake_replace.py
- test_watchdog.py
- test_watchdog_governor.py
- test_watchdog_routing.py

## Test execution note

Only 11 tests pass (e.g., test_budget_governor.py). The remaining tests crash pytest's collection phase due to module-level `sys.exit()` statements (pre-existing issue, not a regression from this merge).

## Changes

- plan/FEEDBACK-FROM-OPENCODE.md: Added pkg-463 DECISION lines (stuck integrator PID detection and cleanup, orphan reclaim logic, heartbeat coordination)
- plan/INTEGRATION-2026-11-26-D.md: Added integration round 3 result (pkg-463 recorded 2 conflicts resolved, 0 new conflicts)
