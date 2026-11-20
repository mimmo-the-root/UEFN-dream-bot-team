---
name: localization
description: Localizes UEFN islands: project settings, Export Localization PO files, auto and manual translation, L10N asset folders, and Verse or UMG text that can actually be translated. Use when an island ships in more than one language or when UI copy must survive republishing.
---

# UEFN text localization

## Result

Every player-facing string has one source of truth and a stable key. Translators work on exported PO files, not on assets in the level. Re-exporting after a change updates only the changed strings, and a private build proves the chosen language before the island is published.

## When to use

- The island ships in two or more languages.
- A HUD, widget or canvas message is written by Verse and must be translated.
- A republish changed copy and the team needs to know which PO entries moved.

**When not to use:** renaming internal assets or folders that players never see, fixing a typo in a single hard-coded dev log, or localizing an image that should be replaced by a different asset (use `fab-product` for listing assets).

## Workflow

1. Turn on project localization and set the source language before writing new copy.
2. Make every player-facing string a localizable text object or a keyed entry. Never concatenate translated fragments at runtime.
3. Export Localization to get the PO files. Hand those to the translation step; do not edit generated files by hand after a merge.
4. Run auto translation where allowed, then manually review the strings that change gameplay meaning: objectives, instructions, errors and timers.
5. Put localized assets in their L10N folders. Keep the source asset untouched as the fallback.
6. Re-export after copy changes and diff the PO entries. Empty or missing values are blockers, not warnings.
7. Build a Private Version in the target language and read the screen in a real client.
8. Keep numbers, units and player names out of translation keys; format them at display time.

## Errors (symptom, cause, remedy)

- **PO export is empty:** strings were written as plain literals with no localization binding. Bind them first.
- **Translated text reverts after republish:** generated files were edited directly. Change the source string and re-export.
- **Broken sentence order:** fragments were concatenated. Use one full string with placeholders.
- **Missing glyphs in client:** font does not cover the target language. Add or verify the font asset in the L10N build.
- **Private build shows source language:** language setting was not applied to that build. Rebuild and check on the client, not in the editor.

## See also

`verse`, `uefn-ui-widgets`, `game-ui-designer`, `uefn-private-publish`, `fab-product`
