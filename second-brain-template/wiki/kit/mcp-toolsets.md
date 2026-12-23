---
tags: [kit, manual]
created: kit-1.124.145
updated: kit-1.124.145
sources: [docs/manual/mcp-toolsets.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# UEFN MCP toolsets

The UEFN MCP server groups its tools in toolsets. This chapter lists every toolset the kit has mapped: what it is for, how many tools it has, how many only read, write or execute, and how far the kit has proven it.

**Where the numbers come from.** The live editor was mapped by `/mcp-snapshot` on 2026-12-20 (UEFN 6.0.0-61568780): **109 toolsets and 1676 tools** (668 read, 905 write, 103 execute, by the server's own accessMode). The map is private to the computer that made it and this chapter is generated from it by `tools/build_toolset_manual.py`; nothing here was measured again without the editor. The purpose column is the kit's own plain-words description of the family, not Epic's text.

**What is proven and what is not.** 599 recipes are marked proven in the shipped recipe file, but they were proven on UEFN 43.00 or earlier: proven on UEFN 6.0.0-61568780: **0 recorded** (the test ledger of 2026-12-20 is empty). The *Recipes proven earlier* column counts them per toolset; a toolset with 0 there has no proven recipe at all, which does not mean it does not work, only that the kit has not shown it.

| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Project context for the editor assistant | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Bring-your-own-key provider authoring | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Canvas cards and artifacts | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Canvas cards and artifacts | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Footage capture ingest and inspection (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Footage capture ingest and inspection (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Footage capture ingest and inspection (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Control Rig poses and animation in Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Recent editor crashes and their details | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Classic Creative devices: options, event bindings, placement | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Dataflow graph scripting | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Doodle scripting and debug canvas | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Actors and components in the level: label, transform, parent | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Assets: find, create, copy, move, delete, tag, save | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Curve atlases: gradients and channels | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Curve tables: keys | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Data tables: rows | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | The editor itself: notifications, viewport, selection, console | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | The level: trace, visibility, folders, selection | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Material instances: parameters | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materials: graph, expressions, parameters | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Read and set properties of any object | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Add simple shapes (cube, sphere, cylinder, cone) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Skeletal meshes: sockets, materials, LODs | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Sound wave import | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Static meshes: LODs, Nanite, collision | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Textures: read, import, size | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Fab library search | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Editor log: entries, categories, verbosity | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition pin and unpin of actors | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Scene Graph entities, components and prefabs | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sequencer event sections | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Editor panels | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Local player state | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | MCP backend selection | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Gameplay camera parameters | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Gameplay tags: list and read | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Apply input to the running game | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Unreal Insights captures and memory snapshots | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Unreal Insights captures and memory snapshots | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Unreal Insights captures and memory snapshots | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level sequences: tracks, sections, keys, playback | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Level sequences: tracks, sections, keys, playback | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View models and view bindings for widgets | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Material cost graph and instruction counts | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Mesh partitions and modifiers | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibration and depth | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibration and depth | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibration and depth | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibration and depth | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | MetaSound audio sources and patches | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Niagara effects: systems, emitters, modules, renderers, variables | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Niagara effects: systems, emitters, modules, renderers, variables | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Niagara effects: systems, emitters, modules, renderers, variables | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Niagara effects: systems, emitters, modules, renderers, variables | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Deformer graphs | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Procedural content generation: graphs and scatter | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Procedural content generation: graphs and scatter | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Procedural content generation: graphs and scatter | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Process memory | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Assets: find, create, copy, move, delete, tag, save | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: definitions, channels, graphs | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: definitions, channels, graphs | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: definitions, channels, graphs | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: definitions, channels, graphs | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Viewport and scene screenshots and recordings | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Semantic search and renders of the level | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Semantic search and renders of the level | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Sequence validation rules | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Sequencer animation tools: motion trails, pivots | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Sequencer scripting: bindings, tracks, sections, folders, conditions | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Sequencer scripting: bindings, tracks, sections, folders, conditions | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Verse source files: read, write, search, replace | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: sampling, metrics, hotspots | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Template sequences | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Agent skills inside the editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Widget lifetime logging | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints: widget tree, text, animations | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Editor actor descriptors | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Project management: references, size, teams, revision control, localization | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Project management: references, size, teams, revision control, localization | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Project management: references, size, teams, revision control, localization | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Project management: references, size, teams, revision control, localization | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Project management: references, size, teams, revision control, localization | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Project management: references, size, teams, revision control, localization | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Fortnite project tools: memory calculation, playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Fortnite project tools: memory calculation, playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sessions: start, stop, push changes, read client logs | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Python scripting enablement for the project | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Verse fields exposed to widgets and devices | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Verse tags on actors | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Drive widgets with simulated input (touch, type) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Find widgets by query | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Static checks of a widget tree | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Blueprint diffs | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Python symbols and execution | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Geometry primitives | 6 | 0 | 6 | 0 | 0 |

Total: 109 toolsets, 1676 tools. See [[mcp-engine|The MCP engine]] for how the map is made and Tool reference for the tool names of UEFN 43.00.

## Baseline of this release

| Item | Value | Source |
|---|---|---|
| Kit version | 1.124.105 | KIT-VERSION |
| UEFN version of the map | 6.0.0-61568780 | saved map, 2026-12-20 (live editor) |
| Toolsets | 109 | saved map |
| Tools | 1676 | saved map |
| Test files in the kit | 381 | tests/test_*.py, counted by this script |
| Full test suite result | not measured | the suite is run only by publish.cmd, not by this chapter |
| Recipes proven on this UEFN version | 0 recorded | recipe ledger |

## Related articles
- [[mcp-engine|The MCP engine]]

## Sources
- The kit manual, chapter "UEFN MCP toolsets" (docs/manual/mcp-toolsets.md), kit v1.124.145. Rebuilt on every kit release: do not edit this page, edit the manual.
