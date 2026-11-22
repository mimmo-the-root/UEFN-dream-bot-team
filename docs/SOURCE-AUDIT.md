# Source checks before using analysis results (T-043)

Evidence below is quoted from files in this repo or from commits already in this repo; nothing was fetched.
LICENSE lines quote the licence text where it exists, otherwise the exact repo evidence for the gap.

## UEFN-TOOLBELT

LICENSE:

> "The upstream project is AGPL-3.0 with a mandatory visible credit; this skill is an original mapping, not copied code or documentation."

Evidence: `1238b57` (skill file, later removed), `732396e` (`plan/skills-catalog/analisi3.md`). MIT/AGPL note: the T-043 title records the doubt, but no MIT licence text for this source exists in the repo; repo evidence says AGPL-3.0, so it is treated as AGPL.
Coverage: upstream totals recorded as 147 Python files, 79 tool modules and 362 tools; files read not recorded in the repo — capability-level reading only.
Not copied: no upstream Python code or documentation; the capability map was written from scratch and the required credit stays with the source.

## impeccable

LICENSE:

> "## 2. Impeccable — Apache-2.0"

> "26 `SKILL.md`: 22 copie harness-specific di `impeccable` (`plugin/`, `cursor-plugin/` e 20 dotfolder) più 4 fixture sotto `tests/oracle/workspaces/ctx-pin/`; non sono 22 skill distinte."

Evidence: `732396e`, `plan/skills-catalog/analisi3.md`. The licence was named in the catalog, not quoted in full; no full licence text for this source is in the repo.
Coverage: 26 `SKILL.md` counted (22 harness copies plus 4 fixtures); files read not recorded in the repo; source not selected.
Not copied: no skill text, command list or deterministic rules; only the judgement that the transferable ideas are already covered elsewhere.

## awesome-gamedev

LICENSE:

> "impeccable and awesome-gamedev licences not quoted"

Evidence: `plan.json:1388`, T-043 title. No licence file or licence name for this source is in the repo, so no licence is claimed here.
Coverage: not scanned — no file counts in the repo.
Not copied: nothing; no licence claim and no code from this source.

## free-claude-code

LICENSE:

> "Ideas only, no code:"

> "free-claude-code (AGPL-3.0"

Evidence: `THIRD-PARTY-NOTICES.md:52`; also `user-level-hooks/dream_router.py:1796`: "Ideas from free-claude-code (AGPL, ideas only) and freellmapi (MIT)". `CHANGELOG.md:166` once labels an idea MIT; the notice says AGPL-3.0, which is the controlling repo evidence.
Coverage: not scanned — ideas only; no file count in the repo.
Not copied: no code copied; only the idea of shortening a safety check, implemented independently.

## CL4R1T4S

LICENSE:

> "CL4R1T4S unknown = schemas only"

Evidence: `plan.json:1388`, T-043 title. The licence is unknown in the repo; no licence text or name is claimed.
Coverage: not scanned — schemas only.
Not copied: no source code; schemas only, with no licence claim.

## opencode scan

LICENSE: not applicable — this is the repo's own scan note, not a third-party source.

> "opencode scan read 16 of about 6,600 files"

Evidence: `plan.json:1388`, T-043 title.
Coverage: 16 / about 6,600 files (about 0.24%).
Not copied: nothing; the scan was a sample, so its results are not a full-repository verdict.

Result: Copied AGPL code: none. No web fetches were used for this audit.
