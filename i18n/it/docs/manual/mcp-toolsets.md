<!-- i18n: lang=it source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica, correzioni benvenute. Testo inglese di origine (versione 1.124.139).</em></p>

# UEFN MCP toolsets

Il server UEFN MCP raggruppa i suoi strumenti in toolset. Questo capitolo elenca ogni toolset mappato dal kit: a cosa serve, quanti strumenti contiene, quanti sono di sola lettura, scrittura o esecuzione, e quanto il kit ne ha dimostrato il funzionamento.

**Da dove provengono i numeri.** L'editor live è stato mappato tramite `/mcp-snapshot` il 2026-12-20 (UEFN 6.0.0-61568780): **109 toolset e 1676 strumenti** (668 lettura, 905 scrittura, 103 esecuzione, in base all'accessMode del server stesso). La mappa è privata per il computer che l'ha creata e questo capitolo viene generato a partire da essa tramite `tools/build_toolset_manual.py`; nulla di ciò che è qui presente è stato misurato di nuovo senza l'editor. La colonna Purpose è la descrizione in linguaggio semplice del kit della famiglia, non il testo di Epic.

**Cosa è dimostrato e cosa no.** 599 ricette sono contrassegnate come dimostrate nel file delle ricette fornito, ma sono state dimostrate su UEFN 43.00 o versioni precedenti: dimostrate su UEFN 6.0.0-61568780: **0 registrate** (il registro dei test del 2026-12-20 è vuoto). La colonna *Recipes proven earlier* le conta per toolset; un toolset con 0 in quella colonna non ha alcuna ricetta dimostrata, il che non significa che non funzioni, solo che il kit non lo ha ancora mostrato.

| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Contesto del progetto per l'assistente dell'editor | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Creazione di provider con chiave propria | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Schede e artefatti del canvas | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Schede e artefatti del canvas | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Importazione e controllo delle riprese (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Importazione e controllo delle riprese (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Importazione e controllo delle riprese (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Pose e animazione del Control Rig in Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Crash recenti dell'editor e relativi dettagli | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Dispositivi Creative classici: opzioni, collegamenti di eventi, posizionamento | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Scripting dei grafi Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Scripting Doodle e canvas di debug | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Attori e componenti nel livello: etichetta, trasformazione, genitore | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Asset: cercare, creare, copiare, spostare, eliminare, taggare, salvare | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Atlanti di curve: gradienti e canali | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Tabelle di curve: chiavi | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Tabelle dati: righe | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | L'editor stesso: notifiche, viewport, selezione, console | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | Il livello: trace, visibilità, cartelle, selezione | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Istanze di materiale: parametri | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materiali: grafo, espressioni, parametri | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Leggere e impostare le proprietà di qualsiasi oggetto | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Aggiungere forme semplici (cubo, sfera, cilindro, cono) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Mesh scheletriche: socket, materiali, LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Importazione di sound wave | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Mesh statiche: LOD, Nanite, collisioni | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Texture: lettura, importazione, dimensioni | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Ricerca nella libreria Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Log dell'editor: voci, categorie, livello di dettaglio | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition: fissare e sbloccare gli attori | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Entità, componenti e prefab di Scene Graph | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sezioni evento di Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Pannelli dell'editor | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Stato del giocatore locale | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Selezione del backend MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Parametri della telecamera di gioco | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Gameplay tag: elencare e leggere | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Inviare input al gioco in esecuzione | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Catture di Unreal Insights e istantanee di memoria | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Catture di Unreal Insights e istantanee di memoria | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Catture di Unreal Insights e istantanee di memoria | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level sequence: tracce, sezioni, chiavi, riproduzione | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Level sequence: tracce, sezioni, chiavi, riproduzione | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View model e view binding per i widget | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Grafico dei costi dei materiali e numero di istruzioni | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Partizioni e modificatori di mesh | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibrazione e profondità | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibrazione e profondità | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibrazione e profondità | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibrazione e profondità | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Sorgenti audio e patch MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Effetti Niagara: sistemi, emitter, moduli, renderer, variabili | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Effetti Niagara: sistemi, emitter, moduli, renderer, variabili | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Effetti Niagara: sistemi, emitter, moduli, renderer, variabili | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Effetti Niagara: sistemi, emitter, moduli, renderer, variabili | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Grafi deformer | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Generazione procedurale di contenuti: grafi e distribuzione | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Generazione procedurale di contenuti: grafi e distribuzione | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Generazione procedurale di contenuti: grafi e distribuzione | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Memoria del processo | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Asset: cercare, creare, copiare, spostare, eliminare, taggare, salvare | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: definizioni, canali, grafi | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: definizioni, canali, grafi | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: definizioni, canali, grafi | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: definizioni, canali, grafi | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Screenshot e registrazioni di viewport e scena | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Ricerca semantica e render del livello | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Ricerca semantica e render del livello | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Regole di validazione delle sequenze | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Strumenti di animazione di Sequencer: scie di movimento, pivot | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Scripting di Sequencer: binding, tracce, sezioni, cartelle, condizioni | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | File sorgente Verse: leggere, scrivere, cercare, sostituire | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: campionamento, metriche, punti critici | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Sequenze modello | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Skill per agenti dentro l'editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Log del ciclo di vita dei widget | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprint: albero dei widget, testo, animazioni | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Descrittori degli attori dell'editor | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Gestione del progetto: riferimenti, dimensioni, team, controllo di versione, localizzazione | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Strumenti di progetto Fortnite: calcolo della memoria, playset | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Strumenti di progetto Fortnite: calcolo della memoria, playset | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sessioni: avvio, arresto, invio delle modifiche, lettura dei log del client | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Abilitazione dello scripting Python per il progetto | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Campi Verse esposti a widget e dispositivi | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Tag Verse sugli attori | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Pilotare i widget con input simulato (tocco, digitazione) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Trovare widget tramite query | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Controlli statici di un albero di widget | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Differenze tra blueprint | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Simboli ed esecuzione Python | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Primitive geometriche | 6 | 0 | 6 | 0 | 0 |

Totale: 109 toolset, 1676 strumenti. Vedi [The MCP engine](ch:mcp-engine) per come viene creata la mappa e [Tool reference](ch:mcp-tool-reference) per i nomi degli strumenti di UEFN 43.00.
## Baseline di questa release

| Elemento | Valore | Fonte |
|---|---|---|
| Versione del kit | 1.124.105 | KIT-VERSION |
| Versione UEFN della mappa | 6.0.0-61568780 | mappa salvata, 2026-12-20 (editor in uso) |
| Toolsets | 109 | mappa salvata |
| Tools | 1676 | mappa salvata |
| File di test nel kit | 381 | tests/test_*.py, contati da questo script |
| Risultato completo della suite di test | non misurato | la suite viene eseguita solo da publish.cmd, non da questo capitolo |
| Ricette verificate su questa versione UEFN | 0 registrate | registro delle ricette |
