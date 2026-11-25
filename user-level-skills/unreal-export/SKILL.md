---
name: unreal-export
description: Exports Blender assets to Unreal and UEFN with the compatibility details that matter: UCX collision naming, LODs, sockets, skeletal meshes, material slots and a post-import check. Use when a model must leave Blender and land in the correct UEFN content folder without scale, collision or skeleton surprises.
---

# Blender to Unreal export

## Result

The exported file is already shaped for Unreal: axes and scale are explicit, collision uses the expected naming, sockets and bones keep their names, and the imported asset is verified in the lab before any island work continues.

## When to use

- A static mesh, skeletal mesh or animation is moving from Blender to UEFN or UE5.
- UCX collision, LODs or socket names must survive the round trip.
- An import failed with a scale, skeleton or material-slot error.

**When not to use:** creating the mesh in UEFN directly (use `uefn-level-devices`), judging whether the mesh is worth importing (use `asset-optimization`), or authoring in an integrated 3D tool (use `asset-authoring`).

## Workflow

1. Decide the asset class: static mesh, skeletal mesh or animation. The export options differ.
2. Apply transforms and set units before export. Record the intended centimetre size in the recipe.
3. For static meshes, create collision as separate meshes named `UCX_<MeshName>_##` and keep them simple.
4. For skeletal meshes, keep bone names stable, export the matching skeleton and include only the needed animations.
5. Add sockets in Blender with final names; renaming after import breaks Verse and Blueprint references.
6. Export one material slot per intended UEFN material. Merge unused slots before writing the FBX.
7. Import into the lab project with explicit import settings; do not accept auto-detected scale without checking. Through the MCP use `StaticMeshToolset.ImportFile` (FBX, OBJ, glTF): `bImportMaterials` and `bImportTextures` default to false and `bCombineMeshes` to true, and there is no scale argument, so check the bounds after import.
8. Open the asset, verify bounds, collision, sockets and LODs, then place one instance in a test level.

## Errors (symptom, cause, remedy)

- **No collision after import:** UCX names do not match the mesh name. Rename them exactly and re-export.
- **Skeleton mismatch:** bones were renamed or a different skeleton was imported. Keep names fixed and reuse the target skeleton.
- **Sockets missing:** sockets were added after export or renamed. Recreate with final names before export.
- **Mesh imports with 100x scale:** apply scale in Blender and verify import scale settings. Check dimensions in centimetres.
- **Material slots shift:** importer auto-created slots from groups. Clean slots in Blender and disable auto material creation.

## See also

`blender`, `asset-authoring`, `asset-optimization`, `animation`, `uefn-physics-mesh`
