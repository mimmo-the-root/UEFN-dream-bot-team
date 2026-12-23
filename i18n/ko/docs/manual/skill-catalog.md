<!-- i18n: lang=ko source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../README.md)
<!-- /langs -->

<p><em>기계 번역본입니다. 수정 제안을 환영합니다. 영어 원문 기준 (버전 1.124.144).</em></p>

# 스킬 카탈로그

스킬은 Claude가 작업에 필요할 때만 읽는 작은 지식 폴더입니다. 각 스킬에는 Claude가 본문을 불러오지 않고도 언제 관련이 있는지 알 수 있도록 짧은 설명이 있고, 밀도 높은 본문이 있으며, 필요할 때만 불러오는 상세 정보용 `references/` 폴더가 있습니다. 그래서 세션 비용이 낮게 유지됩니다. 자신의 맵에서 배우는 스킬에 대해서는 [스킬과 교훈](ch:skills-and-lessons)을 읽어 보세요.

## 맵 만들기

| 스킬 | 제공하는 것 |
|---|---|
| `verse-patterns` | 재사용 가능한 Verse 관용구입니다: 상태 머신, 멀티플레이어 권한, 중앙 로깅과 타이머, 아이템 풀, 라운드 진행. 코더는 일반적인 패턴을 처음부터 작성하기 전에 해당 파일을 읽습니다. |
| `uefn-device-gotchas` | 개별 디바이스 유형의 특성입니다: DemoDisplay 크기와 방향, Elimination Manager와 Item Granter 타이밍, Storm Controller와 Player Spawner 배치. |
| `uefn-lessons` | 모든 프로젝트에서 나타난 Verse, UEFN, MCP 실수입니다. Verse를 작성하거나 디버깅하기 전에 읽고, 눈에 띄지 않는 문제가 발견되면 내용을 추가합니다. |
| `mcp-tool-contracts` | "MCP 서버를 통해 하고 싶은 작업"과 "그 작업에 맞는 정확한 도구"를 정리한 표입니다. 코더, QA, 부트스트랩 에이전트는 각자 점검 방법을 자신의 말로 설명하는 대신 모두 이 표를 사용합니다. |
| `performance-uefn-checklist` | 부트스트랩이 정적 검토를 할 때, 그리고 QA가 프레임 레이트를 확인할 때 사용하는 짧은 체크리스트입니다. |
| `brand-collections-uefn` | 프로젝트가 어떤 공식 Fortnite 컬렉션(TMNT, LEGO, Fall Guys 등)을 기반으로 만들어졌는지 인식하고, 새 컬렉션의 마커를 기록하는 방법을 알려줍니다. |
| `game-ui-designer` | 상점, 미션, 텔레포터 같은 게임 내 화면을 위한 스타일 가이드입니다. 아직 초안이며, 참고 예시를 추가하면서 계속 늘어납니다. |
| `ui-motion-decisions` | 게임 내 UI 순간에 애니메이션을 적용할지 결정한 뒤, 모션을 만들기 전에 목적, 빈도, 속성, 곡선, 지속 시간을 정합니다. |
| `motion-review` | 기존 UI 모션을 검토하고, 우선순위가 매겨진 발견 사항, 구체적인 수정안, BLOCK, APPROVE WITH CHANGES, APPROVE 중 하나의 판정을 반환합니다. |
| `motion-performance` | 원인, 가장 작은 수정안, 대상 하드웨어에서 이를 증명하는 측정 방법을 제시하여 끊기는 UEFN UI 모션을 진단합니다. |
| `motion-audit-plan` | 소스 파일을 건드리지 않고 UEFN 프로젝트 전반의 UI 모션을 감사하며, 우선순위가 정해지고 독립적으로 읽을 수 있는 수정 계획을 작성합니다. |
| `ui-stress-test` | UEFN 화면에 현실적인 최악의 경우 데이터를 입력하고, 개발 전용 demo/worst 전환 스위치를 노출하며, 수정하기 전에 무엇이 깨지는지 보고합니다. |
| `motion-vocabulary` | 모션 효과에 대한 모호한 설명을 정확한 용어, 가까운 대안, 그리고 UEFN에서 구현될 가능성이 높은 영역으로 바꿔 줍니다. |
| `verse-ui-kit` | Epic의 무료 Verse UI Kit으로 화면을 만들고 연결하는 방법입니다: 포커스, 게임패드, Back, 공용 클릭 이벤트, 그리고 Epic이 가이드를 업데이트했을 때 해야 할 일을 다룹니다. 아직 초안입니다. |
| `console-ui` | 키트의 공용 색상과 조각을 사용해 콘솔의 모든 페이지를 만들거나 변경하는 방법이며, 모든 페이지가 같은 모습과 리듬을 갖도록 합니다. `Claude/hooks/ui_lint.py`이 이를 점검합니다. |
| `dream-illustration` | README, 선언문, 철학 문서의 손그림 스타일과 이를 그리는 스크립트입니다. 새 그림이 기존 그림과 어울리도록 합니다. |
| `project-scoring` | 콘솔의 Score 페이지가 계획 대비 프로젝트를 측정하는 방식입니다: 각 기준이 무엇을 세는지, 작업이 기준과 어떻게 연결되는지, 새 기준이 어떻게 제안되고 승인되는지 설명합니다. |
| `fab-product` | Fab 제품을 준비합니다: 패키지가 Epic의 규칙에 맞는지 확인하고, 코드로부터 Documentation과 FabListing 텍스트를 만들며, 깔끔한 zip 파일을 작성합니다. |
| `economy-sim` | 숫자로 타이쿤 또는 아레나 경제를 계획합니다: 각 마일스톤에 얼마나 걸리는지, 어떤 발전기가 구매할 가치가 전혀 없는지 알려줍니다. 순수 계산이며 에디터는 필요하지 않습니다. |
| `genre` | 실제 맵에서 채워지는 나의 장르 스킬입니다. [스킬과 교훈](ch:skills-and-lessons)을 참고하세요. |
| `uefn-disciplines` | 색인입니다: 개념(피드백, 레이아웃, 카메라, 적, 웨이브, 상점, 퀘스트)이나 장르를 말하면 어떤 스킬이나 레시피를 읽어야 하는지 알려줍니다. |
| `game-feel-uefn` | 소리, 효과, 화면 텍스트를 겹겹이 쌓은 피드백이며, 각 이벤트의 중요도에 비례합니다. |
| `uefn-pcg` | MCP로 만든 PCG 그래프를 사용해 영역에 소품, 나무, 바위를 흩뿌립니다: 순서, 배치 함정, 소유자에게 무엇을 물어볼지 다룹니다. |
| `uefn-profiling` | MCP를 통해 성능을 측정합니다: Spatial Profiler 지표와 핫스팟, Insights 트레이스와 메모리 스냅숏, 그리고 무엇을 보고해야 하는지 다룹니다. |
| `uefn-asset-budget` | 생성되거나 가져온 소품의 관문입니다: 삼각형 범위, 머티리얼 하나, 단순 충돌, 텍스처 크기, 센티미터 단위 스케일, 에디터 테스트, 기록. |
| `uefn-quests` | UEFN 43.00에서 게시할 수 있는 Verse Progression API로 만드는 커스텀 퀘스트입니다: 조각, 워크플로, 컴파일 오류와 해결 방법, 최소 예제. |
| `uefn-version-upgrade` | 새 UEFN 릴리스(약 15일마다)를 위한 절차입니다: Verse API와 도구를 비교하고, 버전 정보를 담은 키트의 몇몇 위치를 업데이트하며, 게시 전에 프로젝트를 확인합니다. 릴리스별 노트이며, 43.00이 가장 먼저 나옵니다. |
| `uefn-epic-skills` | MCP가 제공하는 Epic 자체 에디터 스킬(PCG, Sequencer, MetaSound, 조명, 생성 미디어)을 언제 읽어야 하는지, 그리고 Epic의 스킬과 키트의 스킬이 모두 적용될 때 어느 쪽이 우선하는지 알려줍니다. |
| `level-design-uefn` | 블록아웃을 먼저 하고, 실제 캐릭터로 크기를 재며, 긴장과 휴식의 속도를 맞추고, 테스트하기 전에 가르치는 관문을 두며, 막다른 길을 만들지 않습니다. |
| `camera-audio-uefn` | 카메라를 언제 바꾸고 어떻게 되돌려 주는지, 그리고 알아듣기 쉬운 상태를 유지하는 오디오 믹스를 다룹니다. |
| `game-ai-uefn` | 적과 생물의 역할, 수, 압박, 그리고 맵을 빠르게 유지하는 방법입니다. |

## 토큰 사용량 줄이기

| 스킬 | 제공하는 것 |
|---|---|
| `token-aware-coding` | 모든 에이전트를 위한 습관: 파일 전체를 읽는 대신 대상을 좁혀 검색하기, 파일을 정확하게 언급하기, 이미 컨텍스트에 있는 내용을 다시 읽지 않기. |
| `docs-librarian` | 문서 변경을 위한 한 번에 처리 규칙: 변경 사항을 분류하고, 건드린 모든 파일(콘솔, 매뉴얼, CHANGELOG, 릴리스 텍스트)을 업데이트한 뒤, 한 번 빌드하고 점검하고, 다섯 줄로 보고하기. |
| `second-brain-query` | 답변을 짧게 유지하도록 두 번째 두뇌에 좁게 질문하는 규칙과, 토큰을 소모하지 않는 무료 점검(`status`, `done`, `quotes`, `links`, `hot`). |
| `discover-retention` | 디스커버리가 사용하는 신호(이탈률, QPTR 등)에 대한 사실과, 시도한 리텐션 아이디어 및 그 결과 기록. |

## 맵 성장시키기

이 여덟 가지 스킬은 맵이 만들어진 뒤에 일어나는 일을 다룹니다. 맵이 발견되고, 클릭되고, 더 오래 플레이되고, 다시 방문되는 과정입니다. 스킬 이름을 알 필요는 없습니다. **growth-manager**에게 평범한 말로 이야기하세요(*출시 계획을 도와줘*, *CTR이 왜 낮아?*, *이 맵의 썸네일을 써줘*). 그러면 적절한 순서로 스킬 하나를 고르거나 여러 개를 연결합니다. 직접 스킬 이름을 지정할 수도 있습니다: *이 작업에 fortnite-thumbnail-pro 스킬을 사용해줘*.

| 스킬 | 사용 시점 |
|---|---|
| `fortnite-analytics-coach` | 크리에이터 포털 수치(CTR, 플레이 시간, 1일차 및 7일차 리텐션, CCU)를 붙여넣거나 성과 분석을 요청할 때. 우선순위가 정해진 계획을 반환합니다. |
| `fortnite-competitor-analyzer` | 내 장르에서 무엇이 효과적인지 물을 때. 공개 트래커의 상위 맵을 분석해 차별화할 수 있는 지점을 찾습니다. |
| `fortnite-marketing-launch` | 출시를 앞두고 있거나 라이브 맵을 더 밀어주고 싶을 때. 콘텐츠 캘린더가 포함된 출시 전, 출시, 출시 후 계획. |
| `fortnite-retention-gamedesign` | 플레이어가 너무 일찍 떠날 때. 온보딩, 핵심 루프, 진행, 페이싱에 대한 설계 수준의 수정. |
| `fortnite-social-trailer` | 강력한 첫 1초를 중심으로 만든 트레일러 스크립트, 숏폼 훅, 캡션. |
| `fortnite-thumbnail-pro` | Epic의 규칙(1920x1080, 낚시성 문구 금지)을 지키는 썸네일 컨셉과 생성 프롬프트. |
| `fortnite-title-description` | 제목, 설명, 장르, 태그 4개, 플레이 방법 3줄을 글자 수 확인과 함께 담은 전체 게시 패키지, 그리고 커뮤니티 블로그 글. |
| `fortnite-update-writer` | 플레이어가 돌아오고 싶게 만드는 패치 노트, 짧은 디스코드 버전, 공지. |
| `fortnite-growth-lessons` | 성장 작업에서 실제로 효과가 있었던 것과 실패한 것을 기록한 공유 기록. 위의 여덟 가지 스킬을 쓰기 전에 읽고, 실제 결과가 확인되면 확장합니다. |

> **참고** `growth-manager`은 Verse나 디바이스를 건드리지 않으며, `STATUS.md`, `ROADMAP.md`, `BUGS.md`을 절대 작성하지 않습니다.

## UEFN MCP 스킬

Epic의 MCP에 있는 388개 도구로 만든 14개 스킬이며, 실험실 프로젝트에서 테스트했습니다. 영역별 상세 내용, 각각 `verified` 또는 `unverified` 상태가 붙은 레시피, 커버리지 보고서는 `mcp-tool-contracts` 참고 자료에 있습니다.

| 스킬 | 제공하는 기능 |
|---|---|
| `uefn-mcp-lab-guard` | 에이전트가 실험 프로젝트에서 MCP 도구를 안전하게 시도하는 방법: GUID 경로 형식, 가드가 거부하는 것과 그 이유. 거부는 절대 우회하지 않습니다. |
| `uefn-validation-failure-diagnosis` | `StartSession`가 `Validation failed` 오류로 실패할 때 해야 할 일(예: 남아 있는 TargetPoint 액터)과 검증 로그를 읽는 방법. |
| `uefn-create-use-remove-one-script` | 테스트 오브젝트를 스크립트 호출 하나(ONE)로 만들고, 사용하고, 제거합니다. 실패하더라도 레벨에 잔여물이 남지 않습니다. |
| `uefn-mcp-heavy-calls` | 대용량 MCP 읽기와 쓰기의 비용 한도: 어떤 호출이 느리거나 큰지, 그리고 일괄 처리하거나 필터링하는 방법. 가장 나쁜 두 가지는 훅에서도 거부됩니다. |
| `uefn-ui-widgets` | MCP를 통한 위젯 블루프린트: 위젯 트리, 텍스트, Verse 필드, MVVM 바인딩, 애니메이션. |
| `uefn-assets-data` | MCP로 에셋과 데이터 테이블을 만들고, 찾고, 복사하고, 이동하고, 삭제합니다. |
| `uefn-editor-logs` | 작업 후 새로 추가된 에디터 로그 줄만 읽습니다. 로그 필터와 클라이언트 로그 한도. |
| `uefn-level-devices` | 액터와 디바이스, 태그, 폴더, 이벤트 바인딩, 엔티티, 디바이스 속성을 배치하고 편집합니다. |
| `uefn-editor-dispatch` | 에디터 쓰기를 위한 하나의 검사 관문: 아일랜드를 확인하고, 건드리는 리소스의 이름을 밝히고, 충돌을 직렬화하고, 다시 읽어 확인합니다. |
| `uefn-plan-verify` | Done.when 검사가 적힌 작은 작업 단위로, 진단(Diagnose), 수정(Fix), 독립적인 증거를 통한 검증(Verify)을 수행합니다. |
| `uefn-private-publish` | 비공개 아일랜드 빌드를 업로드하고, 접근 코드를 보관하며, 게시 가능하다고 말하기 전에 클라이언트에서 검증합니다. |
| `uefn-safe-verification` | 일회용 상태에서 빌드나 스크립트를 검증합니다. 결과를 다시 읽고, 소유자의 프로젝트에 흔적을 남기지 않습니다. |
| `uefn-agent-discipline` | 효율성과 증거 규칙: 읽기는 일괄 처리하고, 검색은 한 번만 하며, 담당 범위를 지키고, 매핑된 도구를 우선 사용하며, 결과를 입증합니다. |
| `uefn-verse-build` | MCP를 통해 Verse를 읽고, 쓰고, 빌드하고, 수정합니다: 쓰기, BuildAll, 오류 읽기, 수정 루프. |
| `uefn-session-regression` | 에디터 내 플레이 스모크 테스트: StartSession, StartGame 준비 상태, 로그 판정, StopGame, StopSession. |
| `uefn-scripting-batch` | 서버 측 스크립트 하나에서 MCP 호출을 다섯 개 이상 실행하는 방법과 함정(롤백 없음, 스크립트 내부에서 가드가 보지 못함). |
| `uefn-materials` | 머티리얼과 머티리얼 인스턴스: 생성, 파라미터, 부모, 사용 플래그. |
| `uefn-vfx-niagara` | Niagara 시스템과 이미터: 생성, 모듈 추가 및 설정, 읽기와 복원. |
| `uefn-physics-mesh` | MCP를 통한 스태틱 및 스켈레탈 메시, 피직스 에셋, 텍스처. 거부되거나 충돌하기 쉬운 것으로 알려진 도구도 포함합니다. |
| `scenegraph` | Verse에서 Scene Graph 엔티티, 컴포넌트, Entity Prefab 다루기: 스폰, 쿼리, 인벤토리 지급, 카메라, 서버 권한 아래에서의 다시 읽기. |
| `virtualpointer` | 크로스플랫폼 포인터 입력: TouchMapping, PointerSelect/PointerZoom, 탭 및 스와이프 제스처, 화면 디프로젝션과 월드 트레이스. |
| `localization` | 프로젝트 현지화, PO 내보내기, 검토된 자동 및 수동 번역, L10N 에셋, 현지화 가능한 Verse 또는 UMG 문구. |
| `animation` | 스켈레탈 애니메이션 가져오기, 리타게팅, 베이크 및 재생: Mixamo/FBX, IK Rig, AnimSequence, Animated Mesh 디바이스, 플레이어 애니메이션 컨트롤러. |
| `playtester` | 단계별 스크립트, 단계별 증거, 동시 테스터를 활용한 짧은 관찰형 플레이테스트로 플레이어가 실제로 보고 하는 것을 판단합니다. |
| `asset-authoring` | 통합 3D 제작 경로: 에셋을 모델링, 스컬프트, UV, PBR, 리그 작업하고 QA한 뒤, UEFN 예산에 맞춰 확인하고 내보냅니다. |
| `blender` | MCP를 통한 Blender: 씬 점검, bpy 편집 실행, UV·머티리얼·충돌 정리, UEFN용 축과 스케일을 명시해 내보내기. |
| `asset-optimization` | 가져오기 전 예산 게이트: 삼각형 수, 머티리얼 하나, 단순 충돌, 텍스처 크기, 센티미터 스케일, LOD, 에디터 판정. |
| `unreal-export` | Blender에서 UEFN으로 내보내기: UCX 충돌 이름 규칙, 적용된 변환, 안정적인 소켓과 본, LOD, 머티리얼 슬롯, 가져온 후 점검. |
| `islandsettings` | 세션 핵심 설정: MaxPlayers, 시작 클래스, 팀 및 스폰 규칙, 슬롯마다 Player Spawn Pad 하나, 로비 가득 참 확인. |
| `metahuman` | UEFN용 MetaHuman 파이프라인: Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner 연결, 얼굴/몸 애니메이션, 그루밍 예산. |
| `tester` | 반복 가능한 UEFN 테스트: 디바이스 그래프 시뮬레이션, Verse 하네스 어서트, 정리 및 기록된 판정이 포함된 세션 프로브. |
| `game-design-review` | 분야 간 디자인 분류: 밋밋하거나 둔하거나 불공정하다는 피드백을 담당 스킬과 증거가 붙은 우선순위 높은 수정 세 가지로 바꿉니다. |
| `balance-check` | 지나치게 강한 선택지, 깨진 진행, 지배적 전략을 찾아, 반복 가능한 검사와 함께 조정 값 하나로 고칠 방법을 제시합니다. |
| `art-bible` | 아일랜드용 한 페이지 비주얼 계약: 게임플레이 인상, 형태 언어, 팔레트, 표면, UI 톤, 인수 기준. |
| `asset-audit` | 프로젝트 전체 에셋 목록: 이름 규칙 이탈, 중복, 고아 에셋, 누락된 참조, 검토 가능한 우선순위 정리 계획. |
| `content-audit` | 디자인 대비 아일랜드 격차 표: 약속한 기능과 구현된 기능 비교, 부분 구현, 임시 구현 또는 문서화되지 않은 항목을 플레이어 영향 순으로 정렬. |
| `playtest-report` | 구조화된 플레이테스트 증거: 단계별 결과, 심각도, 시스템, 수정 하나, 다음 실행을 위한 입증 단계 하나. |
| `soak-test` | 메모리 누수, FPS 저하, 반복 스폰 버그, 늦게 들어오는 플레이어, 반복 피로를 점검하는 장시간 세션 UEFN 프로토콜. |
| `security-audit` | 보상, 인벤토리, 숨은 상태에 대한 악용 경로 검토: 클라이언트 신뢰, 반복 트리거, 권한 및 검증 수정. |
| `vertical-slice` | 가장 작은 완전한 플레이 가능 아일랜드: 루프 하나, 구역 하나, 조우 하나, 보상 하나, 그리고 명확한 진행/수정/중단 판정. |
| `review-all-gdds` | 문서 간 충돌 매트릭스: 상충하는 규칙, 지배적 전략, 의존성 격차, 기둥 이탈 및 담당자 결정. |
| `prototype` | 사전에 작성된 신호와 PROCEED / PIVOT / KILL 판정을 갖춘, 하나의 디자인 가설에 대한 가장 저렴한 일회용 테스트. |
| `uefn-editor-automation` | 설치된 Python 에디터 자동화에 대한 안전한 지도: 일괄 편집, 레벨 상태, 아레나, Verse 브리지와 특이 사항, 공식 MCP 우선. |

이전 시도가 거부되었습니다: 제목 개수가 다릅니다; 남은 영어: 이것은 번역할 수 없습니다. 입력은 이전의 실패한 시도이며 잘린 m

## 디자인 리뷰, 테스트, 아트 및 모션

| Skill | What it gives you |
|---|---|
| `art-bible` | 에셋 제작 전에 UEFN 또는 Fortnite 아일랜드의 시각 규칙을 정의합니다. 실루엣, 팔레트, 형태 언어, 표면 처리, UI 톤, 인수 기준을 포함합니다. |
| `asset-audit` | UEFN 프로젝트의 에셋 목록을 감사합니다. 이름 불일치, 중복 또는 고아 콘텐츠, 누락된 참조, 잘못된 폴더, 깨진 종속성을 찾습니다. |
| `asset-authoring` | 통합된 Blender 기반 저작 엔진으로 3D 에셋을 만들고 출시합니다. 하드 서피스, 스컬프트, 리토폴로지, UV, PBR, 리그, 애니메이션, QA를 다루며 UEFN, UE, Unity, Godot, Roblox 또는 출력용으로 내보냅니다. |
| `asset-optimization` | 가져오기 전에 소품이나 머티리얼을 UEFN 예산과 비교합니다. 삼각형 범위, 머티리얼 하나, 단순 충돌, 텍스처 크기, 센티미터 단위 스케일, LOD, 에디터 테스트를 확인합니다. |
| `balance-check` | UEFN 또는 Fortnite 게임의 밸런스 문제를 찾습니다. 과도하게 강하거나 쓸모없는 선택지, 깨진 진행, 지배적 전략, 불공정한 보상을 포함합니다. 반복 가능한 점검과 함께 짧은 순위별 수정 목록을 제공합니다. |
| `blender` | MCP를 통해 UEFN 에셋 작업용 Blender를 제어합니다. 씬을 검사하고, bpy 작업을 실행하며, FBX 또는 glTF를 가져오고 내보내며, 머티리얼, UV, 충돌을 설정합니다. 깔끔한 Blender 씬에 의존하는 여러 예술 하위 스킬도 연결합니다. |
| `content-audit` | 게임 디자인 문서가 약속한 내용과 UEFN 프로젝트의 실제 내용을 비교합니다. 발표된 모드, 레벨, 캐릭터, 아이템, 메커니즘 중 빠졌거나 일부만 구현된 것을 찾습니다. |
| `game-design-review` | UEFN 또는 Fortnite 게임 아이디어, 프로토타입, 디자인 문서를 여러 분야에 걸쳐 검토합니다. 밋밋함, 둔함, 불공정함 같은 모호한 피드백을 짧고 우선순위가 정해진 수정 목록으로 바꿉니다. |
| `islandsettings` | UEFN 아일랜드 세션의 핵심을 설정합니다. MaxPlayers, 시작 클래스, 팀, 스폰 규칙을 다루며, 플레이어 슬롯마다 Player Spawn Pad 하나를 반드시 짝지웁니다. |
| `localization` | UEFN 아일랜드를 현지화합니다. 프로젝트 설정, Export Localization PO 파일, 자동 및 수동 번역, L10N 에셋 폴더, 실제로 번역할 수 있는 Verse 또는 UMG 텍스트를 다룹니다. |
| `metahuman` | UEFN용 MetaHuman 캐릭터를 만들고 조립합니다. MetaHuman Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner 연결, 얼굴 및 신체 애니메이션, 그루밍 연출을 포함합니다. |
| `motion-audit-plan` | UEFN 프로젝트의 모든 UI 모션을 감사하고, 원본 파일을 바꾸지 않고 우선순위가 정해진 독립형 수정 계획을 작성합니다. |
| `motion-performance` | UEFN에서 끊기거나 프레임이 떨어지는 UI 모션을 진단합니다. 원인을 명확히 짚고, 범위가 정해진 수정안과 그 수정을 증명하는 측정 방법을 제공합니다. |
| `motion-review` | 기존 UEFN 프로젝트의 UI 모션을 검토합니다. 순위가 매겨진 발견 사항, 구체적인 수정안, 명확한 판정을 제공합니다. |
| `motion-vocabulary` | 모션 효과에 대한 모호한 설명을 정확한 용어와 가까운 대안으로 바꾸고, 이를 UEFN 구현 지점에 연결합니다. |
| `playtest-report` | 원시 플레이테스트 메모, 녹화, 관찰 내용을 구조화된 UEFN 보고서로 정리합니다. 단계별 근거, 심각도, 관련 원칙, 구체적인 수정안, 다음 실행을 위한 증명 단계를 포함합니다. |
| `playtester` | 한 명 이상의 테스터와 실제로 관찰 가능한 플레이테스트를 진행합니다. 약 1초마다 한 가지 동작을 담은 짧은 단계 스크립트를 쓰고, Fortnite, UEFN, UE 또는 Godot 빌드에서 반응을 기록합니다. |
| `prototype` | 한 가지 디자인 질문에 답할 수 있는 가장 저렴한 일회용 빌드로 게임 아이디어를 테스트합니다. 명확한 PROCEED, PIVOT, KILL 판정을 제공합니다. |
| `review-all-gdds` | 여러 UEFN 디자인 문서를 교차 검사합니다. 모순, 충돌하는 규칙, 지배적 전략, 종속성 공백, 아일랜드 핵심 원칙에서 벗어난 부분을 찾습니다. |
| `scenegraph` | Verse에서 UEFN Scene Graph 엔티티, 컴포넌트, Entity Prefab을 만들고 연결합니다. 읽기 검증과 권한 검사를 포함합니다. |
| `security-audit` | UEFN 아일랜드를 치트, 클라이언트 측 신뢰, 익스플로이트 경로, 저장 또는 점수 조작, 플레이어 간 정보 유출 측면에서 검토합니다. 서버 권한 기반 수정안을 제공합니다. |
| `soak-test` | 더 긴 UEFN 세션을 실행해 짧은 스모크 테스트가 놓치는 문제를 찾습니다. 메모리 증가, FPS 저하, 반복 스폰 버그, 루프의 피로감, 세션 후반의 예외 상황을 포함합니다. |
| `tester` | UEFN 테스트 스위트를 실행합니다. 수동 플레이테스트 없이 디바이스 그래프 시뮬레이션, Verse 하네스 어서트, 세션 프로브로 디바이스와 로직을 검증합니다. |
| `uefn-editor-automation` | 설치된 UEFN용 Python 자동화 패키지를 안전한 게임 제작 작업에 연결합니다. 레벨 상태 점검, 절차적 아레나, 에셋 정리, Verse 브리지, 문서화된 에디터 특이 동작을 다루며, Epic의 공식 MCP를 우선합니다. |
| `ui-motion-decisions` | 게임 내 UI 순간에 애니메이션을 적용할지 결정한 뒤, UEFN 화면에 맞게 목적, 빈도, 속성, 곡선, 지속 시간을 정합니다. |
| `ui-stress-test` | 현실적인 최악의 데이터로 UEFN 인터페이스 화면에 부하를 주고, 수정하기 전에 모든 깨짐을 보고합니다. |
| `unreal-export` | Blender 에셋을 Unreal 및 UEFN으로 내보내며 중요한 호환성 세부 사항을 다룹니다. UCX 충돌 이름 규칙, LOD, 소켓, 스켈레탈 메시, 머티리얼 슬롯, 가져오기 후 점검을 포함합니다. |
| `vertical-slice` | UEFN 아일랜드의 가장 작은 완전한 플레이 가능 슬라이스를 만듭니다. 핵심 루프, 한 구역, 한 전투, 최소한의 UI, 한 가지 보상을 포함하여 팀이 콘텐츠를 늘리기 전에 실제 게임을 판단할 수 있게 합니다. |
| `virtualpointer` | Verse Enhanced Input으로 UEFN에 크로스 플랫폼 포인터 입력을 추가합니다. TouchMapping, PointerSelect, PointerZoom, 스와이프 및 탭 제스처, 화면 디프로젝션, 월드 트레이스를 포함합니다. |

## 위치

사용자 수준 스킬은 `~/.claude/skills/<name>/`에 설치됩니다. 키트는 직접 추가한 스킬을 삭제하지 않습니다. 프로젝트는 자체 `.claude/agents/` 폴더에 같은 이름의 에이전트를 넣어 모든 에이전트를 재정의할 수 있습니다. 이 경우 프로젝트의 버전이 우선하며, 해당 프로젝트에서만 적용됩니다.
