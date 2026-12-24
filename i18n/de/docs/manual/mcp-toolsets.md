<!-- i18n: lang=de source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# UEFN MCP Toolsets

Der UEFN MCP-Server gruppiert seine Werkzeuge in Toolsets. Dieses Kapitel listet jedes Toolset auf, das das Kit erfasst hat: wofür es gedacht ist, wie viele Werkzeuge es enthält, wie viele davon nur lesen, schreiben oder ausführen, und wie weit das Kit sie bereits verifiziert hat.

**Woher die Zahlen stammen.** Der Live-Editor wurde am 2026-12-20 durch `/mcp-snapshot` erfasst (UEFN 6.0.0-61568780): **109 Toolsets und 1676 Werkzeuge** (668 lesen, 905 schreiben, 103 ausführen, gemäß dem eigenen accessMode des Servers). Die Karte ist privat für den Computer, der sie erstellt hat, und dieses Kapitel wird daraus durch `tools/build_toolset_manual.py` generiert; nichts hier wurde ohne den Editor erneut gemessen. Die Spalte "Purpose" ist die eigene Klartext-Beschreibung der Familie durch das Kit, nicht der Text von Epic.

**Was verifiziert ist und was nicht.** 599 Rezepte sind in der mitgelieferten Rezeptdatei als verifiziert markiert, sie wurden jedoch auf UEFN 43.00 oder früher verifiziert: verifiziert auf UEFN 6.0.0-61568780: **0 aufgezeichnet** (das Test-Protokoll vom 2026-12-20 ist leer). Die Spalte *Recipes proven earlier* zählt diese pro Toolset; ein Toolset mit 0 an dieser Stelle hat gar kein verifiziertes Rezept, was nicht bedeutet, dass es nicht funktioniert, sondern nur, dass das Kit es nicht gezeigt hat.

| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Projektkontext für den Editor-Assistenten | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Provider mit eigenem Schlüssel erstellen | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Canvas-Karten und Artefakte | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Canvas-Karten und Artefakte | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Import und Prüfung von Aufnahmen (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Import und Prüfung von Aufnahmen (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Import und Prüfung von Aufnahmen (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Control-Rig-Posen und Animation im Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Letzte Editor-Abstürze und ihre Details | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Klassische Creative-Geräte: Optionen, Ereignisbindungen, Platzierung | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Skripting von Dataflow-Graphen | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Doodle-Skripting und Debug-Canvas | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Actors und Komponenten im Level: Name, Transform, übergeordnetes Element | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Assets: suchen, erstellen, kopieren, verschieben, löschen, taggen, speichern | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Kurvenatlanten: Verläufe und Kanäle | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Kurventabellen: Keys | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Datentabellen: Zeilen | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | Der Editor selbst: Benachrichtigungen, Viewport, Auswahl, Konsole | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | Das Level: Trace, Sichtbarkeit, Ordner, Auswahl | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Materialinstanzen: Parameter | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materialien: Graph, Ausdrücke, Parameter | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Eigenschaften beliebiger Objekte lesen und setzen | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Einfache Formen hinzufügen (Würfel, Kugel, Zylinder, Kegel) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Skeletal Meshes: Sockets, Materialien, LODs | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Import von Sound Waves | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Static Meshes: LODs, Nanite, Kollision | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Texturen: lesen, importieren, Größe | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Suche in der Fab-Bibliothek | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Editor-Log: Einträge, Kategorien, Ausführlichkeit | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition: Actors anheften und lösen | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Scene Graph-Entitäten, Komponenten und Prefabs | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Ereignisabschnitte im Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Editor-Panels | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Zustand des lokalen Spielers | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Auswahl des MCP-Backends | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Parameter der Gameplay-Kamera | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Gameplay-Tags: auflisten und lesen | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Eingaben an das laufende Spiel senden | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Unreal-Insights-Aufzeichnungen und Speicher-Snapshots | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Unreal-Insights-Aufzeichnungen und Speicher-Snapshots | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Unreal-Insights-Aufzeichnungen und Speicher-Snapshots | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level Sequences: Spuren, Abschnitte, Keys, Wiedergabe | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Level Sequences: Spuren, Abschnitte, Keys, Wiedergabe | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View Models und View Bindings für Widgets | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Materialkosten-Graph und Anzahl der Instruktionen | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Mesh-Partitionen und Modifikatoren | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, Kalibrierung und Tiefe | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, Kalibrierung und Tiefe | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, Kalibrierung und Tiefe | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, Kalibrierung und Tiefe | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | MetaSound-Audioquellen und Patches | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Niagara-Effekte: Systeme, Emitter, Module, Renderer, Variablen | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Niagara-Effekte: Systeme, Emitter, Module, Renderer, Variablen | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Niagara-Effekte: Systeme, Emitter, Module, Renderer, Variablen | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Niagara-Effekte: Systeme, Emitter, Module, Renderer, Variablen | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Deformer-Graphen | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Prozedurale Inhaltserzeugung: Graphen und Verteilung | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Prozedurale Inhaltserzeugung: Graphen und Verteilung | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Prozedurale Inhaltserzeugung: Graphen und Verteilung | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Prozessspeicher | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Assets: suchen, erstellen, kopieren, verschieben, löschen, taggen, speichern | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: Definitionen, Kanäle, Graphen | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: Definitionen, Kanäle, Graphen | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: Definitionen, Kanäle, Graphen | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: Definitionen, Kanäle, Graphen | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Screenshots und Aufnahmen von Viewport und Szene | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Semantische Suche und Renderings des Levels | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Semantische Suche und Renderings des Levels | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Regeln zur Validierung von Sequenzen | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Animationswerkzeuge im Sequencer: Bewegungspfade, Pivots | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Sequencer-Skripting: Bindings, Spuren, Abschnitte, Ordner, Bedingungen | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Verse-Quelldateien: lesen, schreiben, suchen, ersetzen | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: Stichproben, Metriken, Hotspots | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Template-Sequenzen | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Agent-Skills im Editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Protokollierung der Widget-Lebensdauer | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints: Widget-Baum, Text, Animationen | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Actor-Deskriptoren des Editors | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Projektverwaltung: Referenzen, Größe, Teams, Versionskontrolle, Lokalisierung | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Fortnite-Projektwerkzeuge: Speicherberechnung, Playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Fortnite-Projektwerkzeuge: Speicherberechnung, Playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sitzungen: starten, stoppen, Änderungen übertragen, Client-Logs lesen | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Python-Skripting für das Projekt aktivieren | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Für Widgets und Geräte freigegebene Verse-Felder | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Verse-Tags an Actors | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Widgets mit simulierter Eingabe steuern (Touch, Tippen) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Widgets per Abfrage finden | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Statische Prüfungen eines Widget-Baums | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Blueprint-Vergleiche | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Python-Symbole und Ausführung | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Geometrie-Primitive | 6 | 0 | 6 | 0 | 0 |

Insgesamt: 109 Toolsets, 1676 Werkzeuge. Siehe [The MCP engine](ch:mcp-engine) für Informationen dazu, wie die Karte erstellt wird, und [Tool reference](ch:mcp-tool-reference) für die Werkzeugnamen von UEFN 43.00.

## Baseline dieses Releases

| Element | Wert | Quelle |
|---|---|---|
| Kit-Version | 1.124.105 | KIT-VERSION |
| UEFN-Version der Karte | 6.0.0-61568780 | gespeicherte Karte, 2026-12-20 (Live-Editor) |
| Toolsets | 109 | gespeicherte Karte |
| Tools | 1676 | gespeicherte Karte |
| Testdateien im Kit | 381 | tests/test_*.py, von diesem Skript gezählt |
| Ergebnis der vollständigen Testsuite | nicht gemessen | die Suite wird nur von publish.cmd ausgeführt, nicht von diesem Kapitel |
| Rezepte verifiziert für diese UEFN-Version | 0 erfasst | Rezeptregister |
