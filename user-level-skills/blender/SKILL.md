---
name: blender
description: Drives Blender through MCP for UEFN asset work: inspect the scene, run bpy operations, import and export FBX or glTF, set materials, UVs and collision, and route the many artistic sub-skills that depend on a clean Blender scene. Use when an asset or scene must be changed in Blender before it reaches UEFN.
---

# Blender discipline for UEFN

## Result

Every Blender action is scoped, reversible and aimed at one export. The scene stays clean enough that a later import, retopo or bake does not inherit hidden objects, wrong scale or stray materials.

## When to use

- A mesh, curve or armature must be created or edited via bpy.
- An FBX or glTF file must be prepared for UEFN import with correct axes and scale.
- One of the 90+ Blender artistic skills needs a starting scene and a verified export path.

**When not to use:** building a material directly in UEFN (use `uefn-materials`), placing the imported actor (use `uefn-level-devices`), or full character authoring inside Ducky Forge (use `forge`). License note: upstream Blender skills are MIT; this skill is an original workflow description, not a copy of their text or files.

## Workflow

1. State the output first: engine, asset type, triangle band and material count.
2. Inspect the active scene before running any script. Record selected objects, units and modifiers.
3. Work on a copy or a fresh scene for probes. Never leave throwaway cubes, cameras or lights in the export file.
4. Apply only the modifiers that must exist in the exported mesh; keep procedural ones out of the final file.
5. Clean UVs, normals and material slots before export. One material slot means one UEFN material unless a second one is justified.
6. Export with explicit axis, scale and apply-transform settings. Do not rely on the last operator defaults.
7. Re-import the exported file into the lab and check bounds, collision and shader before publishing the asset.
8. Save a scene snapshot when a later artistic step will depend on this state.

## Errors (symptom, cause, remedy)

- **Asset arrives rotated:** export axis settings differed from UEFN import settings. Fix both sides explicitly.
- **Asset arrives 100x too large:** unit scale was not applied. Set units to metres, export with correct scale, verify in centimetres.
- **Invisible geometry in UEFN:** modifier was not applied or normals face inward. Apply and recalculate.
- **Extra material slots appeared:** duplicate slots were left from an earlier iteration. Merge and remove unused slots.
- **Script changed the wrong object:** selection was assumed instead of inspected. Query the active object before each edit.

## See also

`forge`, `asset-optimization`, `unreal-export`, `uefn-materials`, `uefn-mcp-lab-guard`
