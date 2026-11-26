---
name: asset-authoring
description: Creates and ships 3D assets with an integrated Blender-based authoring engine: hard-surface, sculpt, retopo, UV, PBR, rig, animation, QA and export to UEFN, UE, Unity, Godot, Roblox or print. Use when an asset must be made or modified in an integrated authoring tool and then verified against a UEFN budget.
---

# Integrated 3D asset authoring

## Result

One recipe produces a reviewable asset: the mesh, its material, collision and a preview are created together and checked before export. The authoring tool stays a means to an end; the UEFN budget decides whether the result can enter the island.

## When to use

- A prop, weapon, creature or character must be modelled, sculpted or painted in an integrated 3D tool.
- A batch must be routed through modelling, rigging, animation and export steps.
- An existing mesh needs retopology, UVs, baked PBR maps or LODs before UEFN import.

**When not to use:** placing an asset already in the project (use `uefn-level-devices`), material-only work on an existing UEFN asset (use `uefn-materials`), or a Niagara effect (use `vfx`). This skill documents workflow only and does not redistribute upstream tooling.

## Workflow

1. Write the recipe before opening the tool: silhouette, triangle band, material count, collision type and output engine.
2. Choose the route: hard-surface, sculpt, procedural or retopo. Do not mix routes without a clear handoff.
3. Build one material per asset unless a second material changes gameplay reading. Keep texture sizes to the UEFN budget.
4. Add simple collision for props; use a physics asset only for skeletal meshes that need it.
5. Rig and animate only the parts that move. Bake the pose before export so the target engine needs no authoring dependency.
6. Render the look preview from a fixed angle and compare it with the recipe, not with a favourite reference.
7. Run the UEFN asset check with `asset-optimization` (triangles, material slot, collision, texture size, scale in centimetres, LOD); do not repeat its budget list here.
8. Export to the target engine, import into the lab, and open the asset in the level before marking it done.

## Errors (symptom, cause, remedy)

- **Mesh imports at the wrong size:** units were not converted to centimetres. Fix scale in the recipe before re-export.
- **Collision blocks the player incorrectly:** auto collision followed mesh cavities. Replace it with simple convex shapes.
- **Material count explodes:** each detail got its own slot. Merge into one material with masks.
- **Animation does not survive export:** pose was not baked or bones were renamed. Bake and keep names stable.
- **Preview looks right but island looks flat:** lighting differs. Recheck the asset in the target level, not only in the authoring preview.

## See also

`blender`, `asset-optimization`, `unreal-export`, `uefn-asset-budget`, `uefn-materials`
