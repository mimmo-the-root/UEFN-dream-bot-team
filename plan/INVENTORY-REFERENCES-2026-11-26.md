# Inventory of external credits and references (pkg-483 / T-285)

Analysis-only report. No kit file was changed. Personal identifiers are written as `***anonymized***`; project names are kept so the inventory stays actionable. Account handles and copyright-holder names were used verbatim in the scans but are redacted in this report.

## Scope and method

- Branch: `r1/pkg-483`; release tip verified: `1d41a0e945cc7dc83acb4b665f174f65799d9935`.
- Package read from `C:/UEFN_Progetti/root_ai_lab/Content/Claude/relay/done/483-t-285-credits-references-inventory.md` (the `running/` copy was not present).
- External names were built from current and historical `analisi-*` / `ANALISI-*` catalog titles, git history (`732396e`, `b033852`, `8031789`, `fd4fe81`) and the encoded deny list in `tools/name_scan.py`.
- Search keys included: `Ducky`, `UEFN-Ducky`, `DuckyOS`, `tigerless-labs`, `autoharness`, `uefn-mcp-server`, `***anonymized***` (account handle for `uefn-mcp-server`), `freellmapi`, `claude-code-router`, `OmniRoute`, `RouteLLM`, `free-claude-code`, `UEFN-TOOLBELT`, `CL4R1T4S`, `Impeccable`, `awesome-gamedev`, `***anonymized***` (account handle in an old catalog title), `opencode scan`, `Rodin`, `Tripo`, `Meshy`, `Midjourney`, `Flux`, `Ideogram`, `Claude-Code-Game-Studios`, `Open Game Mechanics Dataset`, `Unslop`.
- Phrase keys included `credit`, `adapted`, `based on`, `inspired by`, `ported from`, `derived from`, `thanks to`, `third-party`, `licence/license`, `notice`, `copyright`, `from scratch`, `no code copied`, `no text copied`.
- `python tools/name_scan.py "C:/UEFNDreamTeamBot/.par/483"` reported 24 deny-list terms, 1193 files scanned, 0 hits, plus licence exceptions for `autoharness`, `claude-code-router`, `free-claude-code`, `freellmapi`, `OmniRoute`, `RouteLLM`, `uefn-mcp-server`.
- The guard skips `plan/`, so `plan/skills-catalog/UEFN-Ducky-main.md` was checked separately. It is a 323-line internal catalog in which the analysed project name appears throughout; it is inventoried at file level, not repeated line by line.

## Inventory

`Licence flag` = owner must check before deleting, because the text may be required by a licence or may be the notice that points to such a text.

| # | File:line | Matched text (redacted) | Category | Proposed action | Licence flag |
|---:|---|---|---|---|---|
| 1 | `THIRD-PARTY-NOTICES.md:3` | `autoharness` heading | credit line | keep because notice is required | yes |
| 2 | `THIRD-PARTY-NOTICES.md:5-6` | `tigerless-labs/autoharness` and project URL | credit line | keep because notice is required | yes |
| 3 | `THIRD-PARTY-NOTICES.md:9` | redaction rule patterns adapted from `autoharness` | credit line | keep because notice is required | yes |
| 4 | `THIRD-PARTY-NOTICES.md:12-34` | full MIT text for `autoharness`, including `Copyright (c) 2026 ***anonymized***` | credit line | keep because notice is required | yes |
| 5 | `THIRD-PARTY-NOTICES.md:36` | `uefn-mcp-server` heading | credit line | keep because notice is required | yes |
| 6 | `THIRD-PARTY-NOTICES.md:38` | adapted from an open-source editor bridge | comparison text | reword neutrally only if the notice pointer stays | yes |
| 7 | `THIRD-PARTY-NOTICES.md:39` | `https://github.com/***anonymized***/uefn-mcp-server`, MIT | credit line | keep because notice is required | yes |
| 8 | `THIRD-PARTY-NOTICES.md:44` | written from scratch after studying the editor bridge | comparison text | reword neutrally only if the notice pointer stays | yes |
| 9 | `THIRD-PARTY-NOTICES.md:46` | `freellmapi`, `Copyright (c) 2026 ***anonymized***`, MIT, project URL | credit line | keep because notice is required | yes |
| 10 | `THIRD-PARTY-NOTICES.md:47` | `claude-code-router`, `Copyright (c) 2025 ***anonymized***`, MIT, project URL | credit line | keep because notice is required | yes |
| 11 | `THIRD-PARTY-NOTICES.md:48` | `OmniRoute`, `Copyright (c) 2026 ***anonymized***`, MIT, project URL | credit line | keep because notice is required | yes |
| 12 | `THIRD-PARTY-NOTICES.md:50` | MIT permission text for the router sources | credit line | keep because notice is required | yes |
| 13 | `THIRD-PARTY-NOTICES.md:52` | ideas only: `RouteLLM` (Apache-2.0, LMSYS) and `free-claude-code` (AGPL-3.0, `***anonymized***`) | credit line | keep because notice records the licence boundary | yes |
| 14 | `plan/KIT-LICENSE-REVIEW.md:15` | `autoharness`, `uefn-mcp-server`, three MIT router projects | internal analysis document | keep because internal | yes |
| 15 | `plan/KIT-LICENSE-REVIEW.md:16` | `RouteLLM`, `free-claude-code`, `docs/SOURCE-AUDIT.md` | internal analysis document | keep because internal | yes |
| 16 | `plan/KIT-LICENSE-REVIEW.md:17-18` | source gaps and Fab guide idea-only note | internal analysis document | keep because internal | yes |
| 17 | `plan/KIT-LICENSE-REVIEW.md:23-24` | add notice when adapting; ask owner for unknown/AGPL/Apache | internal analysis document | keep because internal | yes |
| 18 | `plan/KIT-LICENSE-REVIEW.md:29` | statement that this review changes no notice files | internal analysis document | keep because internal | no |
| 19 | `plan/skills-catalog/UEFN-Ducky-main.md` (file name) | catalog named for the analysed app | file name | move analysis docs out of published kit | yes |
| 20 | `plan/skills-catalog/UEFN-Ducky-main.md:1-323` | project name and project-specific artefact names throughout | internal analysis document | move analysis docs out of published kit | yes |
| 21 | `plan/skills-catalog/UEFN-Ducky-main.md:10,13-14` | source-available licence and attribution restrictions | internal analysis document | move analysis docs out of published kit | yes |
| 22 | `plan/skills-catalog/analisi3.md:1,5-16` | anonymized title plus licence-by-source notes including AGPL credit obligation | internal analysis document | move analysis docs out of published kit | yes |
| 23 | `plan/skills-catalog/analisi3.md:55,59-64` | source notes and validation references | internal analysis document | move analysis docs out of published kit | no |
| 24 | `plan/skills-catalog/analisi5.md:1,5-6,50,54-55,59-64` | anonymized title, MIT note, source notes | internal analysis document | move analysis docs out of published kit | yes |
| 25 | `plan/skills-catalog/desktop-app-installed.md:1,5,14` | source-available licence note | internal analysis document | move analysis docs out of published kit | yes |
| 26 | `plan/skills-catalog/desktop-app-pilot.md:1,5,8` | source-available restrictions, no copied provenance | internal analysis document | move analysis docs out of published kit | yes |
| 27 | `plan/skills-catalog/design-reference-source.md:1,5-8` | no licence file; third-party copyright warning | internal analysis document | move analysis docs out of published kit | yes |
| 28 | `docs/SOURCE-AUDIT.md:1,3,5` | source checks; names live only in private notes | internal analysis document | move analysis docs out of published kit | no |
| 29 | `docs/SOURCE-AUDIT.md:7-15` | Source A: AGPL-3.0, mandatory visible credit, no copied code/docs | credit line | reword neutrally or move analysis docs out of published kit | yes |
| 30 | `docs/SOURCE-AUDIT.md:17-27` | Source B: Apache-2.0 name, no full text, no copied skill text | credit line | reword neutrally or move analysis docs out of published kit | yes |
| 31 | `docs/SOURCE-AUDIT.md:29-37` | Source C: licences not quoted, nothing copied | comparison text | move analysis docs out of published kit | no |
| 32 | `docs/SOURCE-AUDIT.md:39-49` | Source D: AGPL-3.0 ideas-only source and notice pointer | credit line | reword neutrally or move analysis docs out of published kit | yes |
| 33 | `docs/SOURCE-AUDIT.md:51-59` | Source E: licence unknown, schemas only | comparison text | move analysis docs out of published kit | no |
| 34 | `docs/SOURCE-AUDIT.md:63` | repo scan note is not a third-party source | internal analysis document | keep because internal | no |
| 35 | `docs/SKILLS-TRACE.md:1,3-6,8-51` | neutral source labels; real names stay in private notes; rewritten/no text copied | internal analysis document | move analysis docs out of published kit | yes |
| 36 | `docs/manual/about.md:23` | third-party notices pointer | credit line | keep because notice pointer is required | yes |
| 37 | `docs/manual/mcp-engine.md:108` | follows an open-source editor bridge idea; licence credit in notices | comparison text | reword neutrally only if the notice pointer stays | yes |
| 38 | `docs/PHILOSOPHY.md:62` | other projects read; adapted things named in third-party notices | comparison text | reword neutrally only if the notice pointer stays | yes |
| 39 | `docs/manual/how-the-kit-thinks.md:62` | same adapted-from-others paragraph | comparison text | reword neutrally only if the notice pointer stays | yes |
| 40 | `project-template/Claude/hooks/manual/about.html:66` | generated copy of the third-party notices pointer | credit line | keep because notice pointer is required | yes |
| 41 | `project-template/Claude/hooks/manual/mcp-engine.html:104` | generated editor-bridge comparison line | comparison text | reword neutrally only if the notice pointer stays | yes |
| 42 | `project-template/Claude/hooks/manual/how-the-kit-thinks.html:82` | generated adapted-from-others paragraph | comparison text | reword neutrally only if the notice pointer stays | yes |
| 43 | `second-brain-template/wiki/kit/about.md:31` | wiki copy of the third-party notices pointer | credit line | keep because notice pointer is required | yes |
| 44 | `second-brain-template/wiki/kit/mcp-engine.md:114` | wiki editor-bridge comparison line | comparison text | reword neutrally only if the notice pointer stays | yes |
| 45 | `second-brain-template/wiki/kit/how-the-kit-thinks.md:64` | wiki adapted-from-others paragraph | comparison text | reword neutrally only if the notice pointer stays | yes |
| 46 | `CHANGELOG.md:45` | source licences and reading coverage recorded | credit line | keep because it records a licence decision | yes |
| 47 | `CHANGELOG.md:188` | detection pattern adapted under MIT, see notices | credit line | keep because notice pointer is required | yes |
| 48 | `CHANGELOG.md:339` | subscription-ladder pattern from an MIT project | credit line | keep because notice pointer is required | yes |
| 49 | `CHANGELOG.md:350` | router ideas and logic adapted from earlier MIT projects | credit line | keep because notice pointer is required | yes |
| 50 | `CHANGELOG.md:371` | material graph layout prompt adapted from Epic's note | comparison text | reword neutrally | no |
| 51 | `CHANGELOG.md:1334` | validator/redaction adapted under MIT | credit line | keep because notice pointer is required | yes |
| 52 | `project-template/Claude/reference/whats-new.json:1745` | optional third-party `caveman` plugin | credit line | keep because internal release history | no |
| 53 | `project-template/Claude/reference/whats-new.json:1996` | generated copy of `skills_lib.py` MIT adaptation note | credit line | keep because notice pointer is required | yes |
| 54 | `project-template/Claude/hooks/skills_lib.py:32-33` | design ideas adapted from a licensed third-party project (MIT) | code comment | keep because notice pointer is required | yes |
| 55 | `project-template/Claude/hooks/skills_lib.py:241` | secret/PII rules adapted from licensed third-party pattern | code comment | keep because notice pointer is required | yes |
| 56 | `project-template/Claude/hooks/uefn_session.py:3` | ported/trimmed from MIT editor bridge | code comment | keep because notice pointer is required | yes |
| 57 | `user-level-hooks/dream_router.py:11` | ideas and logic rewritten; licences and credits in notices | code comment | keep because notice pointer is required | yes |
| 58 | `user-level-hooks/dream_router.py:1322` | licensed third-party pattern, see notices | code comment | keep because notice pointer is required | yes |
| 59 | `user-level-hooks/dream_router.py:1944` | ideas and licences in notices | code comment | keep because notice pointer is required | yes |
| 60 | `project-template/Claude/hooks/recipe_screen.py:103` | credits block at top of a file may hold links | code comment | keep because internal rule, not an external-project credit | no |
| 61 | `tools/name_scan.py:14-21` | encoded deny list of external names | code file | keep because internal guard; do not edit in this package | yes |
| 62 | `CODE_OF_CONDUCT.md:117,121` | adapted from Contributor Covenant; inspired by Mozilla guidelines | credit line | keep because notice is required | yes |
| 63 | `LICENSE:3` | `Copyright (c) 2026 ***anonymized***` | credit line | keep because kit's own MIT notice | yes |
| 64 | `THIRD-PARTY-NOTICES.md` (file name) | notice file itself | file name | keep because notice file is required | yes |
| 65 | `plan/KIT-LICENSE-REVIEW.md` (file name) | internal licence review | file name | move analysis docs out of published kit | yes |
| 66 | `docs/SOURCE-AUDIT.md`, `docs/SKILLS-TRACE.md` (file names) | internal source analysis in published docs | file name | move analysis docs out of published kit | yes |
| 67 | `tests/test_fab_clean_cycle.py:57` | third-party content declared in `third_party.md` | credit line | keep because internal test fixture | no |

## Historical-only occurrences

These are not in the current tree; they survive in git history and should not be rewritten by this package.

| Commit:path | Matched text (redacted) | Category | Proposed action | Licence flag |
|---|---|---|---|---|
| `732396e:plan/skills-catalog/analisi3.md` | `Claude-Code-Game-Studios` / `***anonymized***` studio name | internal analysis document | keep because internal history | yes |
| `732396e:plan/skills-catalog/analisi3.md` | `Impeccable` (Apache-2.0) | internal analysis document | keep because internal history | yes |
| `732396e:plan/skills-catalog/analisi3.md` | `Open Game Mechanics Dataset` | internal analysis document | keep because internal history | no |
| `732396e:plan/skills-catalog/analisi3.md` | `UEFN-TOOLBELT` (AGPL-3.0) | internal analysis document | keep because internal history | yes |
| `732396e:plan/skills-catalog/analisi3.md` | `Unslop` | internal analysis document | keep because internal history | no |
| `fd4fe81^:plan/skills-catalog/***anonymized***-skill-main.md:1` | old catalog title | file name | keep because internal history | no |
| `06e43d1:plan/skills-catalog/UEFN-Ducky-installed.md:1` | old catalog title | file name | keep because internal history | yes |
| `f22eb71`, `8b80c49`: `UEFN-Ducky-main.md:1` | old catalog title | file name | keep because internal history | yes |

## Exclusions checked

- `credit` used for account balance, model quota, HTTP 402, badges, "Credits" UI tabs and delivery-document placeholders is not an external-project credit; no action.
- "Thanks" on the What's new page is generic community acknowledgement, not a `thanks to <project>` source reference; no action.
- Epic, GitHub, Mozilla and own-repository URLs are not external analysed projects, except where they carry a licence notice; those rows are already listed.
- `docs/manual/about.md:11-17` and `second-brain-template/wiki/kit/about.md:19-25` contain personal profile URLs; they are own/community links, outside this task, and are not reproduced here.

## Owner decision

`OpenCode DECISION: pkg-483 licence-required notices in THIRD-PARTY-NOTICES.md and the code comments that point to them cannot be simply deleted without an owner legal check. This report flags every such row, proposes neutral rewording only where the notice can stay, and changes no kit file.`

## Acceptance evidence

- analysis-only: no `tools/`, hook, config, test, docs, README or other kit file changed; only this report and the decision line in `plan/FEEDBACK-FROM-OPENCODE.md` are staged.
- `python tools/name_scan.py "C:/UEFNDreamTeamBot/.par/483"`: 1193 files, 0 hits, licence exceptions listed above.
- explicit name/URL scan: current tree occurrences are in `THIRD-PARTY-NOTICES.md`, `plan/KIT-LICENSE-REVIEW.md`, `plan/skills-catalog/UEFN-Ducky-main.md` (file-level row) and historical analyses; rows above cover them.
- phrase scan: `credit`, `adapted`, `based on`, `inspired by`, `ported from`, `derived from`, `thanks to`, `third-party`, licence/notice and copyright lines covered in rows 1-67; account-credit and UI-credit false positives excluded above.
- `python tools/privacy_scan.py "C:/UEFNDreamTeamBot/.par/483"`: `privacy_scan: clean`.
