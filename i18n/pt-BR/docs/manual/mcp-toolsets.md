<!-- i18n: lang=pt-BR source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/mcp-toolsets.md">mcp-toolsets.md</a>.</em></p>

# Toolsets do UEFN MCP

O servidor UEFN MCP agrupa as suas ferramentas em toolsets. Este capítulo lista todo toolset que o kit mapeou: para que serve, quantas ferramentas tem, quantas só leem, escrevem ou executam, e até onde o kit o comprovou.

**De onde vêm os números.** O editor ao vivo foi mapeado pelo `/mcp-snapshot` em 2026-12-20 (UEFN 6.0.0-61568780): **109 toolsets e 1676 ferramentas** (668 de leitura, 905 de escrita, 103 de execução, segundo o accessMode do próprio servidor). O mapa é privado do computador que o criou, e este capítulo é gerado a partir dele por `tools/build_toolset_manual.py`; nada aqui foi medido de novo sem o editor. A coluna de finalidade é a descrição da família em palavras simples do próprio kit, não um texto da Epic.

**O que está comprovado e o que não está.** 599 receitas estão marcadas como comprovadas no arquivo de receitas entregue, mas foram comprovadas no UEFN 43.00 ou anterior: comprovadas no UEFN 6.0.0-61568780: **0 registradas** (o registro de testes de 2026-12-20 está vazio). A coluna *Receitas comprovadas antes* as conta por toolset; um toolset com 0 ali não tem nenhuma receita comprovada, o que não significa que não funcione, apenas que o kit não demonstrou.

| Toolset | Finalidade | Ferramentas | Leitura | Escrita | Execução | Receitas comprovadas antes |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Contexto do projeto para o assistente do editor | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Criação de provedores com chave própria | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Cartões e artefatos do Canvas | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Cartões e artefatos do Canvas | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Ingestão e inspeção de capturas de vídeo (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Ingestão e inspeção de capturas de vídeo (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Ingestão e inspeção de capturas de vídeo (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Poses e animação de Control Rig no Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Travamentos recentes do editor e seus detalhes | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Devices clássicos do Creative: opções, ligações de eventos, posicionamento | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Scripting de grafos Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Scripting do Doodle e tela de debug | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Atores e componentes no level: rótulo, transformação, pai | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Assets: encontrar, criar, copiar, mover, apagar, marcar com tag, salvar | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Atlas de curvas: gradientes e canais | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Curve tables: chaves | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Data tables: linhas | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | O próprio editor: notificações, viewport, seleção, console | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | O level: trace, visibilidade, pastas, seleção | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Instâncias de material: parâmetros | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Materiais: grafo, expressões, parâmetros | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Ler e definir propriedades de qualquer objeto | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Adicionar formas simples (cubo, esfera, cilindro, cone) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Skeletal meshes: sockets, materiais, LODs | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Importação de ondas sonoras | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Static meshes: LODs, Nanite, colisão | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Texturas: ler, importar, tamanho | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Busca na biblioteca do Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Log do editor: entradas, categorias, verbosidade | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | Fixar e soltar atores no World Partition | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Entidades, componentes e prefabs do Scene Graph | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Seções de evento do Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Painéis do editor | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Estado do jogador local | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Seleção do backend MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Parâmetros de câmera de jogo | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Gameplay tags: listar e ler | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Aplicar entradas ao jogo em execução | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Capturas do Unreal Insights e snapshots de memória | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Capturas do Unreal Insights e snapshots de memória | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Capturas do Unreal Insights e snapshots de memória | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level sequences: tracks, seções, keys, reprodução | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Level sequences: tracks, seções, keys, reprodução | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View models e ligações de view para widgets | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Grafo de custo de material e contagem de instruções | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Partições de mesh e modificadores | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, calibração e profundidade | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, calibração e profundidade | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, calibração e profundidade | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, calibração e profundidade | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Fontes de áudio e patches MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Efeitos Niagara: sistemas, emissores, módulos, renderers, variáveis | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Efeitos Niagara: sistemas, emissores, módulos, renderers, variáveis | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Efeitos Niagara: sistemas, emissores, módulos, renderers, variáveis | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Efeitos Niagara: sistemas, emissores, módulos, renderers, variáveis | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Grafos de deformação | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Geração procedural de conteúdo: grafos e dispersão | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Geração procedural de conteúdo: grafos e dispersão | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Geração procedural de conteúdo: grafos e dispersão | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Memória do processo | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Assets: encontrar, criar, copiar, mover, apagar, marcar com tag, salvar | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: definições, canais, grafos | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: definições, canais, grafos | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: definições, canais, grafos | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: definições, canais, grafos | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Capturas de tela e gravações do viewport e da cena | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Busca semântica e renders do level | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Busca semântica e renders do level | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Regras de validação de sequências | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Ferramentas de animação do Sequencer: rastros de movimento, pivôs | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Scripting do Sequencer: bindings, tracks, seções, pastas, condições | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Arquivos-fonte Verse: ler, escrever, buscar, substituir | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: amostragem, métricas, pontos críticos | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Sequências de modelo | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Skills de agentes dentro do editor | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Log do ciclo de vida dos widgets | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints: árvore de widgets, texto, animações | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Descritores de atores do editor | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Gestão de projeto: referências, tamanho, equipes, controle de revisão, localização | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Ferramentas de projeto Fortnite: cálculo de memória, playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Ferramentas de projeto Fortnite: cálculo de memória, playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Sessões: iniciar, parar, enviar mudanças, ler logs do cliente | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Ativação de scripting Python para o projeto | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Campos Verse expostos a widgets e devices | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Verse tags em atores | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Acionar widgets com entrada simulada (toque, digitação) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Encontrar widgets por consulta | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Verificações estáticas de uma árvore de widgets | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Diffs de Blueprint | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Símbolos e execução de Python | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Primitivas de geometria | 6 | 0 | 6 | 0 | 0 |

Total: 109 toolsets, 1676 ferramentas. Veja [O motor MCP](ch:mcp-engine) para saber como o mapa é feito e [Referência de ferramentas](ch:mcp-tool-reference) para os nomes das ferramentas do UEFN 43.00.

## Linha de base desta release

| Item | Valor | Fonte |
|---|---|---|
| Versão do kit | 1.124.105 | KIT-VERSION |
| Versão do UEFN do mapa | 6.0.0-61568780 | mapa salvo, 2026-12-20 (editor ao vivo) |
| Toolsets | 109 | mapa salvo |
| Ferramentas | 1676 | mapa salvo |
| Arquivos de teste no kit | 381 | tests/test_*.py, contados por este script |
| Resultado da suíte completa de testes | não medido | a suíte é rodada somente pelo publish.cmd, não por este capítulo |
| Receitas comprovadas nesta versão do UEFN | 0 registradas | registro de receitas |
