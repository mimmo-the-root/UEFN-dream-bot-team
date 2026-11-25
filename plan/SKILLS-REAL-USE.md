# Skills real use (T-146)

Run on the owner PC, UEFN open on the lab project root_ai_lab (declared disposable), by pkg-363. Probes create and remove in one go; the owner islands were not touched.

| Skill | Command tried | Result | Fix applied |
|---|---|---|---|
| scenegraph | EntityToolset CreateEntity (class `entity`), GetComponents, DeleteEntity, FindEntities | pass: entity created, only `transform_component_0`, deleted, FindEntities "zz_probe" returned [] | none |
| uefn-editor-automation | ProgrammaticToolset execute_tool_script: GetCurrentLevel + FindEntities (read only) | pass: script returned level and 1 entity | none |
| virtualpointer | VerseToolset Grep for TouchMapping, PointerSelect, PointerZoom | pass for the names: all three exist in Verse.digest (input_action over vector3). Touch emulation (step 8) not run: needs a player session | none |
| islandsettings | DeviceToolset ListDeviceAssets with `island` and `spawn` | fail on step 7 wording: no Island Settings device is listed; `PID_Device_PlayerSpawnPad` exists | step 7 corrected in user-level-skills/islandsettings/SKILL.md; re-read of the listing gives the same result, so the corrected text matches it |
| unreal-export | read StaticMeshToolset.ImportFile schema (no Blender here, no import run) | partial: import tool exists but has no scale argument and its material flags default to false | step 7 corrected in user-level-skills/unreal-export/SKILL.md; the Blender export and a real import are not run |

Not done: the corrected skills are in the kit repo only; copying them to the user skill folder is the kit sync, not this package. No two-player check, no Blender export.
