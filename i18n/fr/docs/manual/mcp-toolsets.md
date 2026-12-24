<!-- i18n: lang=fr source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>.</em></p>

# Toolsets du MCP UEFN

Le serveur MCP d'UEFN regroupe ses outils en toolsets. Ce chapitre liste chaque toolset cartographié par le kit : à quoi il sert, combien d'outils il contient, combien ne font que lire, écrire ou exécuter, et jusqu'où le kit l'a éprouvé.

**D'où viennent les chiffres.** L'éditeur en direct a été cartographié par `/mcp-snapshot` le 2026-12-20 (UEFN 6.0.0-61568780) : **109 toolsets et 1676 outils** (668 en lecture, 905 en écriture, 103 en exécution, selon l'accessMode du serveur lui-même). La carte est privée à l'ordinateur qui l'a faite, et ce chapitre en est généré par `tools/build_toolset_manual.py` ; rien ici n'a été remesuré sans l'éditeur. La colonne « purpose » est la description en mots simples, rédigée par le kit, de chaque famille, et non le texte d'Epic.

**Ce qui est éprouvé et ce qui ne l'est pas.** 599 recettes sont marquées éprouvées dans le fichier de recettes livré, mais elles ont été éprouvées sur UEFN 43.00 ou antérieur : éprouvées sur UEFN 6.0.0-61568780 : **0 enregistrée** (le registre de tests du 2026-12-20 est vide). La colonne *Recipes proven earlier* les compte par toolset ; un toolset à 0 n'a aucune recette éprouvée, ce qui ne veut pas dire qu'il ne fonctionne pas, seulement que le kit ne l'a pas montré.

| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Contexte de projet pour l'assistant de l'éditeur | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Création de fournisseurs avec votre propre clé | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Cartes et artefacts de canevas | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Cartes et artefacts de canevas | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Import et inspection des captures vidéo (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Import et inspection des captures vidéo (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Import et inspection des captures vidéo (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Poses et animation Control Rig dans Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Plantages récents de l'éditeur et leurs détails | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Appareils Creative classiques : options, liaisons d'événements, placement | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Script des graphes Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Script Doodle et canevas de débogage | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Acteurs et composants du niveau : nom, transformation, parent | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Assets : chercher, créer, copier, déplacer, supprimer, étiqueter, sauvegarder | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Atlas de courbes : dégradés et canaux | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Tables de courbes : clés | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Tables de données : lignes | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | L'éditeur lui-même : notifications, fenêtre d'affichage, sélection, console | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | Le niveau : trace, visibilité, dossiers, sélection | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Instances de matériaux : paramètres | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Matériaux : graphe, expressions, paramètres | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Lire et régler les propriétés de n'importe quel objet | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Ajouter des formes simples (cube, sphère, cylindre, cône) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Maillages squelettiques : sockets, matériaux, LODs | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Import de fichiers sonores | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Maillages statiques : LODs, Nanite, collision | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Textures : lire, importer, taille | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Recherche dans la bibliothèque Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Journal de l'éditeur : entrées, catégories, verbosité | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition : épingler et désépingler des acteurs | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Entités Scene Graph, composants et prefabs | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sections d'événements Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Panneaux de l'éditeur | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | État du joueur local | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Choix du backend MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Paramètres de caméra de gameplay | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Tags de gameplay : lister et lire | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Appliquer une entrée au jeu en cours | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Captures Unreal Insights et instantanés mémoire | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Captures Unreal Insights et instantanés mémoire | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Captures Unreal Insights et instantanés mémoire | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Séquences de niveau : pistes, sections, clés, lecture | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Séquences de niveau : pistes, sections, clés, lecture | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | Modèles de vue et liaisons de vues pour les widgets | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Graphe de coût des matériaux et nombre d'instructions | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Partitions de maillages et modificateurs | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibrage et profondeur | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibrage et profondeur | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibrage et profondeur | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibrage et profondeur | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Sources et patches audio MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Effets Niagara : systèmes, émetteurs, modules, moteurs de rendu, variables | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Effets Niagara : systèmes, émetteurs, modules, moteurs de rendu, variables | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Effets Niagara : systèmes, émetteurs, modules, moteurs de rendu, variables | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Effets Niagara : systèmes, émetteurs, modules, moteurs de rendu, variables | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Graphes de déformation | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Génération procédurale de contenu : graphes et dispersion | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Génération procédurale de contenu : graphes et dispersion | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Génération procédurale de contenu : graphes et dispersion | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Mémoire du processus | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Assets : chercher, créer, copier, déplacer, supprimer, étiqueter, sauvegarder | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper : définitions, canaux, graphes | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper : définitions, canaux, graphes | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper : définitions, canaux, graphes | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper : définitions, canaux, graphes | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Captures d'écran et enregistrements de la fenêtre et de la scène | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Recherche sémantique et rendus du niveau | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Recherche sémantique et rendus du niveau | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Règles de validation des séquences | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Outils d'animation Sequencer : trajectoires de mouvement, pivots | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Script Sequencer : liaisons, pistes, sections, dossiers, conditions | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Fichiers source Verse : lire, écrire, chercher, remplacer | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler : échantillonnage, métriques, points chauds | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Séquences de modèles | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Skills d'agents dans l'éditeur | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Journalisation de la durée de vie des widgets | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints : arbre de widgets, texte, animations | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Descripteurs d'acteurs de l'éditeur | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Gestion du projet : références, taille, équipes, contrôle de révision, localisation | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Outils de projet Fortnite : calcul de la mémoire, playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Outils de projet Fortnite : calcul de la mémoire, playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sessions : démarrer, arrêter, envoyer des modifications, lire les journaux des clients | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Activation du script Python pour le projet | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Champs Verse exposés aux widgets et aux appareils | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Tags Verse sur les acteurs | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Piloter les widgets avec une entrée simulée (tactile, saisie) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Trouver des widgets par requête | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Contrôles statiques d'un arbre de widgets | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Différences entre blueprints | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Symboles Python et exécution | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Primitives de géométrie | 6 | 0 | 6 | 0 | 0 |

Total : 109 toolsets, 1676 outils. Voir [Le moteur MCP](ch:mcp-engine) pour la façon dont la carte est faite, et [Référence des outils](ch:mcp-tool-reference) pour les noms d'outils de UEFN 43.00.

## Référence de cette version

| Élément | Valeur | Source |
|---|---|---|
| Version du kit | 1.124.105 | KIT-VERSION |
| Version d'UEFN de la carte | 6.0.0-61568780 | carte enregistrée, 2026-12-20 (éditeur en direct) |
| Toolsets | 109 | carte enregistrée |
| Outils | 1676 | carte enregistrée |
| Fichiers de test dans le kit | 381 | tests/test_*.py, comptés par ce script |
| Résultat de la suite de tests complète | non mesuré | la suite n'est lancée que par publish.cmd, pas par ce chapitre |
| Recettes éprouvées sur cette version d'UEFN | 0 enregistrée | registre des recettes |
