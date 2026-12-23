<!-- i18n: lang=zh-Hans source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>。</em></p>

# UEFN MCP 工具集

UEFN MCP 服务器将其工具分组到工具集中。本章列出了套件已映射的每个工具集：它的用途、有多少工具、其中有多少只读、写入或执行，以及套件对它的证明程度。

**数据来源。** 实时编辑器由 `/mcp-snapshot` 于 2026-12-20 映射（UEFN 6.0.0-61568780）：**109 个工具集和 1676 个工具**（按服务器自身的 accessMode 计，668 个读取、905 个写入、103 个执行）。该地图仅存在于制作它的电脑上，本章由 `tools/build_toolset_manual.py` 根据它生成；在没有编辑器的情况下，这里的任何内容都没有被重新测量。“用途”一列是套件自己用平实语言对各工具族的描述，而不是 Epic 的文本。

**什么已被证明，什么没有。** 随附的配方文件中有 599 个配方被标记为已证明，但它们是在 UEFN 43.00 或更早版本上证明的：在 UEFN 6.0.0-61568780 上证明的：**记录为 0**（2026-12-20 的测试日志为空）。*较早版本已证明的配方*一列按工具集统计这些配方；该列为 0 的工具集没有任何已证明的配方，这并不意味着它不能工作，只是说明套件尚未证明它。

| 工具集 | 用途 | 工具 | 读取 | 写入 | 执行 | 较早版本已证明的配方 |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | 编辑器助手的项目上下文 | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | 自带密钥的提供方创作 | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | 画布卡片与制品 | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | 画布卡片与制品 | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | 素材采集导入与检查（MetaHuman） | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | 素材采集导入与检查（MetaHuman） | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | 素材采集导入与检查（MetaHuman） | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Sequencer 中的 Control Rig 姿势与动画 | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | 最近的编辑器崩溃及其详情 | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | 经典 Creative 设备：选项、事件绑定、放置 | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Dataflow 图脚本 | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Doodle 脚本与调试画布 | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | 关卡中的 Actor 与组件：标签、变换、父级 | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | 资产：查找、创建、复制、移动、删除、标记、保存 | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | 曲线图集：渐变与通道 | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | 曲线表：关键帧 | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | 数据表：行 | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | 编辑器本身：通知、视口、选择、控制台 | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | 关卡：追踪、可见性、文件夹、选择 | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | 材质实例：参数 | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | 材质：图、表达式、参数 | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | 读取和设置任意对象的属性 | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | 添加简单形状（立方体、球体、圆柱体、圆锥体） | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | 骨骼网格体：插槽、材质、LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | 声波导入 | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | 静态网格体：LOD、Nanite、碰撞 | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | 纹理：读取、导入、尺寸 | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Fab 库搜索 | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | 编辑器日志：条目、类别、详细程度 | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition 的 Actor 固定与取消固定 | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Scene Graph 实体、组件与预制体 | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sequencer 事件区段 | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | 编辑器面板 | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | 本地玩家状态 | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | MCP 后端选择 | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | 游戏玩法摄像机参数 | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | 游戏玩法标签：列出与读取 | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | 向正在运行的游戏应用输入 | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Unreal Insights 采集与内存快照 | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Unreal Insights 采集与内存快照 | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Unreal Insights 采集与内存快照 | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | 关卡序列：轨道、区段、关键帧、播放 | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | 关卡序列：轨道、区段、关键帧、播放 | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | 控件的视图模型与视图绑定 | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | 材质开销图与指令计数 | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | 网格体分区与修改器 | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator、校准与深度 | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator、校准与深度 | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator、校准与深度 | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator、校准与深度 | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | MetaSound 音频源与补丁 | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Niagara 特效：系统、发射器、模块、渲染器、变量 | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Niagara 特效：系统、发射器、模块、渲染器、变量 | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Niagara 特效：系统、发射器、模块、渲染器、变量 | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Niagara 特效：系统、发射器、模块、渲染器、变量 | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | 变形器图 | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | 程序化内容生成：图与散布 | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | 程序化内容生成：图与散布 | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | 程序化内容生成：图与散布 | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | 进程内存 | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | 资产：查找、创建、复制、移动、删除、标记、保存 | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper：定义、通道、图 | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper：定义、通道、图 | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper：定义、通道、图 | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper：定义、通道、图 | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | 视口与场景截图和录制 | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | 关卡的语义搜索与渲染 | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | 关卡的语义搜索与渲染 | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | 序列验证规则 | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Sequencer 动画工具：运动轨迹、枢轴 | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Sequencer 脚本：绑定、轨道、区段、文件夹、条件 | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Verse 源文件：读取、写入、搜索、替换 | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | 空间分析器：采样、指标、热点 | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | 模板序列 | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | 编辑器内的代理技能 | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | 控件生命周期日志 | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | 控件蓝图：控件树、文本、动画 | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | 编辑器 Actor 描述符 | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | 项目管理：引用、大小、团队、版本控制、本地化 | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | 项目管理：引用、大小、团队、版本控制、本地化 | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | 项目管理：引用、大小、团队、版本控制、本地化 | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | 项目管理：引用、大小、团队、版本控制、本地化 | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | 项目管理：引用、大小、团队、版本控制、本地化 | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | 项目管理：引用、大小、团队、版本控制、本地化 | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Fortnite 项目工具：内存计算、Playset | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Fortnite 项目工具：内存计算、Playset | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | 会话：启动、停止、推送更改、读取客户端日志 | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | 为项目启用 Python 脚本 | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | 向控件和设备开放的 Verse 字段 | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | Actor 上的 Verse 标签 | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | 以模拟输入驱动控件（触摸、输入文本） | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | 按查询查找控件 | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | 控件树的静态检查 | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | 蓝图差异 | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Python 符号与执行 | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | 几何基元 | 6 | 0 | 6 | 0 | 0 |

合计：109 个工具集，1676 个工具。关于地图的制作方式，参见 [MCP 引擎](ch:mcp-engine)；关于 UEFN 43.00 的工具名称，参见 [工具参考](ch:mcp-tool-reference)。

## 本版本的基线

| 项目 | 值 | 来源 |
|---|---|---|
| 套件版本 | 1.124.105 | KIT-VERSION |
| 地图的 UEFN 版本 | 6.0.0-61568780 | 已保存的地图，2026-12-20（实时编辑器） |
| 工具集 | 109 | 已保存的地图 |
| 工具 | 1676 | 已保存的地图 |
| 套件中的测试文件 | 381 | tests/test_*.py，由本脚本统计 |
| 完整测试套件结果 | 未测量 | 测试套件仅由 publish.cmd 运行，而非本章 |
| 在本 UEFN 版本上已证明的配方 | 记录为 0 | 配方日志 |
