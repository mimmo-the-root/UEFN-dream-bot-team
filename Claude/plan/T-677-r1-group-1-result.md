# T-677 r1 group-1 consolidation result

**Date:** 2026-12-03
**Agent:** cod
**Branch:** r1/reconcile-2026-11-30-rec
**Result:** GREEN (all 6 branches merged, no new failures)

## Branches merged

1. r1/pkg-321 (commit 689d945) - router, telemetry, guardian
2. r1/pkg-513 (commit c4dfee9) - MCP battery manifests
3. r1/pkg-473 (commit 16a070f) - CHANGELOG/whats-new integration
4. r1/pkg-483 (commit 700f960) - OpenCode feedback integration
5. r1/pkg-476 (commit 9a2bf2e → 5d729a9) - ROADMAP T-274 feedback
6. r1/pkg-455 (commit 7414fd7) - Full integration batch

## Conflicts resolved

**CHANGELOG.md:** Union of descriptive HEAD entries and raw planner text from pkg-473; 82 duplicates dropped, 12 pkg-473-only tasks kept (T-128, T-129, T-136, T-140, T-142, T-144, T-157, T-158, T-159, T-160, T-162, T-165). Regenerated whats-new.json from updated CHANGELOG.md.

**plan/FEEDBACK-FROM-OPENCODE.md:** Union of 17 HEAD entries (pkg-471, pkg-478 x2, pkg-463 x4, pkg-483) + pkg-476 entry. Stripped stray conflict marker from pkg-476 merge.

**plan/INTEGRATION-2026-11-26-B.md:** Union of 42 HEAD lines + 25 pkg-455 lines.

**plan/INTEGRATION-2026-11-26-C.md:** Anonymised personal path `<USER_HOME>/.claude/agents/coder.md` (privacy_scan fix).

## Tests

**Result:** 307/323 steps passed, 16 failures

**Baseline known-red (16):**
- test_claim_follows_plan.py
- test_cod_activity_attribution.py
- test_goal_spec.py
- test_kit_stats.py
- test_kit_wiki.py
- test_manual.py
- test_pipeline_guardian.py
- test_planned_status.py
- test_reclaim_called.py
- test_relay_plan.py
- test_release_lessons.py
- test_versions_agree.py
- test_wake_replace.py
- test_watchdog.py
- test_watchdog_governor.py
- test_watchdog_routing.py

**New failures:** None (all 16 failures match baseline)

**Improvement:** test_console_skills_page.py now passes after catalog regeneration (was baseline marker, not a real failure).

## Files updated

- Claude/plan/T-601-PROGRESS.md (append 6 entries)
- Claude/plan/T-601-SKIPPED.md (no branches skipped)
- Claude/plan/T-601-BASELINE-RED.md (no changes)
- Claude/plan/RELEASE-BUILD.json (build 13 → 19, tip 6c604a6 → 7782f2f, result "green")
- Claude/logs/consolidation.jsonl (append 6 entries)
- Claude/plan/T-677-r1-group-1-result.md (this file)

## Release branch

`release/stable-1.124.60` now points to commit 7782f2f.

## Next

Group-2: r1/pkg-511-relay-after, r1/pkg-t070-win (per HOT.md).
