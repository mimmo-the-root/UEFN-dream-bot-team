# MCP open tests and the test battery design (T-184)

Built 2026-11-26 from existing documents and data only; no editor call was made for this page. Sources are named in every row so nothing has to be searched again.

Sources read: `Claude/_spike/mcp-map-43/DEEP-TESTS.md` and `tests.json` (deep test of 2026-11-03), `Claude/docs/BUGS.md`, `Claude/docs/ROADMAP.md` (open T rows), `Claude/docs/MCP-MAPPING-RESUME-PROMPT.md`, `Claude/docs/MCP-VALIDATION-PLAN-2026-11-17.md`, `data/mcp-tool-class.json` (branch r1/pkg-358) and the live read-only battery `plan/telemetry/mcp-battery-2026-11-26/` (branch r1/pkg-386).

## 1. Where we are in numbers

| What | Count | Source |
|---|---|---|
| Tools known in the live list | 807 | data/mcp-tool-class.json |
| read / scratch / write / dangerous | 358 / 75 / 336 / 38 | same |
| Read tools run once with no arguments | ok 69, needs arguments 253, skipped by name 20, error 10, not in live list 6 | mcp-battery-2026-11-26/_index.json |
| Deep test 2026-11-03 | 332 tried: 96 ok, 236 rejected for made-up arguments, 0 silent | DEEP-TESTS.md |
| Write, scratch and dangerous tools called | 0 of 449 | the battery says NOT RUN |
| Golden set re-run | 30 calls, 21 pass, 10 known rejects | the battery index |

So 69 of 358 read tools are proven with real answers; 253 only proved they are alive. Not one of the 449 other tools has been exercised with valid arguments in a documented battery.

## 2. The open items (nothing left out)

Risk: none = read only, low = scratch state only, medium = changes assets or the level, high = can lose work or touch the editor session. A fixture is what must exist before the test can run (section 4 says how it is built).

| Id | Open item | Source | Toolset | Risk | Fixture it needs | State |
|---|---|---|---|---|---|---|
| OT-01 | 253 read tools answered "needs arguments": alive, but never run with valid arguments (the 236 rejects of the 2026-11-03 deep test are the same family) | mcp-battery _index.json; DEEP-TESTS.md; T-180, T-185, T-186 | EditorToolset 84, animation_toolset 71, Niagara 27, UMG, MVVM, PCG, Physics, Verse, WidgetStaticAnalysis and others | none | the scratch level and assets of section 4; the argument format of each tool (T-180 probe) | Open; T-186 first half ran with {} |
| OT-02 | 10 read tools returned an error with no argument named; 9 of them because no sequence is open in Sequencer (get_outliner_tree, get_muted_nodes, get_locked_nodes, get_pinned_nodes, get_soloed_nodes, get_deactivated_nodes, get_outliner_paths, get_outliner_selection, get_selected_key_channels) plus InsightsToolset ListTargets | mcp-battery _index.json; DEEP-TESTS.md | animation_toolset, InsightsToolset | none | one level sequence opened in Sequencer; a running Insights target | Open |
| OT-03 | 6 read tools are in the old map but not in the live list: get_anim_mode_gizmo_scale, _hide_manips, _hierarchy, _local_spaces, _nulls, _only_rig_sel (they answered ok on 2026-11-03) | mcp-battery _index.json (missing); DEEP-TESTS.md | animation_toolset | none | none; needs a decision: drop them from the recipes or find the new name | Open, a version change |
| OT-04 | 20 read tools skipped by name because they capture, snapshot, render, open or start: GetAlphaStops, GetColorStops, GetOpenAssets, GetLocalPlayerState, Insights CanCapture/GetCaptureStatus/GetRecordedChannels/ListCaptures/ListSavedCaptures, Niagara GetRendererData/GetRendererSchema, and 9 animation_toolset reads (get_display_rate, get_playback_range, get_playback_speed, get_playhead_frame, get_track_display_name, has_section_start_frame, is_curve_editor_open, is_playback_range_locked, is_playing) | mcp-battery _index.json (skipped) | EditorToolset, InsightsToolset, NiagaraToolsets, animation_toolset, FortGameplayToolset | low | a sequence open, a play session for GetLocalPlayerState, a Niagara system with a renderer | Open |
| OT-05 | 336 write, 75 scratch and 38 dangerous tools never called; the server cuts its schema echo at about 200 characters so the arguments could not be learned | mcp-battery _index.json write_tools; T-186 second half; T-180 | all toolsets | medium to high (section 3) | a scratch level and a folder _MCPTest, then one tool at a time with a read-back and removal | Open; the whole of section 3 |
| OT-06 | Parameters of the main write tools are known only as names (Verse, Material, Niagara, PCG, UMG, VerseFields, animation); types and valid values are unknown | MCP-MAPPING-RESUME-PROMPT.md step 2 | Verse, Material, Niagara, PCG, UMG, VerseFields, animation_toolset | low (reading schemas) | none; read the schema per tool, write it to the recipes (T-180) | Open |
| OT-07 | About 103 results of the Entity, Material, Animation and Device agents were collected but not all saved in tests.json (the classifier timed out) | MCP-MAPPING-RESUME-PROMPT.md step 1; _spike/mcp-map-43/tests.json (5 top-level keys only) | ValkyrieToolset, MaterialToolset, animation_toolset, DeviceToolset | none | none; a saving job from the agent results | Open |
| OT-08 | Tools with no answer or blocked in the earlier test: Entity DeleteEntity, RemoveComponent, RenameEntity, ReparentEntity, SetComponentProperty (no answer, need a valid entity); Device AddEventBinding, RemoveEventBinding, SetClassicDeviceOption, SetDeviceProperty, PlaceDevice (blocked by the classifier, need the kit call path); 9 WidgetAnimation writes and open_sequence (no answer) | MCP-MAPPING-RESUME-PROMPT.md | ValkyrieToolset, ValkyrieFortniteToolset, WidgetAnimationToolset, animation_toolset | medium | an entity and a device in the scratch level; calls through the guarded kit wrapper only | Open |
| OT-09 | MaterialCostToolset GetCost fails: the Mali offline compiler path is not set in the Editor Preferences | MCP-MAPPING-RESUME-PROMPT.md | MaterialCostTools | none | a one-time editor setting by the owner | Open, owner step |
| OT-10 | QuestEditorAssistant tools answer "No quest is open in a Quest Editor"; EmporiumToolset (Fab) only checked with search | MCP-MAPPING-RESUME-PROMPT.md | QuestEditorAssistant, EmporiumToolset | low | a Quest asset open in its editor; a Fab library with one item (install is not tested) | Open |
| OT-11 | GameplayTagsToolset ListTags skipped because its answer is over 1 MB; SceneCaptureToolset ListViews is on the avoid list after the old editor stop | DEEP-TESTS.md (skipped_heavy, skipped_avoid); B-008 Closed (not reproducible) | GameplayTagsToolset, SceneCaptureToolset | medium | scratch level; a filtered call for ListTags; one ListViews with a liveness check | Open, avoided on purpose |
| OT-12 | T-011: scene-capture Capture and CaptureActiveEditorView in a throwaway project (suspect of the T-007 stop); folded into command 081 | ROADMAP T-011 (Out of scope, Later); B-008 | SceneCaptureToolset | medium | scratch level, one capture per call, editor liveness check after each | Later, owner decision 2026-11-03 |
| OT-13 | T-146: real use of five skills (editor automation, scenegraph, virtualpointer, island settings, unreal export) in a throwaway level; the integration run failed 245/248 | ROADMAP T-146; plan/SKILLS-REAL-USE.md | Editor, Valkyrie, Verse | medium | a throwaway level on the owner PC with UEFN open | In progress |
| OT-14 | T-172 and T-186 golden set: 10 known rejects remain in the 30-call set (21 pass); the set must be re-run at the end of every battery | ROADMAP T-172, T-186; battery index | several | none | none | Open as a standing check |
| OT-15 | Measured limits not yet known: the maximum parallel calls the editor accepts and the safe call rate | MCP-VALIDATION-PLAN-2026-11-17.md (report line "parallel limit: not yet") | all | medium | scratch level; read-only tools first | Open |
| OT-16 | T-168: do wildlife chickens count in the pen; proven only in a real playtest; not an MCP test but an open test | ROADMAP T-168 (Blocked, owner) | Verse game, not MCP | none | a real playtest with wildlife chickens | Blocked, owner |
| OT-17 | T-047: real-use check of the hybrid model (no separate run); not an MCP test | ROADMAP T-047 | none | none | normal owner work in Mixed mode | To do |

Closed and therefore not open: B-002 to B-005 (renamed arguments), B-006 and B-007 (fixtures and tag source, live calls ok 2026-11-22), B-008 (not reproducible), B-009 to B-011 (hooks), B-012, B-013.

## 3. Battery design per toolset

Order: 1 runs first. Rule of the order: no-argument reads, then reads that need only a project path, then tools that need the scratch fixtures, then tools that change editor state, then the heavy ones last. Never two agents on the editor at once; a liveness check (a cheap read such as GetCurrentLevel) runs after every 10 calls.

| Order | Toolset | Read | Scratch | Write | Dangerous | Reads still unproven | Risk | Fixture |
|---|---|---|---|---|---|---|---|---|
| 1 | AIAssistantEditor | 2 | 0 | 0 | 0 | 0 | none | none (no-argument reads, already ok) |
| 1 | ConsoleToolset | 3 | 1 | 0 | 0 | 1 | low (SetVerbosity is scratch editor state) | none; SetVerbosity must restore the old level |
| 1 | ToolsetRegistry | 2 | 0 | 2 | 0 | 1 | low (CreateSkill/UpdateSkill write) | none for reads; writes need a throwaway skill name |
| 2 | EditorToolset | 106 | 18 | 90 | 11 | 87 | medium: 90 write, 11 dangerous (Delete, Move, ReplaceActors, ExitEditor) | scratch level with 3 known actors (cube, light, device), one static mesh, one skeletal mesh, one material and instance, one data table, one curve table, one texture, one gradient atlas, all under /root_example_lab/_MCPTest/; never ExitEditor |
| 2 | GameplayTagsToolset | 4 | 0 | 0 | 0 | 4 | low | one tag source file name (DefaultGameplayTags.ini) and one existing tag; ListTags answers over 1 MB, keep it skipped or filtered |
| 3 | ValkyrieFortniteToolset | 12 | 0 | 5 | 5 | 7 | high for Session tools (StartSession, StartGame, PushChanges change editor state), medium for devices | one placed device in the scratch level; owner opt-in for any session start; never PushChanges on the real island |
| 3 | ValkyrieToolset | 11 | 0 | 12 | 2 | 7 | medium: 12 write, 2 dangerous (DeleteEntity, BreakPrefabInstance) | scratch level with one entity, one component, one prefab |
| 3 | VerseToolset | 4 | 0 | 4 | 3 | 4 | high: BuildAll, WriteFile, Delete, Move | a scratch Verse folder under the lab Content; build only the lab project |
| 4 | MVVMToolset | 12 | 1 | 13 | 1 | 12 | medium | the widget blueprint plus one view model asset |
| 4 | UMGToolSet | 8 | 4 | 9 | 5 | 5 | medium: 9 write, 5 dangerous (remove, replace, wrap) | one widget blueprint with a 3-widget tree in _MCPTest |
| 4 | VerseFieldsToolset | 2 | 0 | 5 | 0 | 1 | low | one Verse device and one widget blueprint in the scratch folder |
| 4 | WidgetAnimationToolset | 3 | 0 | 7 | 0 | 3 | low | the same widget blueprint plus one animation |
| 4 | WidgetStaticAnalysisToolset | 5 | 0 | 0 | 0 | 5 | none (read only) | the same widget blueprint |
| 5 | MetaSoundToolset | 1 | 0 | 7 | 0 | 1 | low | one MetaSound source in _MCPTest |
| 5 | NiagaraToolsets | 32 | 0 | 21 | 0 | 29 | medium: 21 write | one Niagara system with one emitter in _MCPTest; one actor using it |
| 5 | PCGToolset | 10 | 0 | 20 | 1 | 7 | medium: 20 write, RunPCGInstantGraph | one PCG graph in _MCPTest and one volume in the scratch level |
| 5 | PhysicsToolsets | 5 | 0 | 12 | 0 | 5 | low | one skeletal mesh and one physics asset in _MCPTest |
| 6 | animation_toolset | 111 | 37 | 123 | 8 | 95 | medium: 123 write, 37 scratch; 9 reads still error without an open sequence | one level sequence in _MCPTest opened in Sequencer, one binding, one track, one section; the 6 get_anim_mode_* reads are not in the live list |
| 6 | editor_toolset | 5 | 0 | 0 | 2 | 3 | high: runs Python and scripts (2 dangerous) | only after the owner agrees; scratch level; one fixed harmless script |
| 6 | geometry_toolset | 0 | 0 | 6 | 0 | 0 | low (6 write, creates meshes) | scratch level, one dynamic mesh actor |
| 7 | InsightsToolset | 7 | 3 | 0 | 0 | 7 | medium: traces and memory snapshots are heavy | a running client or server target; no capture over 30 s |
| 7 | SceneCaptureToolset | 5 | 3 | 0 | 0 | 1 | medium: capture was the suspect in the old editor stop (T-007, B-008) | scratch level; one capture at a time; check the editor still answers after each call |
| 7 | SpatialProfilerToolset | 7 | 8 | 0 | 0 | 3 | medium: scratch sampling state | a running play session (needs StartSession) and a released source after each use |
| 8 | FortGameplayToolset | 1 | 0 | 0 | 0 | 1 | low | a running game viewport (only answers in play) |

Toolsets in the old map but not in the class file (QuestEditorAssistant, EmporiumToolset, MaterialCostTools, ValkyrieEditor revision control) need their own rows when the class file is regenerated; revision control (CheckIn, SyncToRevision, Recover) is dangerous and is never part of an unattended battery.

Steps for each toolset, in this order:
1. Reads with valid arguments from the fixtures; an ok answer or a named, expected error counts as proven.
2. Scratch tools, restoring the previous state and reading it back.
3. Write tools one at a time on the scratch level, read-back after each, then removal of what was created.
4. Dangerous tools last, one per run, only after the owner agrees and never on the real island; revision control and ExitEditor are excluded for good.
5. The golden set is re-run at the end and must still show 21 pass and the same 10 known rejects.

## 4. Fixtures (built once, removed at the end)

| Fixture | Content | Used by |
|---|---|---|
| F1 scratch level | an empty level `/root_example_lab/_MCPTest/Scratch` with a cube, a light and one device; never the real island level | Editor, Valkyrie, SceneCapture, PCG |
| F2 mesh set | one static mesh, one skeletal mesh with a skeleton, one physics asset | Editor mesh tools, Physics |
| F3 material set | one material, one material instance, one function | Editor material tools, MaterialCost |
| F4 tables | one data table, one curve table, one gradient atlas, one texture | Editor data tools |
| F5 widget set | one widget blueprint with a 3-widget tree, one animation, one view model | UMG, WidgetAnimation, WidgetStaticAnalysis, MVVM, VerseFields |
| F6 effects | one Niagara system with one emitter, one MetaSound source, one PCG graph | Niagara, MetaSound, PCG |
| F7 sequence | one level sequence opened in Sequencer with one binding, track and section | animation_toolset |
| F8 Verse scratch | a scratch Verse folder in the lab Content (name without hyphens, see B-010) | Verse tools |
| F9 play session | a started session, only with the owner opt-in | SpatialProfiler, Insights, FortGameplay, session tools |
| F10 owner setting | Mali compiler path; a Quest open; a Fab library item | MaterialCost, QuestEditor, Emporium |

All assets live under `/root_example_lab/_MCPTest/` in the lab project (`Claude/LAB-PROJECT.txt` allows create-then-remove). Every step needs the live editor, so the battery cannot run from a package: it is split into a live-editor package (see the result file).
