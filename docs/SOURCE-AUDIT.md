# Source checks before using analysis results (T-043)

Evidence below is quoted from files in this repo or from commits already in this repo; nothing was fetched.
LICENSE lines quote the licence text where it exists, otherwise the exact repo evidence for the gap.
Source names live only in private analysis notes under plan/; shipped pages use neutral labels.

## Source A - editor tooling

LICENSE:

> "The upstream project is AGPL-3.0 with a mandatory visible credit; this skill is an original mapping, not copied code or documentation."

Evidence: `1238b57` (skill file, later removed), `732396e` (`plan/skills-catalog/analisi3.md`). MIT/AGPL note: the T-043 title records the doubt, but no MIT licence text for this source exists in the repo; repo evidence says AGPL-3.0, so it is treated as AGPL.
Coverage: upstream totals recorded as 147 Python files, 79 tool modules and 362 tools; files read not recorded in the repo — capability-level reading only.
Not copied: no upstream Python code or documentation; the capability map was written from scratch and the required credit stays with the source.

## Source B - skill harness

LICENSE:

> "Apache-2.0" — licence name recorded in the catalog; full licence text not quoted here.

> "26 `SKILL.md` files: 22 harness-specific copies plus 4 fixtures; not 26 distinct skills."

Evidence: `732396e`, `plan/skills-catalog/analisi3.md`. The licence was named in the catalog, not quoted in full; no full licence text for this source is in the repo.
Coverage: 26 `SKILL.md` counted (22 harness copies plus 4 fixtures); files read not recorded in the repo; source not selected.
Not copied: no skill text, command list or deterministic rules; only the judgement that the transferable ideas are already covered elsewhere.

## Source C - game project list

LICENSE:

> "licences not quoted"

Evidence: `plan.json:1388`, T-043 title. No licence file or licence name for this source is in the repo, so no licence is claimed here.
Coverage: not scanned — no file counts in the repo.
Not copied: nothing; no licence claim and no code from this source.

## Source D - local gateway ideas

LICENSE:

> "Ideas only, no code:"

> "AGPL-3.0" — controlling notice for the ideas-only source.

Evidence: `THIRD-PARTY-NOTICES.md:52`; also `user-level-hooks/dream_router.py:1796`: "Ideas from an AGPL project (ideas only) and an MIT project". `CHANGELOG.md:166` once labels an idea MIT; the notice says AGPL-3.0, which is the controlling repo evidence.
Coverage: not scanned — ideas only; no file count in the repo.
Not copied: no code copied; only the idea of shortening a safety check, implemented independently.

## Source E - schema-only reference

LICENSE:

> "unknown = schemas only"

Evidence: `plan.json:1388`, T-043 title. The licence is unknown in the repo; no licence text or name is claimed.
Coverage: not scanned — schemas only.
Not copied: no source code; schemas only, with no licence claim.

## Local scan

LICENSE: not applicable — this is the repo's own scan note, not a third-party source.

> "a local scan read 16 of about 6,600 files"

Evidence: `plan.json:1388`, T-043 title.
Coverage: 16 / about 6,600 files (about 0.24%).
Not copied: nothing; the scan was a sample, so its results are not a full-repository verdict.

Result: Copied AGPL code: none. No web fetches were used for this audit.
