<!-- i18n: lang=ru source=docs/manual/mcp-toolsets.md reviewed=no srcsha=c1ca9aed866f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Машинный перевод (machine translated, corrections welcome): исправления приветствуются. Эталонный текст на английском: <a href="../../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>.</em></p>

# Toolset MCP UEFN

Сервер MCP UEFN группирует свои инструменты в toolset. Эта глава перечисляет каждый toolset, нанесённый kit на карту: для чего он, сколько в нём инструментов, сколько только читают, пишут или выполняют и насколько kit это доказал.

**Откуда берутся цифры.** Работающий редактор был нанесён на карту командой `/mcp-snapshot` 2026-12-20 (UEFN 6.0.0-61568780): **109 toolset и 1676 инструментов** (668 чтение, 905 запись, 103 выполнение, по собственному accessMode сервера). Карта приватна для компьютера, который её сделал, а эта глава генерируется из неё скриптом `tools/build_toolset_manual.py`; ничего здесь не измерялось заново без редактора. Столбец назначения — это собственное простое описание семейства от kit, а не текст Epic.

**Что доказано, а что нет.** 599 рецептов помечены как доказанные в поставляемом файле рецептов, но доказаны они на UEFN 43.00 или раньше: доказано на UEFN 6.0.0-61568780: **0 записано** (журнал тестов от 2026-12-20 пуст). Столбец *Рецепты, доказанные раньше* считает их по toolset; у toolset с 0 там нет ни одного доказанного рецепта вообще, что не значит, что он не работает, а только что kit этого не показал.

| Toolset | Назначение | Инструменты | Чтение | Запись | Выполнение | Рецепты, доказанные раньше |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | Контекст проекта для помощника редактора | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | Создание провайдера со своим ключом | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | Карточки и артефакты canvas | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | Карточки и артефакты canvas | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | Приём и проверка отснятого материала (MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | Приём и проверка отснятого материала (MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | Приём и проверка отснятого материала (MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Позы и анимация Control Rig в Sequencer | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | Недавние падения редактора и их детали | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | Классические устройства Creative: параметры, привязки событий, размещение | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Скриптинг графов Dataflow | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Скриптинг Doodle и отладочный холст | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | Акторы и компоненты на уровне: метка, трансформация, родитель | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | Ассеты: поиск, создание, копирование, перемещение, удаление, теги, сохранение | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | Атласы кривых: градиенты и каналы | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | Таблицы кривых: ключи | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | Таблицы данных: строки | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | Сам редактор: уведомления, viewport, выделение, консоль | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | Уровень: трассировка, видимость, папки, выделение | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | Экземпляры материалов: параметры | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | Материалы: граф, выражения, параметры | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | Чтение и установка свойств любого объекта | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | Добавление простых фигур (куб, сфера, цилиндр, конус) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | Скелетные меши: сокеты, материалы, LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | Импорт звуковых волн | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | Статические меши: LOD, Nanite, коллизии | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | Текстуры: чтение, импорт, размер | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Поиск по библиотеке Fab | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | Лог редактора: записи, категории, подробность | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | Закрепление и открепление акторов World Partition | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Сущности, компоненты и префабы Scene Graph | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Секции событий Sequencer | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | Панели редактора | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | Состояние локального игрока | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | Выбор бэкенда MCP | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | Параметры игровой камеры | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | Gameplay tags: список и чтение | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | Подача ввода в запущенную игру | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Захваты Unreal Insights и снимки памяти | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Захваты Unreal Insights и снимки памяти | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Захваты Unreal Insights и снимки памяти | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level sequences: дорожки, секции, ключи, воспроизведение | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | Level sequences: дорожки, секции, ключи, воспроизведение | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | View models и привязки представлений для виджетов | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | Граф стоимости материала и числа инструкций | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | Разбиения мешей и модификаторы | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, калибровка и глубина | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, калибровка и глубина | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, калибровка и глубина | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, калибровка и глубина | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | Аудиоисточники и патчи MetaSound | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Эффекты Niagara: системы, эмиттеры, модули, рендереры, переменные | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Эффекты Niagara: системы, эмиттеры, модули, рендереры, переменные | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Эффекты Niagara: системы, эмиттеры, модули, рендереры, переменные | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Эффекты Niagara: системы, эмиттеры, модули, рендереры, переменные | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | Графы деформеров | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | Процедурная генерация контента: графы и разброс | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | Процедурная генерация контента: графы и разброс | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | Процедурная генерация контента: графы и разброс | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | Память процесса | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | Ассеты: поиск, создание, копирование, перемещение, удаление, теги, сохранение | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: определения, каналы, графы | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: определения, каналы, графы | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: определения, каналы, графы | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: определения, каналы, графы | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | Скриншоты и записи viewport и сцены | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | Семантический поиск и рендеры уровня | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | Семантический поиск и рендеры уровня | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | Правила проверки последовательностей | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Инструменты анимации Sequencer: следы движения, опорные точки | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Скриптинг Sequencer: привязки, дорожки, секции, папки, условия | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Исходные файлы Verse: чтение, запись, поиск, замена | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: сэмплирование, метрики, горячие точки | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Шаблонные последовательности | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | Навыки агента внутри редактора | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | Логирование жизни виджетов | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | Widget Blueprints: дерево виджетов, текст, анимации | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | Дескрипторы акторов редактора | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | Управление проектом: ссылки, размер, команды, контроль версий, локализация | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Инструменты проекта Fortnite: расчёт памяти, playsets | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Инструменты проекта Fortnite: расчёт памяти, playsets | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | Сессии: запуск, остановка, отправка изменений, чтение логов клиента | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | Включение скриптов Python для проекта | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | Поля Verse, открытые виджетам и устройствам | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Verse tags на акторах | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | Управление виджетами имитированным вводом (касание, набор) | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | Поиск виджетов по запросу | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | Статические проверки дерева виджетов | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Различия blueprint | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Символы и выполнение Python | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | Геометрические примитивы | 6 | 0 | 6 | 0 | 0 |

Всего: 109 toolset, 1676 инструментов. См. [Движок MCP](ch:mcp-engine) о том, как делается карта, и [Справочник инструментов](ch:mcp-tool-reference) об именах инструментов UEFN 43.00.

## Базовый уровень этого релиза

| Пункт | Значение | Источник |
|---|---|---|
| Версия kit | 1.124.105 | KIT-VERSION |
| Версия UEFN карты | 6.0.0-61568780 | сохранённая карта, 2026-12-20 (работающий редактор) |
| Toolset | 109 | сохранённая карта |
| Инструменты | 1676 | сохранённая карта |
| Файлы тестов в kit | 381 | tests/test_*.py, посчитано этим скриптом |
| Результат полного набора тестов | не измерен | набор запускает только publish.cmd, не эта глава |
| Рецепты, доказанные на этой версии UEFN | 0 записано | журнал рецептов |
