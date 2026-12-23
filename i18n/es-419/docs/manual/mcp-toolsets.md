<!-- i18n: lang=es-419 source=docs/manual/mcp-toolsets.md version=1.124.130 reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>.</em></p>

# Toolsets del MCP de UEFN

El servidor MCP de UEFN agrupa sus herramientas en toolsets. Este capítulo lista cada toolset que el kit ha mapeado: para qué sirve, cuántas herramientas tiene, cuántas solo leen, escriben o ejecutan, y hasta dónde ha demostrado el kit que funciona.

**De dónde salen los números.** El editor en vivo lo mapeó `/mcp-snapshot` el 2026-12-20 (UEFN 6.0.0-61568780): **109 toolsets y 1676 herramientas** (668 de lectura, 905 de escritura, 103 de ejecución, según el accessMode propio del servidor). El mapa es privado del ordenador que lo hizo, y este capítulo se genera a partir de él con `tools/build_toolset_manual.py`; nada de aquí se volvió a medir sin el editor. La columna de finalidad es la descripción en palabras sencillas que hace el kit de cada familia, no el texto de Epic.

**Qué está probado y qué no.** 599 recetas están marcadas como probadas en el archivo de recetas que se distribuye, pero se probaron en UEFN 43.00 o anterior: probadas en UEFN 6.0.0-61568780: **0 registradas** (el registro de pruebas del 2026-12-20 está vacío). La columna *Recipes proven earlier* las cuenta por toolset; un toolset con 0 ahí no tiene ninguna receta probada, lo que no significa que no funcione, solo que el kit no lo ha demostrado.

| Toolset | Finalidad | Herramientas | Lectura | Escritura | Ejecución | Recetas probadas antes |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Contexto del proyecto para el asistente del editor | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Creación del proveedor con clave propia (bring-your-own-key) | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Tarjetas y artefactos del lienzo | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Tarjetas y artefactos del lienzo | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Importación y revisión de capturas de vídeo (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Importación y revisión de capturas de vídeo (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Importación y revisión de capturas de vídeo (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Poses y animación de Control Rig en Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Cierres recientes del editor y sus detalles | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Dispositivos clásicos de Creative: opciones, enlaces de eventos, colocación | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Scripting de grafos de Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Scripting de Doodle y lienzo de depuración | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Actores y componentes del nivel: etiqueta, transformación, padre | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Assets: buscar, crear, copiar, mover, borrar, etiquetar, guardar | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Atlas de curvas: degradados y canales | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Tablas de curvas: claves | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Tablas de datos: filas | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | El propio editor: notificaciones, viewport, selección, consola | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | El nivel: trazado, visibilidad, carpetas, selección | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Instancias de material: parámetros | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materiales: grafo, expresiones, parámetros | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Leer y asignar propiedades de cualquier objeto | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Añadir formas simples (cubo, esfera, cilindro, cono) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Mallas esqueléticas: sockets, materiales, LODs | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Importación de ondas de sonido | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Mallas estáticas: LODs, Nanite, colisión | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Texturas: leer, importar, tamaño | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Búsqueda en la biblioteca de Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Registro del editor: entradas, categorías, detalle | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition: fijar y soltar actores | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Entidades, componentes y prefabs de Scene Graph | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Secciones de eventos de Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Paneles del editor | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Estado del jugador local | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Selección del backend de MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Parámetros de cámara de juego | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Etiquetas de juego: listar y leer | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Aplicar entrada al juego en ejecución | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Capturas de Unreal Insights y snapshots de memoria | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Capturas de Unreal Insights y snapshots de memoria | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Capturas de Unreal Insights y snapshots de memoria | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Secuencias de nivel: pistas, secciones, claves, reproducción | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Secuencias de nivel: pistas, secciones, claves, reproducción | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | Modelos de vista y enlaces de vista para widgets | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Grafo de coste de materiales y recuento de instrucciones | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Particiones de malla y modificadores | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibración y profundidad | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibración y profundidad | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibración y profundidad | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibración y profundidad | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Fuentes y patches de audio MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Efectos Niagara: sistemas, emisores, módulos, renderers, variables | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Efectos Niagara: sistemas, emisores, módulos, renderers, variables | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Efectos Niagara: sistemas, emisores, módulos, renderers, variables | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Efectos Niagara: sistemas, emisores, módulos, renderers, variables | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Grafos de deformadores | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Generación procedural de contenido: grafos y dispersión | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Generación procedural de contenido: grafos y dispersión | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Generación procedural de contenido: grafos y dispersión | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Memoria del proceso | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Assets: buscar, crear, copiar, mover, borrar, etiquetar, guardar | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: definiciones, canales, grafos | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: definiciones, canales, grafos | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: definiciones, canales, grafos | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: definiciones, canales, grafos | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Capturas y grabaciones del viewport y de la escena | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Búsqueda semántica y renders del nivel | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Búsqueda semántica y renders del nivel | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Reglas de validación de secuencias | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Herramientas de animación de Sequencer: trayectorias de movimiento, pivotes | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Scripting de Sequencer: enlaces, pistas, secciones, carpetas, condiciones | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Archivos fuente de Verse: leer, escribir, buscar, reemplazar | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: muestreo, métricas, puntos calientes | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Secuencias de plantilla | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Skills de agente dentro del editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Registro de la vida de los widgets | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints: árbol de widgets, texto, animaciones | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Descriptores de actores del editor | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Gestión del proyecto: referencias, tamaño, equipos, control de revisiones, localización | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Herramientas de proyecto de Fortnite: cálculo de memoria, playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Herramientas de proyecto de Fortnite: cálculo de memoria, playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sesiones: iniciar, detener, enviar cambios, leer registros de cliente | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Activación del scripting de Python para el proyecto | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Campos de Verse expuestos a widgets y dispositivos | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Etiquetas de Verse en actores | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Manejar widgets con entrada simulada (táctil, escritura) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Buscar widgets por consulta | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Comprobaciones estáticas de un árbol de widgets | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Diferencias de blueprints | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Símbolos de Python y ejecución | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Primitivas de geometría | 6 | 0 | 6 | 0 | 0 |

Total: 109 toolsets, 1676 herramientas. Consulta [El motor MCP](ch:mcp-engine) para saber cómo se hace el mapa y [Referencia de herramientas](ch:mcp-tool-reference) para los nombres de herramientas de UEFN 43.00.

## Referencia de esta versión

| Elemento | Valor | Fuente |
|---|---|---|
| Versión del kit | 1.124.105 | KIT-VERSION |
| Versión de UEFN del mapa | 6.0.0-61568780 | mapa guardado, 2026-12-20 (editor en vivo) |
| Toolsets | 109 | mapa guardado |
| Herramientas | 1676 | mapa guardado |
| Archivos de prueba del kit | 381 | tests/test_*.py, contados por este script |
| Resultado de la suite completa de pruebas | no medido | la suite solo la ejecuta publish.cmd, no este capítulo |
| Recetas probadas en esta versión de UEFN | 0 registradas | registro de recetas |
