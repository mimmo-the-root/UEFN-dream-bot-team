# Translations (i18n)

English is the source of truth. A translation is a copy that says the same thing; it never changes a rule, a command or a number.

## Layout
- `i18n/glossary.json`: `keep` (names that are never translated: commands, files, tools, product names) and `terms` (the wording per language; an empty value means the official term is not known yet, so do not guess).
- `i18n/<code>/<path>`: one folder per language, codes `it`, `es-419`, `pt-BR`, `fr`, `de`, `ja`, `ru`, `zh-Hans`, `ko`. The path inside is the path of the English source, for example `i18n/it/docs/manual/faq.md` translates `docs/manual/faq.md`. UI texts are JSON with the same keys as `i18n/en/*.json`.
- Check: `python tools/i18n_check.py --all` (all languages) or `python tools/i18n_check.py <translated> <source>`.

## File header
Markdown, first lines: `<!-- i18n: lang=it source=docs/manual/faq.md reviewed=no -->`. JSON: a top key `"_i18n": {"lang": "it", "source": "...", "reviewed": "no"}`. Set `reviewed=yes` only after a native speaker read it.

## Static text of the console pages (`data-i18n`)
A console page keeps its English text in the HTML. To make a text translatable, mark its element:

- `data-i18n="key"`: the text inside the element.
- `data-i18n-title="key"`: its `title` attribute.
- `data-i18n-placeholder="key"`: its `placeholder` attribute.

Keep the English `title` or `placeholder` next to the marker: without it there is nothing to replace.

The language is `console.language` in the settings (`en`, `it`, `es-419`, `pt-BR`, `fr`, `de`, `ja`, `ru`, `zh-Hans` or `ko`; the project file wins over the global one). When it is not `en`, both console servers replace the marked text while serving the page, with the value of the key in `i18n/<lang>/console.<page>.json`. `<page>` is the file name without `.html` and without the `agent-console-` or `console-` prefix: `agent-console-stats.html` reads `console.stats.json`, `console-review.html` reads `console.review.json`, `agent-console.html` reads `console.agent-console.json`. In a project the catalogs are read from `Claude/i18n/`; in the kit folder also from `i18n/`.

- The catalog is flat: `{"key": "text"}`. Values are escaped, so a catalog cannot add markup.
- English, a missing catalog or a missing key: the page stays as written.
- `data-i18n` works only on an element that holds plain text. One with child elements or comments inside stays English: put the marker on the inner elements (wrap loose text in a `<span>`).
- Comments, `<script>` and `<style>` blocks are never touched. Text that a script writes into the page is covered only when the script reads it from a `<script type="application/json" data-i18n-json>` block of `{"key": "English"}`: the server replaces each value the catalog has.

## Rules
1. Same placeholders (`{name}`, `%s`), same code blocks, same links, same number of headings, same JSON keys.
2. Terms in `keep` stay as written. First use of a glossary term: the translation, then the English term in parentheses.
3. Headings of templates that tools read (GAME-SPEC, ROADMAP, BUGS, STATUS) stay in English; translate the text under them.
4. Messages that tests or tools parse stay in English.
5. Length: the checker warns over 1.6 times the English (2.2 for `ja`, `zh-Hans`); shorten, buttons break first.
6. Visible text is English by default. Any other language comes from the catalogs in `i18n/<code>/`. `python tools/i18n_lint.py` warns (warning level, exit 0) about console text that is written in a page without a `data-i18n` marker.

## Tone
- it: friendly, "tu". es-419: neutral Latin American, "tu". pt-BR: friendly, "voce". fr: "vous", clear and short. de: "du", direct. ja: polite (desu/masu). ru: "vy". zh-Hans: plain and polite.

## Correct a translation
Edit the file, run the checker, set `reviewed=no` again until someone reads it.

## Which free model translated which language (hint, 2026-12-23)
A hint for the next run, not a rule: the free model lists change daily. Measured with the translation probe (`tools/model_translate.py`, four lines per language, scored 0 to 4) on 2026-12-23:
- ja: `gemini/models/gemini-3.1-flash-lite` 4 of 4 (then `upstage/solar-mini-4-5-free` 4 of 4).
- zh-Hans: `upstage/solar-mini-4-5-free` 4 of 4 (then `openrouter/free` 4 of 4; gemini-3.1-flash-lite scored 3).
- fr, it, es-419: `gemini/models/gemini-3.1-flash-lite` 4 of 4 (solar 4 of 4 for fr and it).
- `openrouter/free` returned empty text for fr, it and es-419: do not use it for those.
The redo of 2026-12-23 kept the old file whenever the checker or the back-translation gate failed; see `Claude/relay/outbox/784-results.md` for the counts.
