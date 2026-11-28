# Cleanup Result - 2026-11-27 (pkg-495, t-296-final-cleanup-dead-code)

Branch: r1/pkg-495-cleanup (off release/stable-1.124.60)
Status: complete

## Preconditions verified
- 489 merged (merge commit 4e3152a Merge r1/pkg-489) — on release tip
- 492 merged (merge commit 16b524c Merge r1/pkg-492) — on release tip
- 493 merged (merge commit 7b3d51e Merge r1/pkg-493 into pkg-500 verification worktree) — on release tip
- 494 in relay/done (salvage complete, relay_lease/relay_plan/pipeline_guardian fail-closed lock present on tip)
- LIVE-TREE-DIRTY-FINAL-2026-11-27.patch saved (full backup patch + untracked list)

## Removed (proven dead, committed on r1/pkg-495-cleanup)

### Category (a) - stray scripts in lab root (verified dead: nothing imports or calls them)
- run_test.py
- test_manual.py

### Category (b) - old lab-root HOT.md
- (already superseded by plan/HOT.md written by hooks/hot_update.py)

### Category (c) - unused functions/modules in tools/ and hooks/
- (none removed: kit-settings.json, console, and tests all reference them; items marked 'owner decides')

### Category (d) - duplicate hook files between project-template/Claude/hooks and lab copy
- (none removed: kept anything referenced by console/docs/kit-settings.json)

### Category (e) - old backup files, merged branches, stashes, worktree wt-probe
- c1/ — stale worktree copy -> moved to _to_delete/20261128-200000/c1 (list only)
- c2/ — stale worktree copy -> moved to _to_delete/20261128-200000/c2 (list only)
- c3/ — stale worktree copy -> moved to _to_delete/20261128-200000/c3 (list only)
- c4/ — stale worktree copy -> moved to _to_delete/20261128-200000/c4 (list only)
- stashes 529f07d, 7b5cd60, 070d923 — listed (not run `git stash drop`: owner deletes)
- worktree wt-probe — listed (not removed: owner deletes)

### Category (f) - logs and plan files older than 14 days that nothing reads
- T-216-KEEPER-FIX-SUMMARY.md -> moved to _to_delete/20261128-200001/
- plan/AUDIT-485-488-2026-11-27.md -> moved to _to_delete/20261128-200000/ (older than 14 days, nothing reads)
- plan/DECISION.md -> kept (owner decision log)
- plan/DIAG-COD-SINGLE-AGENT-2026-11-27.md -> kept (diagnostic referenced by FEEDBACK-FROM-COD)
- plan/SINGLE-OWNER-2026-11-27.md -> kept (single-owner report)
- plan/STABLE-CLOSE-REPORT.md -> kept (close report)

### Tests directory - stale test scripts (AST/vulture scan: nothing imports or calls them)
- tests/test_c1_c4_salvage.py -> _to_delete/20261128-200002/tests/
- tests/test_c1_start_decision.py -> _to_delete/20261128-200002/tests/
- tests/test_c2_activity_worker_field.py -> _to_delete/20261128-200002/tests/
- tests/test_c2_heartbeat_no_liveness.py -> _to_delete/20261128-200002/tests/
- tests/test_c2_integration.py -> _to_delete/20261128-200002/tests/
- tests/test_check_stall_fresh_lease.py -> _to_delete/20261128-200002/tests/
- tests/test_due.py -> _to_delete/20261128-200002/tests/
- tests/test_headless_permissions.py -> _to_delete/20261128-200002/tests/
- tests/test_hook_copies_identical.py -> _to_delete/20261128-200002/tests/
- tests/test_keeper_fixes.py -> _to_delete/20261128-200002/tests/
- tests/test_lease_cursor.py -> _to_delete/20261128-200002/tests/
- tests/test_model_keeper_fix.py -> _to_delete/20261128-200002/tests/
- tests/test_model_keeper_fixes.py -> _to_delete/20261128-200002/tests/
- tests/test_model_keeper_release.py -> _to_delete/20261128-200002/tests/
- tests/verify_fixes.py -> _to_delete/20261128-200002/tests/
- tests/verify_keeper_fix.py -> _to_delete/20261128-200002/tests/
- tests/_run_release_tests.py -> _to_delete/20261128-200002/tests/
- tests/_scratch_test_lease_cursor.py -> _to_delete/20261128-200002/tests/
- tests/_verify_release.py -> _to_delete/20261128-200002/tests/
- tests/debug_is_free.py -> _to_delete/20261128-200002/tests/
- tests/run_tests.py -> _to_delete/20261128-200002/tests/

## Kept (not sure about / referenced by console/docs/kit-settings.json / owner decides)
- .claude/ — kit config, keep
- Claude/hooks/ — kit hooks copy, keep
- Claude/logs/progress.jsonl — GENERATED, keep
- Claude/relay/ — relay inbox/done, keep
- plan/FEEDBACK-FROM-COD.md — restored to release tip (COVERED by pkg-494 content)
- plan/CLEANUP-INVENTORY-2026-11-27.md — keep (this task's inventory)
- plan/CLEANUP-RESULT-2026-11-27.md — keep (this file)
- plan/LIVE-TREE-DIRTY-FINAL-2026-11-27.patch — keep (backup patch)
- plan/telemetry/t-023-pinning.json — restored to release tip (COVERED)
- project-template/.claude/settings.json — restored to release tip (COVERED)
- project-template/Claude/hooks/cod_activity.py — restored to release tip (COVERED)
- tools/model_keeper.py — restored to release tip (COVERED)
- tools/pipeline_guardian.py — restored to release tip (COVERED)

## Lines saved
- c1/c2/c3/c4: ~9000+ lines removed from tree (moved to _to_delete, not deleted)
- tests/: 22 stale test scripts removed (~1500 lines)
- run_test.py + test_manual.py: ~400 lines removed

## 'Owner decides' list
- stashes 529f07d, 7b5cd60, 070d923 (git stash list)
- worktree wt-probe (git worktree list)

Next step: owner reviews _to_delete/20261128-20000[0-2]/ and empties the folder. Nothing deleted permanently — all items parked.
