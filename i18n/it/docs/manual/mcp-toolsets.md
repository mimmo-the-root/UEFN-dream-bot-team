<!-- i18n: lang=it source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>.</em></p>

# Toolset MCP di UEFN

Il server MCP di UEFN raggruppa i suoi strumenti in toolset. Questo capitolo elenca ogni toolset che il kit ha mappato: a cosa serve, quanti strumenti ha, quanti solo leggono, scrivono o eseguono, e quanto il kit lo ha provato.

**Da dove vengono i numeri.** L'editor attivo è stato mappato da `/mcp-snapshot` il 2026-12-20 (UEFN 6.0.0-61568780): **109 toolset e 1676 strumenti** (668 in lettura, 905 in scrittura, 103 in esecuzione, secondo la accessMode del server). La mappa è privata del computer che l'ha creata e questo capitolo è generato da essa con `tools/build_toolset_manual.py`; nulla qui è stato misurato di nuovo senza l'editor. La colonna dello scopo è la descrizione semplice del kit per ciascuna famiglia, non il testo di Epic.

**Cosa è provato e cosa no.** 599 ricette sono segnate come provate nel file delle ricette distribuito, ma sono state provate su UEFN 43.00 o precedente: provate su UEFN 6.0.0-61568780: **0 registrate** (il registro dei test del 2026-12-20 è vuoto). La colonna *Ricette provate in precedenza* le conta per toolset; un toolset con 0 lì non ha alcuna ricetta provata, il che non vuol dire che non funzioni, solo che il kit non lo ha dimostrato.

| Toolset | Scopo | Strumenti | Lettura | Scrittura | Esecuzione | Ricette provate in precedenza |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Contesto del progetto per l'assistente dell'editor | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Creazione di provider con la propria chiave | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Schede canvas e artefatti | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Schede canvas e artefatti | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Importazione e ispezione delle riprese (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Importazione e ispezione delle riprese (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Importazione e ispezione delle riprese (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Pose e animazione del Control Rig nel Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Recenti crash dell'editor e relativi dettagli | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Device classici di Creative: opzioni, collegamenti di eventi, posizionamento | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Scripting dei grafi Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Scripting di Doodle e canvas di debug | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Attori e componenti nel livello: etichetta, trasformazione, padre | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Asset: trova, crea, copia, sposta, elimina, etichetta, salva | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Atlanti di curve: gradienti e canali | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Tabelle di curve: chiavi | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Tabelle di dati: righe | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | L'editor stesso: notifiche, viewport, selezione, console | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | Il livello: traccia, visibilità, cartelle, selezione | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Istanze di materiale: parametri | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materiali: grafo, espressioni, parametri | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Leggi e imposta le proprietà di qualsiasi oggetto | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Aggiungi forme semplici (cubo, sfera, cilindro, cono) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Mesh scheletriche: socket, materiali, LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Importazione di onde sonore | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Mesh statiche: LOD, Nanite, collisioni | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Texture: lettura, importazione, dimensione | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Ricerca nella libreria Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Log dell'editor: voci, categorie, verbosità | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition: fissa e sblocca gli attori | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Entità, componenti e prefab di Scene Graph | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sezioni di eventi del Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Pannelli dell'editor | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Stato del giocatore locale | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Selezione del backend MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Parametri della camera di gioco | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Tag di gameplay: elenca e leggi | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Invia input al gioco in esecuzione | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Acquisizioni di Unreal Insights e snapshot di memoria | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Acquisizioni di Unreal Insights e snapshot di memoria | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Acquisizioni di Unreal Insights e snapshot di memoria | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Sequenze di livello: tracce, sezioni, chiavi, riproduzione | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Sequenze di livello: tracce, sezioni, chiavi, riproduzione | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View model e collegamenti di vista per i widget | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Grafo del costo dei materiali e conteggio delle istruzioni | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Partizioni e modificatori di mesh | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibrazione e profondità | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibrazione e profondità | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibrazione e profondità | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibrazione e profondità | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Sorgenti e patch audio MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Effetti Niagara: sistemi, emettitori, moduli, renderer, variabili | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Effetti Niagara: sistemi, emettitori, moduli, renderer, variabili | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Effetti Niagara: sistemi, emettitori, moduli, renderer, variabili | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Effetti Niagara: sistemi, emettitori, moduli, renderer, variabili | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Grafi dei deformatori | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Generazione procedurale di contenuti: grafi e dispersione | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Generazione procedurale di contenuti: grafi e dispersione | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Generazione procedurale di contenuti: grafi e dispersione | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Memoria del processo | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Asset: trova, crea, copia, sposta, elimina, etichetta, salva | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: definizioni, canali, grafi | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: definizioni, canali, grafi | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: definizioni, canali, grafi | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: definizioni, canali, grafi | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Screenshot e registrazioni di viewport e scena | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Ricerca semantica e render del livello | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Ricerca semantica e render del livello | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Regole di validazione delle sequenze | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Strumenti di animazione del Sequencer: scie di movimento, pivot | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Scripting del Sequencer: binding, tracce, sezioni, cartelle, condizioni | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | File sorgente Verse: lettura, scrittura, ricerca, sostituzione | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: campionamento, metriche, hotspot | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Sequenze modello | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Skill degli agenti dentro l'editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Log del ciclo di vita dei widget | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprint: albero dei widget, testo, animazioni | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Descrittori degli attori dell'editor | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Gestione del progetto: riferimenti, dimensione, team, controllo di revisione, localizzazione | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Strumenti di progetto Fortnite: calcolo della memoria, playset | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Strumenti di progetto Fortnite: calcolo della memoria, playset | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sessioni: avvia, ferma, invia modifiche, leggi i log dei client | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Abilitazione dello scripting Python per il progetto | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Campi Verse esposti a widget e device | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Tag Verse sugli attori | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Pilota i widget con input simulato (tocco, digitazione) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Trova widget con una query | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Controlli statici dell'albero dei widget | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Differenze tra Blueprint | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Simboli Python ed esecuzione | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Primitive geometriche | 6 | 0 | 6 | 0 | 0 |

Totale: 109 toolset, 1676 strumenti. Vedi [Il motore MCP](ch:mcp-engine) per come viene fatta la mappa e [Riferimento agli strumenti](ch:mcp-tool-reference) per i nomi degli strumenti di UEFN 43.00.

## Base di questa versione

| Voce | Valore | Fonte |
|---|---|---|
| Versione del kit | 1.124.105 | KIT-VERSION |
| Versione UEFN della mappa | 6.0.0-61568780 | mappa salvata, 2026-12-20 (editor attivo) |
| Toolset | 109 | mappa salvata |
| Strumenti | 1676 | mappa salvata |
| File di test nel kit | 381 | tests/test_*.py, contati da questo script |
| Risultato della suite di test completa | non misurato | la suite viene eseguita solo da publish.cmd, non da questo capitolo |
| Ricette provate su questa versione di UEFN | 0 registrate | registro delle ricette |
