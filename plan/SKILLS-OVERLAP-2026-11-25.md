# T-141 skills overlap audit (analysis only, 2026-11-25)

Scope: the groups named in T-141. No skill was changed. Each skill already carries a
"When not to use" line that points to its neighbours, so the boundaries are explicit.
Source: user-level-skills/<name>/SKILL.md (frontmatter and body read).

## Decision table

| Group | Skill | Job (one line) | Decision | Reason |
|---|---|---|---|---|
| Testing | tester | Automated repeatable checks: device-graph simulation, Verse asserts, session probe | KEEP | Machine evidence, no human. Different input and output from the other two. |
| Testing | playtester | Observed human playtest, step script, reactions | KEEP | Produces raw observations; names tester as the automated sibling. |
| Testing | playtest-report | Turns playtest notes into severity-ranked findings with proof step | KEEP | Post-processing of playtester output. Pipeline: tester -> playtester -> playtest-report. Not merged: report also accepts notes from other sources. |
| Testing | tester (name) | Name is close to playtester | RENAME (optional, deferred) | Rename to `uefn-auto-test` only if confusion is seen; cost is a skill-id change in agents and docs. Default: leave, keep cross-links. |
| Motion | motion-audit-plan | Whole-project audit, writes fix plans | KEEP | Widest scope, writes plans. |
| Motion | motion-review | Review of one screen or change, verdict | KEEP | Narrow scope, verdict BLOCK/APPROVE. Scope (project vs one change) separates it from audit-plan. |
| Motion | motion-performance | Frame-drop diagnosis with measurement | KEEP | Different question (cost, not craft). |
| Motion | motion-vocabulary | Names an effect, maps to UEFN surface | KEEP | Glossary lookup, no review; no overlap. |
| Motion | motion-audit-plan + motion-review | Steps 2-5 (frequency map, categories, ingredients) share wording | MERGE (text only) | Extract the shared checks into one reference file read by both; keep both skills and triggers. No id change. |
| Asset | asset-audit | Project-wide inventory: naming, orphans, references | KEEP | Whole project, read-only plan. |
| Asset | asset-optimization | Per-asset budget check before import | KEEP | One asset, verdict pass/fix/reject. |
| Asset | asset-authoring | Create and export 3D assets | KEEP | Producer, not checker. Step 7 repeats the budget list: replace with a pointer to asset-optimization. |
| Asset | asset-optimization + uefn-asset-budget | Same budget topic, two ids (uefn-asset-budget is outside the T-141 list) | MERGE (needs diff first) | If bodies state the same budget, keep asset-optimization as survivor and leave a redirect line in uefn-asset-budget. Not diffed in this package. |
| Design | balance-check | Numbers: dominant options, progression, rewards | KEEP | Quantitative; names economy-sim and game-feel-uefn as neighbours. |
| Design | game-design-review | Cross-discipline triage of one idea or doc | KEEP, add pointers | Steps 2-4 (numbers) -> balance-check; steps 6 and 8 (feel, sound) -> game-feel-uefn / camera-audio-uefn. |
| Design | review-all-gdds | Cross-document consistency, conflict matrix | KEEP | Multi-document; already says to use game-design-review for one document. |

## Summary

- Keep: all 13 skills in scope. No removal.
- Rename: 0 required; 1 optional (tester), deferred.
- Merge: 0 skill ids merged now. 2 candidates: (1) motion-audit-plan + motion-review shared text into one reference file; (2) asset-optimization + uefn-asset-budget, one survivor with a redirect line.
- Pointer-only text fixes: asset-authoring step 7, game-design-review steps 2-4, 6, 8.

## Follow-up (planner decides)

- The T-141 row also asks to apply merges and write docs/SKILLS-AUDIT.md; this package is analysis only, so that and the redirects are a separate task. Gate for it: test_skills_integrity and check_tiers green.
- One open fact: diff of uefn-asset-budget vs asset-optimization.
