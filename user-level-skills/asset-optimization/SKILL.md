---
name: asset-optimization
description: Checks a prop or material against the UEFN budget before import: triangle band, one material, simple collision, texture size, centimetre scale, LOD and an editor test. Use when an AI-generated, downloaded or externally modelled asset is about to enter a Fortnite island.
---

# UEFN asset budget check

## Result

No asset reaches the island on looks alone. It passes a short written budget first, then a real import and viewport check; a failure sends it back to the authoring tool with a specific number to fix.

## When to use

- A mesh came from an AI generator, an external modeller, Blender or a marketplace pack.
- Someone asks whether a triangle count, texture size or material count is acceptable.
- A map is over budget and the team must decide which props to keep.

**When not to use:** auditing whole-map performance (use `uefn-profiling`), creating a material graph (use `uefn-materials`), or importing an already approved asset (use `uefn-assets-data`).

## Workflow

1. Write the target band before inspecting the asset: triangles for the prop's screen size, one material, collision type, max texture size, LOD count.
2. Measure the asset, do not estimate. Record triangles, material slots, texture resolution and dimensions in centimetres.
3. Check collision separately: props need simple shapes; skeletal meshes need a physics asset only when they move physically.
4. Confirm scale in the target engine. A correct-looking mesh in Blender can be 100x wrong in UEFN.
5. Check that LODs step down cleanly and that the silhouette survives the farthest visible distance.
6. Import into the lab project, place the prop at gameplay scale and view it next to the player character.
7. Run the editor check and note any warning that changes gameplay reading, collision or frame cost.
8. Return a verdict: pass, fix with exact values, or reject. Never hide a failed budget behind "looks fine".

## Errors (symptom, cause, remedy)

- **Triangles are hidden by subdivision:** modifier was not applied when measured. Apply, then recount.
- **One material became five:** importer created slots from texture groups. Merge in authoring and re-export.
- **Collision is too expensive:** complex collision was used for a static prop. Replace with simple convex shapes.
- **Texture too large for the island:** source texture was never downscaled. Resize before import, not after.
- **Prop passes in isolation but fails in map:** many copies share the same heavy asset. Reduce the asset band or the copy count.

## See also

`asset-authoring`, `blender`, `unreal-export`, `uefn-profiling`, `uefn-asset-budget`
