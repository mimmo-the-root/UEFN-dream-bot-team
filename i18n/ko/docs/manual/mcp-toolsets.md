<!-- i18n: lang=ko source=docs/manual/mcp-toolsets.md reviewed=no srcsha=d7819d1506bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../README.md)
<!-- /langs -->

<p><em>기계 번역본입니다. 수정 제안을 환영합니다. 영어 원문 기준 (버전 1.124.144).</em></p>

# UEFN MCP 툴셋

UEFN MCP 서버는 도구를 툴셋으로 묶습니다. 이 장에서는 키트가 매핑한 모든 툴셋을 나열합니다. 각 툴셋의 용도, 도구 수, 읽기 전용·쓰기·실행 도구 수, 그리고 키트가 검증한 정도를 보여 줍니다.

**숫자의 출처.** 라이브 에디터는 `/mcp-snapshot`에 의해 2026-12-20(UEFN 6.0.0-61568780)에 매핑되었습니다: **툴셋 109개, 도구 1676개**(서버 자체의 accessMode 기준 읽기 668, 쓰기 905, 실행 103). 이 맵은 맵을 만든 컴퓨터에만 속하며, 이 장은 `tools/build_toolset_manual.py`에 의해 그 맵에서 생성됩니다. 에디터 없이 다시 측정한 값은 없습니다. 용도 열은 Epic의 문구가 아니라 키트가 쉬운 말로 설명한 각 계열의 내용입니다.

**검증된 것과 아닌 것.** 배포된 레시피 파일에서 599개 레시피가 검증됨으로 표시되어 있지만, 이는 UEFN 43.00 이하에서 검증된 것입니다. UEFN 6.0.0-61568780에서 검증되어 기록된 것은 **0개**입니다(2026-12-20 테스트 기록은 비어 있습니다). *이전에 검증된 레시피* 열은 툴셋별로 이를 셉니다. 이 열이 0인 툴셋에는 검증된 레시피가 전혀 없습니다. 이는 작동하지 않는다는 뜻이 아니라, 키트가 아직 보여 주지 않았다는 뜻입니다.

| 툴셋 | 용도 | 도구 | 읽기 | 쓰기 | 실행 | 이전에 검증된 레시피 |
|---|---|---|---|---|---|---|
| AIAssistantEditor.AIAssistantToolset | 편집기 어시스턴트를 위한 프로젝트 컨텍스트 | 2 | 2 | 0 | 0 | 0 |
| BYOKGenericProvider.BYOKAuthoringLibrary | 자체 키(BYOK) 제공자 작성 | 12 | 7 | 2 | 3 | 3 |
| CanvasToolset.CanvasCardToolset | 캔버스 카드 및 아티팩트 | 18 | 7 | 0 | 11 | 7 |
| CanvasToolset.CanvasToolset | 캔버스 카드 및 아티팩트 | 13 | 1 | 0 | 12 | 8 |
| CaptureManagerDeviceBlueprint.CaptureManagerDeviceBlueprintLibrary | 촬영 영상 수집 및 검사(MetaHuman) | 3 | 2 | 1 | 0 | 1 |
| CaptureManagerIngestBlueprint.CaptureManagerIngestBlueprintLibrary | 촬영 영상 수집 및 검사(MetaHuman) | 6 | 1 | 5 | 0 | 0 |
| CaptureManagerToolset.CaptureManagerInspectionTools | 촬영 영상 수집 및 검사(MetaHuman) | 3 | 3 | 0 | 0 | 0 |
| ControlRigEditor.ControlRigSequencerEditorLibrary | Sequencer에서 Control Rig 포즈 및 애니메이션 | 228 | 66 | 162 | 0 | 5 |
| CrashDiagnosticsToolset.CrashDiagnosticsToolset | 최근 편집기 충돌 및 상세 정보 | 2 | 0 | 0 | 2 | 2 |
| CreativeDeviceTools.CreativeDeviceSubsystem | 클래식 Creative 디바이스: 옵션, 이벤트 바인딩, 배치 | 8 | 5 | 3 | 0 | 7 |
| DataflowEditor.DataflowScriptingSubsystem | Dataflow 그래프 스크립팅 | 47 | 9 | 38 | 0 | 1 |
| DoodleEditor.DoodleScriptSubsystem | Doodle 스크립팅 및 디버그 캔버스 | 19 | 7 | 12 | 0 | 2 |
| EditorToolset.ActorToolset | 레벨의 액터 및 컴포넌트: 레이블, 변환, 부모 설정 | 21 | 12 | 9 | 0 | 18 |
| EditorToolset.AssetToolset | 에셋: 찾기, 생성, 복사, 이동, 삭제, 태그, 저장 | 24 | 13 | 11 | 0 | 16 |
| EditorToolset.CurveAtlasToolset | 커브 아틀라스: 그라디언트 및 채널 | 13 | 5 | 8 | 0 | 0 |
| EditorToolset.CurveTableToolset | 커브 테이블: 키 | 10 | 3 | 7 | 0 | 8 |
| EditorToolset.DataTableToolset | 데이터 테이블: 행 | 11 | 5 | 6 | 0 | 10 |
| EditorToolset.EditorAppToolset | 편집기 자체: 알림, 뷰포트, 선택, 콘솔 | 40 | 20 | 19 | 1 | 33 |
| EditorToolset.LevelToolset | 레벨: 트레이스, 가시성, 폴더, 선택 | 27 | 11 | 16 | 0 | 23 |
| EditorToolset.MaterialInstanceToolset | 머티리얼 인스턴스: 파라미터 | 14 | 6 | 8 | 0 | 14 |
| EditorToolset.MaterialToolset | 머티리얼: 그래프, 익스프레션, 파라미터 | 25 | 11 | 14 | 0 | 25 |
| EditorToolset.ObjectToolset | 모든 오브젝트의 속성 읽기 및 설정 | 7 | 5 | 2 | 0 | 7 |
| EditorToolset.PrimitiveToolset | 단순 도형 추가(큐브, 구, 원기둥, 원뿔) | 4 | 0 | 4 | 0 | 4 |
| EditorToolset.SkeletalMeshToolset | 스켈레탈 메시: 소켓, 머티리얼, LOD | 22 | 15 | 7 | 0 | 15 |
| EditorToolset.SoundWaveToolset | 사운드 웨이브 가져오기 | 1 | 0 | 1 | 0 | 0 |
| EditorToolset.StaticMeshToolset | 스태틱 메시: LOD, Nanite, 충돌 | 22 | 11 | 11 | 0 | 8 |
| EditorToolset.TextureToolset | 텍스처: 읽기, 가져오기, 크기 | 4 | 2 | 2 | 0 | 3 |
| EmporiumToolset.FabLibraryToolset | Fab 라이브러리 검색 | 5 | 4 | 1 | 0 | 2 |
| Engine.LogSubsystem | 편집기 로그: 항목, 카테고리, 상세도 | 4 | 3 | 1 | 0 | 2 |
| Engine.WorldPartitionBlueprintLibrary | World Partition 액터 고정 및 고정 해제 | 2 | 0 | 2 | 0 | 0 |
| EntityEditor.SceneGraphEditorSubsystem | Scene Graph 엔티티, 컴포넌트 및 프리팹 | 34 | 18 | 16 | 0 | 21 |
| EntitySequencerEditor.MovieSceneVerseEventSectionExtensions | Sequencer 이벤트 섹션 | 5 | 2 | 3 | 0 | 0 |
| Forge.ForgeToolset | 편집기 패널 | 2 | 1 | 0 | 1 | 1 |
| FortGameplayToolset.FortPlayerToolset | 로컬 플레이어 상태 | 1 | 1 | 0 | 0 | 0 |
| FortMcpBackendToolset.FortMcpBackendToolset | MCP 백엔드 선택 | 2 | 0 | 2 | 0 | 0 |
| GameplayCamerasEditor.GameplayCamerasEditorSubsystem | 게임플레이 카메라 파라미터 | 2 | 1 | 1 | 0 | 0 |
| GameplayTagsToolset.GameplayTagsToolset | 게임플레이 태그: 목록 및 읽기 | 4 | 4 | 0 | 0 | 4 |
| InputToolset.InputToolset | 실행 중인 게임에 입력 적용 | 2 | 1 | 1 | 0 | 0 |
| InsightsToolset.InsightsTargetToolset | Unreal Insights 캡처 및 메모리 스냅샷 | 3 | 2 | 0 | 1 | 1 |
| InsightsToolset.MemorySnapshotToolset | Unreal Insights 캡처 및 메모리 스냅샷 | 2 | 1 | 0 | 1 | 0 |
| InsightsToolset.TimingProfilerToolset | Unreal Insights 캡처 및 메모리 스냅샷 | 5 | 3 | 0 | 2 | 0 |
| LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | 레벨 시퀀스: 트랙, 섹션, 키, 재생 | 36 | 21 | 15 | 0 | 19 |
| LevelSequenceEditor.LevelSequenceEditorSubsystem | 레벨 시퀀스: 트랙, 섹션, 키, 재생 | 130 | 50 | 80 | 0 | 1 |
| MVVMToolset.MVVMToolset | 위젯용 뷰 모델 및 뷰 바인딩 | 35 | 14 | 18 | 3 | 14 |
| MaterialCostTools.MaterialCostToolset | 머티리얼 비용 그래프 및 명령 수 | 2 | 2 | 0 | 0 | 0 |
| MeshPartitionEditor.MeshPartitionToolsetSubsystem | 메시 파티션 및 모디파이어 | 3 | 2 | 1 | 0 | 0 |
| MetaHumanAnimatorScripting.MetaHumanAnimatorScriptingSubsystem | MetaHuman Animator, 캘리브레이션 및 깊이 | 25 | 8 | 17 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationAutoFrameSelector | MetaHuman Animator, 캘리브레이션 및 깊이 | 1 | 1 | 0 | 0 | 0 |
| MetaHumanCalibrationGenerator.MetaHumanCalibrationGenerator | MetaHuman Animator, 캘리브레이션 및 깊이 | 4 | 1 | 3 | 0 | 0 |
| MetaHumanDepthGenerator.MetaHumanDepthGenerator | MetaHuman Animator, 캘리브레이션 및 깊이 | 1 | 0 | 1 | 0 | 0 |
| MetaSoundToolset.MetaSoundAuthoringToolset | MetaSound 오디오 소스 및 패치 | 8 | 1 | 7 | 0 | 0 |
| NiagaraToolsets.NiagaraToolset_Assets | Niagara 이펙트: 시스템, 이미터, 모듈, 렌더러, 변수 | 3 | 3 | 0 | 0 | 3 |
| NiagaraToolsets.NiagaraToolset_Component | Niagara 이펙트: 시스템, 이미터, 모듈, 렌더러, 변수 | 4 | 2 | 2 | 0 | 4 |
| NiagaraToolsets.NiagaraToolset_Info | Niagara 이펙트: 시스템, 이미터, 모듈, 렌더러, 변수 | 1 | 1 | 0 | 0 | 1 |
| NiagaraToolsets.NiagaraToolset_System | Niagara 이펙트: 시스템, 이미터, 모듈, 렌더러, 변수 | 46 | 28 | 18 | 0 | 45 |
| OptimusScripting.DeformerGraphScriptingSubsystem | 디포머 그래프 | 62 | 8 | 54 | 0 | 11 |
| PCGEditor.PCGEditorSubsystem | 절차적 콘텐츠 생성: 그래프 및 스캐터 | 43 | 14 | 26 | 3 | 12 |
| PCGToolset.PCGSpatialToolset | 절차적 콘텐츠 생성: 그래프 및 스캐터 | 1 | 0 | 0 | 1 | 0 |
| PCGToolset.PCGToolset | 절차적 콘텐츠 생성: 그래프 및 스캐터 | 32 | 11 | 20 | 1 | 2 |
| PerfToolset.MemoryToolset | 프로세스 메모리 | 1 | 1 | 0 | 0 | 0 |
| PhysicsToolsets.PhysicsAssetToolset | 에셋: 찾기, 생성, 복사, 이동, 삭제, 태그, 저장 | 17 | 5 | 12 | 0 | 17 |
| RigMapperEditor.RigMapperAssetService | Rig Mapper: 정의, 채널, 그래프 | 10 | 1 | 7 | 2 | 1 |
| RigMapperEditor.RigMapperAuthoringSubsystem | Rig Mapper: 정의, 채널, 그래프 | 34 | 7 | 25 | 2 | 1 |
| RigMapperEditor.RigMapperDefinitionService | Rig Mapper: 정의, 채널, 그래프 | 8 | 8 | 0 | 0 | 1 |
| RigMapperEditor.RigMapperGraphService | Rig Mapper: 정의, 채널, 그래프 | 27 | 4 | 23 | 0 | 0 |
| SceneCaptureToolset.SceneCaptureToolset | 뷰포트 및 씬 스크린샷과 녹화 | 14 | 11 | 0 | 3 | 2 |
| SemanticSearchToolset.RenderToolset | 레벨의 시맨틱 검색 및 렌더링 | 3 | 0 | 0 | 3 | 0 |
| SemanticSearchToolset.SemanticSearchToolset | 레벨의 시맨틱 검색 및 렌더링 | 4 | 0 | 0 | 4 | 0 |
| SequenceValidator.SequenceValidatorSubsystem | 시퀀스 검증 규칙 | 2 | 2 | 0 | 0 | 0 |
| SequencerAnimTools.SequencerAnimToolsEditorLibrary | Sequencer 애니메이션 도구: 모션 트레일, 피벗 | 29 | 8 | 21 | 0 | 0 |
| SequencerScripting.MovieSceneBindingExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 9 | 5 | 4 | 0 | 5 |
| SequencerScripting.MovieSceneBindingTagExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 5 | 2 | 3 | 0 | 2 |
| SequencerScripting.MovieSceneConditionExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 9 | 3 | 6 | 0 | 3 |
| SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneEventTrackExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 2 | 0 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneFloatVectorTrackExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 2 | 1 | 1 | 0 | 0 |
| SequencerScripting.MovieSceneFolderExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 15 | 6 | 9 | 0 | 6 |
| SequencerScripting.MovieScenePropertyTrackExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 4 | 1 | 3 | 0 | 0 |
| SequencerScripting.MovieSceneSectionEasingExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 4 | 2 | 2 | 0 | 2 |
| SequencerScripting.MovieSceneSectionExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 63 | 31 | 32 | 0 | 23 |
| SequencerScripting.MovieSceneSequenceExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 50 | 26 | 24 | 0 | 24 |
| SequencerScripting.MovieSceneTimeWarpExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 6 | 4 | 2 | 0 | 0 |
| SequencerScripting.MovieSceneTrackExtensions | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 16 | 9 | 7 | 0 | 5 |
| SequencerScriptingEditor.SequencerToolsFunctionLibrary | Sequencer 스크립팅: 바인딩, 트랙, 섹션, 폴더, 조건 | 7 | 2 | 5 | 0 | 1 |
| SolarisEditor.VerseSourceEditorSubsystem | Verse 소스 파일: 읽기, 쓰기, 검색, 바꾸기 | 14 | 7 | 6 | 1 | 12 |
| SpatialProfilerToolset.ProfilerToolset | Spatial Profiler: 샘플링, 지표, 핫스팟 | 15 | 6 | 1 | 8 | 0 |
| TemplateSequenceEditor.TemplateSequenceEditorSubsystem | 템플릿 시퀀스 | 1 | 1 | 0 | 0 | 0 |
| ToolsetRegistry.AgentSkillToolset | 편집기 내 에이전트 스킬 | 4 | 2 | 2 | 0 | 0 |
| UMGEditor.UMGDebuggerSubsystem | 위젯 수명 로깅 | 6 | 2 | 4 | 0 | 2 |
| UMGEditor.WidgetBlueprintEditorSubsystem | 위젯 블루프린트: 위젯 트리, 텍스트, 애니메이션 | 45 | 15 | 30 | 0 | 26 |
| UnrealEd.EditorActorSubsystem | 편집기 액터 디스크립터 | 1 | 1 | 0 | 0 | 0 |
| ValkyrieEditor.ValkyrieLocalizationToolset | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 6 | 2 | 2 | 2 | 0 |
| ValkyrieEditor.ValkyrieProject | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 7 | 4 | 0 | 3 | 2 |
| ValkyrieEditor.ValkyrieProjectManager | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 14 | 10 | 0 | 4 | 9 |
| ValkyrieEditor.ValkyrieProjectSize | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 4 | 3 | 1 | 0 | 2 |
| ValkyrieEditor.ValkyrieRevisionControl | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 6 | 1 | 0 | 5 | 0 |
| ValkyrieEditor.ValkyrieTeamToolset | 프로젝트 관리: 참조, 크기, 팀, 리비전 컨트롤, 현지화 | 3 | 1 | 2 | 0 | 0 |
| ValkyrieFortniteToolset.MemoryCalculationToolset | Fortnite 프로젝트 도구: 메모리 계산, 플레이셋 | 7 | 7 | 0 | 0 | 7 |
| ValkyrieFortniteToolset.PlaysetEditorSubsystem | Fortnite 프로젝트 도구: 메모리 계산, 플레이셋 | 4 | 3 | 1 | 0 | 3 |
| ValkyrieFortniteToolset.SessionToolset | 세션: 시작, 중지, 변경 사항 푸시, 클라이언트 로그 읽기 | 10 | 5 | 0 | 5 | 7 |
| ValkyrieToolset.ValkyriePythonToolset | 프로젝트의 Python 스크립팅 활성화 | 2 | 0 | 0 | 2 | 0 |
| VerseFieldsToolset.VerseFieldsToolset | 위젯 및 디바이스에 노출되는 Verse 필드 | 13 | 3 | 10 | 0 | 7 |
| VerseTagsEditor.VerseTagsEditorSubsystem | 액터의 Verse 태그 | 5 | 3 | 2 | 0 | 3 |
| WidgetExecutor.WidgetExecutorSubsystem | 시뮬레이션된 입력(터치, 입력)으로 위젯 구동 | 24 | 3 | 5 | 16 | 0 |
| WidgetFinder.WidgetFinderSubsystem | 쿼리로 위젯 찾기 | 8 | 4 | 4 | 0 | 2 |
| WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | 위젯 트리 정적 검사 | 5 | 5 | 0 | 0 | 1 |
| editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | 블루프린트 diff | 3 | 0 | 3 | 0 | 0 |
| editor_toolset.toolsets.python_scripting.PythonScriptingTools | Python 심볼 및 실행 | 4 | 3 | 0 | 1 | 0 |
| geometry_toolset.geometry_ops.GeometryTools | 지오메트리 프리미티브 | 6 | 0 | 6 | 0 | 0 |

전체: 도구 세트 109개, 도구 1676개. MCP 엔진이 맵을 만드는 방식은 [MCP 엔진](ch:mcp-engine)을, UEFN 43.00의 도구 이름은 [도구 참조](ch:mcp-tool-reference)를 참고하세요.

## 이번 릴리스의 기준선

| 항목 | 값 | 출처 |
|---|---|---|
| 키트 버전 | 1.124.105 | KIT-VERSION |
| 맵의 UEFN 버전 | 6.0.0-61568780 | 저장된 맵, 2026-12-20 (라이브 에디터) |
| 도구 세트 | 109 | 저장된 맵 |
| 도구 | 1676 | 저장된 맵 |
| 키트의 테스트 파일 | 381 | tests/test_*.py, 이 스크립트로 집계됨 |
| 전체 테스트 스위트 결과 | 측정되지 않음 | 테스트 스위트는 이 장이 아니라 publish.cmd로만 실행됨 |
| 이 UEFN 버전에서 검증된 레시피 | 0건 기록됨 | 레시피 장부 |
