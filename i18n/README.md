# Translations (i18n)

English is the source of truth. A translation is a copy that says the same thing; it never changes a rule, a command or a number.

## Layout
- `i18n/glossary.json`: `keep` (names that are never translated: commands, files, tools, product names) and `terms` (the wording per language; an empty value means the official term is not known yet, so do not guess).
- `i18n/<code>/<path>`: one folder per language, codes `it`, `es-419`, `pt-BR`, `fr`, `de`, `ja`, `ru`, `zh-Hans`. The path inside is the path of the English source, for example `i18n/it/docs/manual/faq.md` translates `docs/manual/faq.md`. UI texts are JSON with the same keys as `i18n/en/*.json`.
- Check: `python tools/i18n_check.py --all` (all languages) or `python tools/i18n_check.py <translated> <source>`.

## File header
Markdown, first lines: `<!-- i18n: lang=it source=docs/manual/faq.md reviewed=no -->`. JSON: a top key `"_i18n": {"lang": "it", "source": "...", "reviewed": "no"}`. Set `reviewed=yes` only after a native speaker read it.

## Rules
1. Same placeholders (`{name}`, `%s`), same code blocks, same links, same number of headings, same JSON keys.
2. Terms in `keep` stay as written. First use of a glossary term: the translation, then the English term in parentheses.
3. Headings of templates that tools read (GAME-SPEC, ROADMAP, BUGS, STATUS) stay in English; translate the text under them.
4. Messages that tests or tools parse stay in English.
5. Length: the checker warns over 1.6 times the English (2.2 for `ja`, `zh-Hans`); shorten, buttons break first.

## Tone
- it: friendly, "tu". es-419: neutral Latin American, "tu". pt-BR: friendly, "voce". fr: "vous", clear and short. de: "du", direct. ja: polite (desu/masu). ru: "vy". zh-Hans: plain and polite.

## Correct a translation
Edit the file, run the checker, set `reviewed=no` again until someone reads it.
