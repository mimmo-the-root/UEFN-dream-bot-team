<!-- i18n: lang=ja source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>機械翻訳: 修正を歓迎します。英語の原文（ソース版 1.124.133）: <a href="../../../../docs/manual/mcp-toolsets.md">docs/manual/mcp-toolsets.md</a>。</em></p>

# UEFN MCP のツールセット

UEFN の MCP サーバーは、ツールをツールセットにまとめます。この章は、キットが対応付けたすべてのツールセットを一覧にします。それが何のためのものか、いくつのツールがあるか、いくつが読み取り、書き込み、実行だけか、そして、キットがどこまで証明したかを示します。

**数字の出どころ。** 生きているエディターは、2026-12-20 に `/mcp-snapshot` によって対応付けられました（UEFN 6.0.0-61568780）。**109 のツールセットと 1676 のツール**です（668 が読み取り、905 が書き込み、103 が実行。サーバー自身の accessMode による）。マップは、それを作ったコンピューターだけのものです。この章は `tools/build_toolset_manual.py` によって、そこから生成されています。エディターなしで、ここにあるものが再び測定されたことはありません。「目的」の列は、キット自身の、ファミリーを平易な言葉で説明したものであり、Epic の文章ではありません。

**証明されたものと、そうでないもの。** 出荷されたレシピのファイルでは、599 のレシピが証明済みとして印されていますが、それらは UEFN 43.00 以前で証明されたものです。UEFN 6.0.0-61568780 で証明されたものは、**0 件記録**されています（2026-12-20 のテストの記録は空です）。*Recipes proven earlier*（以前に証明されたレシピ）の列は、それらをツールセットごとに数えます。そこに 0 のツールセットには、証明されたレシピが1つもありません。それは動かないという意味ではなく、キットがそれを示していないという意味だけです。

| Toolset | Purpose | Tools | Read | Write | Execute | Recipes proven earlier |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | エディターのアシスタントのためのプロジェクトの文脈 | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | 独自のキーを使うプロバイダーの作成 | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | キャンバスのカードと成果物 | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | キャンバスのカードと成果物 | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | 撮影素材の取り込みと検査（MetaHuman） | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | 撮影素材の取り込みと検査（MetaHuman） | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | 撮影素材の取り込みと検査（MetaHuman） | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Sequencer の Control Rig のポーズとアニメーション | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | 最近のエディターのクラッシュと詳細 | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | 従来の Creative デバイス: オプション、イベントのバインド、配置 | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Dataflow グラフのスクリプト | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Doodle のスクリプトとデバッグ用キャンバス | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | レベル内のアクターとコンポーネント: ラベル、変形、親 | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | アセット: 検索、作成、コピー、移動、削除、タグ付け、保存 | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | カーブアトラス: グラデーションとチャンネル | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | カーブテーブル: キー | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | データテーブル: 行 | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | エディター自体: 通知、ビューポート、選択、コンソール | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | レベル: トレース、表示、フォルダー、選択 | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | マテリアルインスタンス: パラメーター | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | マテリアル: グラフ、式、パラメーター | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | 任意のオブジェクトのプロパティを読み、設定 | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | 単純な形（立方体、球、円柱、円錐）を追加 | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | スケルタルメッシュ: ソケット、マテリアル、LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | サウンドウェーブの取り込み | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | スタティックメッシュ: LOD、Nanite、コリジョン | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | テクスチャ: 読み取り、取り込み、サイズ | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Fab ライブラリの検索 | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | エディターのログ: 項目、カテゴリー、詳しさ | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition: アクターのピン留めと解除 | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Scene Graph のエンティティ、コンポーネント、プレハブ | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sequencer のイベントセクション | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | エディターのパネル | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | ローカルプレイヤーの状態 | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | MCP のバックエンドの選択 | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | ゲームプレイカメラのパラメーター | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | ゲームプレイタグ: 一覧と読み取り | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | 動いているゲームに入力を与える | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Unreal Insights のキャプチャとメモリのスナップショット | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Unreal Insights のキャプチャとメモリのスナップショット | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Unreal Insights のキャプチャとメモリのスナップショット | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | レベルシーケンス: トラック、セクション、キー、再生 | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | レベルシーケンス: トラック、セクション、キー、再生 | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | ウィジェットのビューモデルとビューのバインディング | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | マテリアルのコストグラフと命令数 | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | メッシュのパーティションとモディファイア | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator、キャリブレーション、深度 | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator、キャリブレーション、深度 | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator、キャリブレーション、深度 | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator、キャリブレーション、深度 | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | MetaSound の音源とパッチ | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Niagara エフェクト: システム、エミッター、モジュール、レンダラー、変数 | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Niagara エフェクト: システム、エミッター、モジュール、レンダラー、変数 | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Niagara エフェクト: システム、エミッター、モジュール、レンダラー、変数 | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Niagara エフェクト: システム、エミッター、モジュール、レンダラー、変数 | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | デフォーマーグラフ | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | プロシージャルコンテンツ生成: グラフと散布 | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | プロシージャルコンテンツ生成: グラフと散布 | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | プロシージャルコンテンツ生成: グラフと散布 | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | プロセスのメモリ | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | アセット: 検索、作成、コピー、移動、削除、タグ付け、保存 | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: 定義、チャンネル、グラフ | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: 定義、チャンネル、グラフ | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: 定義、チャンネル、グラフ | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: 定義、チャンネル、グラフ | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | ビューポートとシーンのスクリーンショットと録画 | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | レベルのセマンティック検索とレンダリング | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | レベルのセマンティック検索とレンダリング | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | シーケンスの検証ルール | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Sequencer のアニメーションツール: モーショントレイル、ピボット | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Sequencer のスクリプト: バインディング、トラック、セクション、フォルダー、条件 | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Verse のソースファイル: 読み取り、書き込み、検索、置換 | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: サンプリング、指標、ホットスポット | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | テンプレートシーケンス | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | エディター内のエージェントのスキル | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | ウィジェットの寿命のログ | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | ウィジェットブループリント: ウィジェットツリー、テキスト、アニメーション | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | エディターのアクター記述子 | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | プロジェクト管理: 参照、サイズ、チーム、リビジョン管理、ローカライズ | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Fortnite のプロジェクトツール: メモリの計算、プレイセット | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Fortnite のプロジェクトツール: メモリの計算、プレイセット | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | セッション: 開始、停止、変更の反映、クライアントのログの読み取り | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | プロジェクトの Python スクリプトの有効化 | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | ウィジェットとデバイスに公開される Verse フィールド | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | アクターの Verse タグ | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | 模擬入力（タッチ、入力）でウィジェットを操作 | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | 問い合わせでウィジェットを探す | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | ウィジェットツリーの静的チェック | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | ブループリントの差分 | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Python のシンボルと実行 | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | ジオメトリのプリミティブ | 6 | 0 | 6 | 0 | 0 |

合計: 109 のツールセット、1676 のツール。マップの作られ方は [MCP エンジン](ch:mcp-engine) を、UEFN 43.00 のツール名は [ツールの参照](ch:mcp-tool-reference) を参照してください。

## このリリースの基準

| Item | Value | Source |
|---|---|---|
| キットのバージョン | 1.124.105 | KIT-VERSION |
| マップの UEFN のバージョン | 6.0.0-61568780 | 保存されたマップ、2026-12-20（生きているエディター） |
| ツールセット | 109 | 保存されたマップ |
| ツール | 1676 | 保存されたマップ |
| キットのテストファイル | 381 | tests/test_*.py。このスクリプトが数えました |
| テストスイートの全体の結果 | 未測定 | このスクリプトによる章では実行されず、publish.cmd だけが実行します |
| この UEFN のバージョンで証明されたレシピ | 0 件記録 | レシピの記録 |
