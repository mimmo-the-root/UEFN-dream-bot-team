---
name: art-bible
description: Defines the visual rules for a UEFN or Fortnite island before asset production: silhouette, palette, shape language, surface treatment, UI tone and acceptance criteria. Use when a team is about to generate or import many props, characters or screens and needs a shared standard.
---

# Art bible for an island

## Result

One short visual contract that every artist, generator and reviewer can apply without asking the director again. It states the intended read at gameplay distance, the palette and shape rules, what must stay consistent across asset types, and how to accept or reject a piece.

## When to use

- Many props or characters are about to be produced by different people or tools.
- AI-generated, marketplace and hand-made assets must look like they belong to the same island.
- A review keeps producing subjective notes like "this feels off" or "too shiny".

**When not to use:** checking whether one imported mesh fits its triangle and texture budget (use `asset-optimization` or `uefn-asset-budget`), designing a single HUD screen (use `game-ui-designer`), or writing marketing images (use `fortnite-thumbnail-pro`).

## Workflow

1. Write the gameplay read first: what must be recognizable in a split second at the real camera distance. This drives everything else.
2. Choose two or three shape families and say which one belongs to friendly, hostile and interactive objects.
3. Fix a small palette with roles: base, accent, warning, reward and background. State which colours are never used together.
4. Define surface treatment: roughness, wear, glow and transparency rules. Keep one rule for materials that block movement.
5. Set the character and prop scale relationship using the player as the reference, not an abstract unit.
6. State UI tone: font weight, panel density, icon style and how much of the screen the HUD may occupy.
7. Add three acceptance questions: readable at distance, consistent with shape and palette, affordable for the island budget.
8. Produce one reference board and one anti-reference board. Review new assets against both.
9. Read back the finished asset in the target level under the island's lighting, not in the authoring tool.
10. Update the bible only after a deliberate decision; do not change it silently to accept one late asset.

## Errors (symptom, cause, remedy)

- **Assets fight each other:** no shared shape or palette rule. Add the missing rule and re-review existing pieces.
- **Everything looks flat:** no contrast between playable surfaces and background. Define the role colours again.
- **AI-generated props feel foreign:** no anti-reference board. Add examples of what to avoid before regenerating.
- **Bible ignored by contributors:** it was too long to use. Cut it to a one-page contract with clear rejection criteria.
- **Good in preview, wrong in island:** review happened outside the level. Re-check under real lighting and camera distance.

## See also

`asset-optimization`, `asset-audit`, `game-ui-designer`, `uefn-materials`, `level-design-uefn`
