# Skills trace

Where each useful item from the analysed sources went: the skill or file that carries it, or the reason it was not taken.
Sources use neutral labels (see docs/SOURCE-AUDIT.md); real names stay in private notes under plan/.

Decision values: `taken`, `not-taken`, `deferred`. Carrier is `skill:<name>` (must exist in user-level-skills), `file:<path>` (must exist in the repo) or `-` (only for not-taken and deferred). Rows are checked by `python tools/check_skills_trace.py`.

| Analysis | Source | Item | Decision | Carrier | Reason |
|---|---|---|---|---|---|
| analisi2 | S2-token-tool | Loop and cost detection idea for a product-manager routine | taken | file:plan.json | Idea only, written independently as the PM routine task; no code copied |
| analisi2 | S2-model-catalogue | Public model catalogue with cache and backup copy | deferred | file:docs/HOW-TO-HYBRID.md | Listed as a router v2 leftover, not built yet |
| analisi2 | S2-agent-cli | Terminal agent client integration | taken | file:docs/OPENCODE-INTEGRATION.md | Integration page written for the kit |
| analisi3 | S3-studio-template | Balance outliers and degenerate strategies | taken | skill:balance-check | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Art production rules before asset generation | taken | skill:art-bible | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Project asset naming, budget and orphan audit | taken | skill:asset-audit | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Promised design versus built content | taken | skill:content-audit | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Structured playtest report with severity | taken | skill:playtest-report | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Long session leak and fatigue protocol | taken | skill:soak-test | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Cheat, save and network exposure check | taken | skill:security-audit | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | End to end loop validation | taken | skill:vertical-slice | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Cross document contradiction review | taken | skill:review-all-gdds | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Throw-away prototype with proceed, pivot or kill | taken | skill:prototype | Rewritten from scratch for UEFN; no text copied |
| analisi3 | S3-studio-template | Mechanic lookup by id and dependency | not-taken | - | The mechanics dataset stays a consultation source, not a skill |
| analisi3 | S3-studio-template | Heavy multi-agent team orchestration and repo-specific processes | not-taken | - | Too heavy and tied to other engines; the kit has its own team |
| analisi3 | S3-ui-guide | Web and native UI rules (24 commands, 62 rules) | not-taken | - | Web and native UI, not game; transferable ideas already covered elsewhere |
| analisi3 | S3-mechanics-dataset | 223 mechanics JSON files with typed relations | not-taken | - | Lookup material, no skill to import; stays outside the kit |
| analisi3 | S3-editor-toolkit | Editor automation capability map (level health, arenas, Verse bridge, quirks) | taken | skill:uefn-editor-automation | Original mapping, no code; copyleft source so nothing was copied |
| analisi3 | S3-visual-polish | Web visual polishing skill | not-taken | - | Web only, no Verse or UEFN content |
| analisi3 | S3-design-reference | Game-design review checklist (hit stop, rewards, onboarding, difficulty) | taken | skill:game-design-review | Principles rewritten; source has no licence so nothing was copied |
| analisi1 | S1-routing-set | Free-model routing, fallback and local router ideas | taken | file:docs/HOW-TO-HYBRID.md | Router modes and automatic provider fallback described for the kit; no code copied; evidence plan.json T-016 |
| analisi1 | S1-token-reduction-set | Token reduction and use without a paid subscription | taken | file:docs/MCP-PARALLEL-FREE.md | Free parallel lanes plan; evidence plan.json T-017 |
| analisi1 | S1-routing-set | Per-source analysis notes for routing and token projects | deferred | - | no kit item yet: analysis notes live only in private notes, not in the repo |
| analisi4 | S4-harness-guide | Whole repo | deferred | - | no kit item yet: no analysis record in the repo, so nothing can be traced; decision is written when the analysis runs |
| analisi4 | S4-loop-kit | Whole repo | deferred | - | no kit item yet: no analysis record in the repo, so nothing can be traced; decision is written when the analysis runs |
| analisi4 | S4-code-quality-scanner | Whole repo | deferred | - | no kit item yet: no analysis record in the repo, so nothing can be traced; decision is written when the analysis runs |
| analisi4 | S4-gamedev-skill-list | Whole repo | deferred | - | no kit item yet: no analysis record in the repo, so nothing can be traced; decision is written when the analysis runs |
| analisi5 | S5-motion-skills | Decide if a transition should exist, its purpose and curve | taken | skill:ui-motion-decisions | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Strict review of implemented motion | taken | skill:motion-review | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Diagnose animation frame drops | taken | skill:motion-performance | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Read-only motion audit of a whole interface | taken | skill:motion-audit-plan | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Worst-case data stress test of a screen | taken | skill:ui-stress-test | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Vague effect description to the right term | taken | skill:motion-vocabulary | Rewritten from scratch in English for UEFN |
| analisi5 | S5-motion-skills | Library, framework and platform specific guides and UI prototyping | not-taken | - | Not applicable to UEFN; prototyping is duplicated by an existing skill |
| analisi5 | S5-skill-harness-tool | Deterministic skill harness and redaction patterns | taken | file:project-template/Claude/hooks/skills_lib.py | Ideas adapted with notice in THIRD-PARTY-NOTICES.md |
| extra | S0-pilot-app | Skeletal animation workflow | taken | skill:animation | Written from scratch from the pilot app catalog |
| extra | S0-pilot-app | Localization workflow | taken | skill:localization | Written from scratch from the pilot app catalog |
| extra | S0-pilot-app | Scene graph entities and prefabs | taken | skill:scenegraph | Written from scratch from the pilot app catalog |
| extra | S0-pilot-app | Duplicates of existing kit skills (datatables, leveldesign, materials, pcg, logs) | not-taken | - | Already carried by existing kit skills |
| extra | S0-pilot-app | Account, store and app-specific panels | not-taken | - | Source-available or proprietary licence and app specific |

Gaps: the four sources of analisi4 have no analysis record in the repo (`no kit item yet`); they stay `deferred` so the gap is visible, not hidden. Row acceptance for those four is therefore only partly met.
