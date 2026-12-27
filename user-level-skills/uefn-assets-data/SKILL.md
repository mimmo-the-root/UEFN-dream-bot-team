---
name: uefn-assets-data
description: Create, search, copy, move, delete and tag assets, and work with DataTable and CurveTable via MCP in the lab. Verified recipes in recipes.json.
last_reviewed: 2026-10-16
sources: [original]
---

# uefn-assets-data

Sources: `Claude/docs/mcp/assets.md`, entry B2 of `SKILLS-PROPOSAL.md`, `recipes.json`.
Cross-cutting skills to always follow: `uefn-mcp-lab-guard` e `uefn-create-use-remove-one-script` (create, use, remove in ONE script).

## Rules
- Paths always in GUID form: `{lab}` = `/<guid>/<progetto>` (e.g. `/09e4e8d3-.../root_example_lab`). Never `/root_example_lab/...`.
- AssetTools: package path (without `.Name`); DataTable/CurveTable: `{"refPath":"<pkg>.<Name>"}`; `diff`: plain strings.
- The guard is not bypassed: a refusal is reported. If a recipe fails: exact error and STOP.
- `add_rows`, `set_rows`, `remove_rows` return null: re-read (`get_rows`/`list_rows`) to confirm.
- `find_assets` always with a filter (current builds: `{"filter":{"folderPath":..,"name":..,"assetType":..,"maxResults":20}}`). Read the schema before the call: without arguments ~120 MB.

## Verified recipes
Toolset: `editor_toolset.toolsets.asset.AssetTools`, `editor_toolset.toolsets.data_table.DataTableTools`, `editor_toolset.toolsets.curve_table.CurveTableTools`.
Assets:
1. `create_folder {"path":"{lab}/Assets_X"}`
2. `find_assets {"filter":{"folderPath":"{lab}/Assets_X","assetType":{"refPath":"/Script/Engine.DataTable"},"bRecursive":true}}`
3. `exists {"path":..}`, `get_asset_class {"assetPath":..}`, `get_asset_tags`, `is_dirty`, `get_dependencies`, `get_referencers`, `load_asset`, `reload_asset` (discards unsaved changes), `list_folders {"rootPath":..,"bRecursive":false}`
4. `duplicate {"path":..,"newPath":..}` (false if it exists), `move {"path":..,"newPath":..}`, `delete {"path":..}` (folder included)
5. `update_metadata_tags {"assetPath":..,"setTags":{"MyTag":"v1"}}` poi `get_metadata_tags` (metadata is NOT the registry tags of the `tags` filter).

DataTable:
6. `search_row_structs {"structName":"*Table*"}`; `create {"folderPath":"{lab}/Assets_X","assetName":"DT_X","schema":{"refPath":"/Script/GameplayTags.GameplayTagTableRow"}}` -> refPath `{dt}`
7. `get_schema`, `add_rows {"dataTable":{"refPath":"{dt}"},"rowNames":["RowA","RowB"]}`, `set_rows {..,"values":"{\"RowA\":{\"devComment\":\"hello\"}}"}` (JSON TEXT, existing row), `get_rows {..,"rowNames":["RowA"]}`, `list_rows`, `rename_rows {..,"renames":{"RowA":"RowAA"}}`, `remove_rows`, `diff {"oldAssetPath":..,"newAssetPath":..}`

CurveTable:
8. `create {"folderPath":..,"assetName":"CT_X"}` (already has a `Curve` row); `add_row {"curveTable":{"refPath":"{ct}"},"rowName":"Speed","defaultValue":1.0}`; `set_keys {..,"keys":[{"time":0,"value":0},{"time":1,"value":10}]}`; `add_key {..,"key":{"time":5.0,"value":9.0}}`; `get_keys`, `list_rows`, `rename_row {..,"rowName":"Speed","newRowName":"Velocity"}`, `remove_row`, `diff`.

Cleanup: `AssetTools/delete {path:"{lab}/Assets_X"}`.

## To try (not verified)
- `DataTableTools/import_file`, `CurveTableTools/import_file`: guard-refused (disk path). Do not bypass.
- `AssetTools/update_metadata_tags` con `removeTags`: rejected (3 attempts); no known way to remove a tag except deleting the asset.
- `AssetTools/exists` right after `delete`: unreliable as proof of deletion (unverified).
- `find_assets` without filters, `ListTags`: deliberately not run (120 MB / 2.8 MB).

## Don't
`find_assets` without filters; import from disk; treating null as success; writing outside the lab folder.
