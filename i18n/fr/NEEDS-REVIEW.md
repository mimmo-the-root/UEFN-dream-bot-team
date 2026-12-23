# NEEDS-REVIEW (fr) — T-768

Status: **the second pass was not run.** The back-translation to English with a second model
has not been done, so no file is confirmed to keep its meaning. Every file here is still
"machine translated, corrections welcome". This page lists what a reviewer should read first.

Checked so far (PROVEN, `python tools/i18n_check.py` on each fr file): 0 errors, 0 warnings.
Table cells of the manual pages were compared by script against English (numbers and names: equal).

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
