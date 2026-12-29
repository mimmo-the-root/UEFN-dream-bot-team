# NEEDS-REVIEW (fr) — T-768

Status: **the second pass was not run.** The back-translation to English with a second model
has not been done, so no file is confirmed to keep its meaning. Every file here is still
"machine translated, corrections welcome". This page lists what a reviewer should read first.

Checked so far (PROVEN, `python tools/i18n_check.py` on each fr file): 0 errors, 0 warnings.
Table cells of the manual pages were compared by script against English (numbers and names: equal).

## Update of pkg-929 (2026-12-24): what was really compared

For each of these 10 files, the English source it was translated from (found by its `srcsha`) was
compared with the current English source. Only the lines that differ were translated or corrected:
`README.md` and, under `docs/manual/`, `fab-product-project.md`, `install.md`, `quick-start.md`,
`spending-fewer-tokens-with-mcp.md`, `the-console.md`, `the-second-brain.md`, `troubleshooting.md`,
`welcome.md`, `your-team.md`.

Also fixed while there: in `the-console.md` one sentence that was already in the older English and
missing in French (where the pipeline switches are). In `fab-product-project.md` the picture was already
there; only its description changed.

The rest of these files was **not** re-read against English, so other omissions of that kind may remain.
The source version in each header was written by hand (no `--stamp`).

## Sentences about keys, privacy, deleting or paying

Keys
- `docs/manual/free-models.md:26` — "Chacun vous donne une **clé API** : un long mot de passe…" (free accounts give a key; check the "no subscription" claim)
- `docs/manual/free-models.md:32` — NVIDIA: free use is "destiné à l'évaluation" (evaluation only); check the English wording
- `docs/manual/free-models.md:41` — Cloudflare: "le jeton seul suffit" and `ACCOUNT_ID:TOKEN`
- `docs/manual/free-models.md:35` — LLM7: "jeton gratuit, nécessaire depuis 2026"

Privacy
- `docs/manual/fab-product-project.md:26` — "Règle de confidentialité (RGPD)…" (GDPR wording: check the data-minimisation sentence)
- `docs/manual/community.md:28` — the automatic check on pull requests (filtering of instructions)
- `docs/manual/community.md:38` — `publish.ps1` takes the maintainer's private recipes (check "not kept private" is right)

Deleting
- `docs/manual/daily-work.md:84` — "Un fichier qui ne peut pas être supprimé est mis de côté, pas forcé" (a file that cannot be deleted is set aside, not forced)
- `console.json` `console.problems.tidy.worktrees` / `.pruned` — "supprimés : {n}" (counts of deleted items)
- `docs/manual/free-models.md:69` — `Claude/KEEPER-STOP` ("supprimez le fichier" to restart)

Paying
- `docs/manual/faq.md:12` — "Le kit est gratuit (licence MIT). Vous payez Claude lui-même…" (the kit is free; you pay Claude)
- `docs/manual/free-models.md:36` — DeepSeek "pas gratuit : environ 0,30 USD par million de jetons d'entrée" (price figure: check it)
- `docs/manual/free-models.md:41` — ZenMux "paiement à l'usage"
- `docs/manual/free-models.md:14-16` — routing modes: "Forfait payant seulement…" (paid plan only for…)
- `console.json` `console.settings.pipeline.subagents.help` — "Les workers payants peuvent lancer des aides…"

## Files with differing meaning
Not determined (second pass not run).

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, free-models, install; all of console.review.json and part of console.json (more than 60 strings; messages.json not read).

Rewritten: the Roadmap, Flow and Knowledge parts of the-console (older English page, found by comparing headings).

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), the fonts on screen, a native speaker. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## Update to the current English (2026-12-29)

Changed: README (badge label, MCP bullet, recipes table row, What's new up to v1.128.17), install (new section on protection rules), epic-ai-megajam, fab-product-project, how-the-kit-thinks, mcp-engine (two small points), messages.json (the strings still in English are now French). The other listed files were only restamped, after comparing the changed passages by sample.

Second pass: the new French passages were translated back into English by the same model that wrote them (not an independent reader) and compared for facts, numbers, negations and warnings. Fixed: a missing "no long error comes back" and "Skills page" instead of "Knowledge page" in mcp-engine.

Known open: in messages.json, some values passed in by the scripts stay in English (for example "would become" / "became" and "(dry run, nothing written)"). No native speaker has read the text.
