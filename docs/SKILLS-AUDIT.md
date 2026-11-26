# Skills overlap audit (T-141, written by T-229 / pkg-422, 2026-11-26)

Source: plan/SKILLS-OVERLAP-2026-11-25.md, re-checked against user-level-skills/ in this release: all 14 skills named below exist with a SKILL.md. No skill was removed, renamed or merged by this audit; every merge candidate is a text-only change decided later by the planner (gate: test_skills_integrity and check_tiers green).

| Group | Skills | Decision | Pointer / note |
|---|---|---|---|
| Testing | tester, playtester, playtest-report | KEEP all three | Pipeline tester (automated) -> playtester (human) -> playtest-report (findings). Each has a "When not to use" line to its neighbours. Optional rename of `tester` to `uefn-auto-test` deferred until confusion is seen. |
| Motion | motion-audit-plan, motion-review, motion-performance, motion-vocabulary | KEEP all four | Scope separates them: project audit, one change, frame cost, glossary. Candidate (text only): move the shared checks of audit-plan and review into one reference file read by both; ids and triggers stay. |
| Asset | asset-audit, asset-optimization, asset-authoring | KEEP all three | Audit = whole project, optimization = one asset before import, authoring = producer. Fix (text only): asset-authoring step 7 points to asset-optimization instead of repeating the budget list. |
| Asset (outside the row list) | asset-optimization, uefn-asset-budget | KEEP both for now, merge deferred | Diffed in this audit: both state the same budget gate (scale, triangles, one material, textures, collision, test). uefn-asset-budget carries the full numbers; asset-optimization is the shorter result-first version. If merged later, asset-optimization survives and uefn-asset-budget keeps a one-line redirect. |
| Design | balance-check, game-design-review, review-all-gdds | KEEP all three | balance-check = numbers, game-design-review = one idea or document, review-all-gdds = cross-document. Fix (text only): game-design-review steps 2-4 point to balance-check, steps 6 and 8 to game-feel-uefn and camera-audio-uefn. |

Totals: 14 skills checked, 0 removed, 0 renamed, 2 merge candidates (text only), 3 pointer fixes (text only). No skill is removed without a pointer.
