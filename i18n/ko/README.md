<!-- i18n: lang=ko source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](README.md)
<!-- /langs -->

<p><em>기계 번역본입니다. 수정 제안을 환영합니다. 영어 원문 기준 (버전 1.124.144).</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: AI 에이전트와 Fortnite 맵용 MCP 도구

[![라이선스: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![최신 릴리스](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![테스트](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub 스타](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse 코드](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![형식: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![마지막 커밋](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code 키트](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite 맵](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![사이트맵](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![다운로드](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![매핑된 UEFN MCP 도구](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![검증된 UEFN MCP 레시피](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI 에이전트](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![스킬](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![교훈](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team**은 AI 에이전트 팀과 함께 **UEFN**(Unreal Editor for Fortnite) 맵을 만들고, 테스트하고, 개선하는 무료 오픈소스 Claude Code 키트입니다. 게임을 설명해 주시면 팀이 계획을 세우고, **UEFN MCP**를 통해 게임을 만들고, **Verse** 코드를 작성하며, 두 명의 독립된 검토자와 함께 자체 작업을 점검합니다. 단계가 사용자의 몫일 때는 언제든 멈추고 확인을 요청합니다. 사용자 몰래 아무것도 삭제되지 않으며, 사용자가 말하기 전까지는 아무것도 게시되지 않습니다.

**[이 프로젝트의 아이디어](docs/PHILOSOPHY.md)** (5분) | **[이야기](docs/MANIFESTO.md)** | **[매뉴얼](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114는 끝이 아니라 **첫 번째 마일스톤**입니다. 아이디어에서 플레이 가능한 MVP까지의 전체 흐름과, 계속 개선해 나갈 기반을 담고 있습니다. 여기서 멈추지 않을 것입니다.

## 제공 기능

- **에이전트 35개, 각자 한 가지 역할** (팀 에이전트 20개, 실험실용 UEFN MCP 하위 에이전트 5개, 에디터 도구의 일부를 각각 담당하는 영역 에이전트 10개). 코드를 작성한 에이전트는 그 코드를 검토하지 않습니다.
- **계획 우선 루프.** 아이디어, 사양, 계획, 작업, 환경, 빌드, 감사, 전달 순서로 진행합니다. 작업은 두 명의 독립된 검토자가 동의해야만 완료로 처리되며, 사용자의 몫인 단계는 초록색이 아니라 "사용자 차례"로 표시됩니다.
- **UEFN MCP 전체를 매핑하고 추적합니다.** UEFN 6.0.0에서 도구 세트 109개와 도구 1676개를 확인했습니다(서버가 선언한 대로 읽기 668개, 쓰기 905개, 실행 103개. 43.00에서는 807개, 42.40에서는 388개). 이 목록은 스스로 찾아내고 비교하므로, 조용한 업데이트나 이름이 바뀐 도구도 알아챕니다. 모든 도구는 다음 다섯 가지 상태 중 하나에 속합니다. 이 UEFN에서 검증됨, 이전 UEFN에서 검증되었으며 여기서 재실행 예정, 응답됨, 시도되지 않음, 재실행 예정. 알려진 에디터 크래시 유발 도구는 실행이 거부됩니다.
- **무료 모델 키퍼, 기본으로 켜짐.** 작은 백그라운드 도우미가 무료 모델만 점검합니다(10분마다 한 번, 하루 최대 100회 호출, 유료 모델은 절대 사용하지 않으며 모든 라우터 모드에서 동일). 끄려면 콘솔의 Models 페이지에 있는 Keeper 스위치를 사용하거나 파일 `Claude/KEEPER-STOP`을 만드세요. 비용은 들지 않습니다.
- **게임 메커니즘 223개 카탈로그** (`/mechanic`): 각 메커니즘에 필요한 것, 경계 사례와 흔한 버그, 그리고 UEFN에서 구현하는 방법.
- **Agent Console.** 로컬 대시보드로, 누가 작업 중인지, 게임이 어디까지 왔는지, 사용자의 확인이 필요한 것이 무엇인지, 비용이 얼마인지 보여 주며, 게임을 자체 계획과 비교하는 Score 페이지도 있습니다.
- **사용자의 맵으로부터 학습합니다.** 데이터는 사용자의 컴퓨터에 보관됩니다. 교훈 공유는 선택 사항이며 기본적으로 비공개입니다.
- **Fab 모드**: 판매하는 제품용입니다. 키트가 패키지를 Epic의 규칙과 대조해 확인하고 상품 등록 정보와 사용자 매뉴얼을 작성하며, 제품에는 아무것도 설치하지 않습니다.
- **무료, MIT 라이선스**. 섬 하나든 쉰 개든 사용할 수 있습니다.

## 검증된 것과 그렇지 않은 것

실제 에디터에서 실행된 것과 오프라인으로만 확인한 것을 구분합니다. 모든 릴리스마다 이 표를 반복해서 싣습니다.

| 구성 요소 | 상태 |
|---|---|
| UEFN MCP 레시피 (614개 중 599개) | 각각 이전 UEFN(43.00 이하)의 실행 중인 에디터에서 실행되고 결과가 다시 읽혀졌습니다. 현재 UEFN 빌드(6.0.0)에서 검증된 것은 아직 없습니다. 검증은 UEFN 빌드 정보가 함께 기록된 경우에만 인정되므로, 이전 UEFN에서 검증된 것으로 표시하고 여기서 재실행할 수 있도록 두었습니다 |
| Chicken Roundup 파일럿 맵 (MCP로 제작, Verse 컴파일 성공, 참조 다시 읽음) | 실제 에디터에서 제작되고 결과가 다시 읽혔습니다. 플레이어가 참여하는 전체 라운드는 검증 중이며, 플레이가 완료되면 이 줄이 바뀝니다 |
| 콘솔 페이지, 설계 규칙, 키트 테스트 | 테스트와 `ui_lint.py`로 오프라인에서 확인됨. `tools/shoot_consoles.py`가 실제 브라우저에서 모든 페이지를 엽니다 |
| Fab 검사, 경제 시뮬레이터, 게임 잼 검사, 정적 Verse 검사 | 샘플 프로젝트에서 오프라인으로 확인됨 |

## 이 키트가 필요하지 않은 경우

- 장치 하나나 Verse 한 줄만 바꾸는 작업이라면 Claude Code에 직접 요청하세요. 10분짜리 수정에는 키트의 계획, 검토, 문서가 불필요한 부담입니다.
- 이미 Verse를 능숙하게 작성하고 어시스턴트 하나면 충분하다면 키트가 필요 없습니다. 키트는 여러 맵을 함께 관리하거나 감사 기록(audit trail)이 필요할 때 효과가 큽니다.
- 프로젝트가 UEFN이 아닙니다. 레시피, MCP 맵, 에이전트는 모두 Unreal Editor for Fortnite를 위한 것입니다.
- Claude Code를 사용하지 않거나 프로젝트에 추가 파일을 원하지 않습니다. 맵 프로젝트에는 `Claude/` 폴더와 프로젝트 규칙이 생성됩니다(Fab 제품에는 생성되지 않습니다).
- 토큰 사용량을 최대한 아끼고 싶습니다. 검토자 두 명과 지속적으로 갱신되는 문서는 일부러 토큰을 더 씁니다.

## 아이디어에서 플레이 가능한 게임까지

| 단계 | 입력 | Claude 작성 | 결정 |
|---|---|---|---|
| 아이디어, 장르, 명세 | `/spec "your idea"` | `GAME-SPEC.md` (5줄 루프, 스토리, 성공 기준, 위험, 출처) | 장르, 승인 1회 |
| 원칙과 계획 | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | 승인 1회 |
| 작업 | `/task-list` | `ROADMAP.md`의 작업 표 | 없음 |
| 점검 | `/consistency` | 읽기 전용 보고서 | 먼저 고칠 항목 |
| 환경과 플레이테스트 | `/environment`, `/environment --playtest` | 환경 현황, `PLAYTEST.md` | 직접 해야 하는 단계만 |
| 감사 | `/audit` | `AUDIT.md`: 작은 버그는 수정, 심각한 버그는 목록화 | 심각한 버그 각각의 처리 방법 |
| 배포 | `/delivery` | `DELIVERY-GATE.md` | 각 체크박스는 직접 체크, 비공개 릴리스 생성 |

### 파일럿 데모 체험

키트에는 Chicken Roundup이 포함되어 있습니다: 명세, 계획, 작업, 플레이테스트 체크리스트. **실제 맵은 사용하지 마세요.** 새 빈 UEFN 프로젝트를 만들고, 그 `Content` 폴더에서 Claude Code를 연 뒤 `/kit-update`를 실행하세요. 이후 `/demo`(직접 함께 진행) 또는 `/demo --auto`(AI가 모든 단계를 승인) 중 하나를 실행하세요. 문서 페이지의 스톱워치가 실행 시간을 측정합니다. 빨간색에서 멈추면 안내된 작업만 하고 계속 진행하세요.

## Agent Console

모든 페이지에 하나의 디자인 시스템을 적용합니다. 색은 상태를 뜻합니다(초록 완료, 주황 사용자 차례, 빨강 차단됨, 청록 실행 중, 회색 시작 전). 움직임은 최소화하고, 대비는 읽기 쉽게, 표현은 간단하게 합니다. [콘솔 디자인](docs/console/DESIGN.md)과 [콘솔 제품](docs/console/PRODUCT.md)을 참고하세요.

**콘솔**, 작업 중인 팀(데모 데이터):

![Agent Console](docs/images/agent-console.png)

**문서**, 아이디어부터 배포까지, 다음 작업과 사용자 차례 표시:

![문서 페이지, 계획 탭](docs/images/agent-console-docs-plan.png)

**스킬**, 사용자의 대기 항목과 키트가 학습한 내용:

![지식 페이지](docs/images/agent-console-skills.png)

**흐름**, 파이프라인을 보드로 보여주며 에이전트별 토큰 표시:

![흐름 페이지](docs/images/agent-console-flow-of-flows.png)

그 밖에: **통계**(시간과 토큰), **점수**(계획 기준으로 본 게임 평가, 기준별), **뉴스**(키트 변경 사항), **모델**(무료 라우팅과 키) 그리고 **Fab**(제품 패키지 준비 여부).

## 새로운 기능 (v1.108 - v1.124.150)

- **v1.124.108 ~ v1.124.150**: 자동 파이프라인에 켜기/끄기 스위치 하나와 작업 또는 릴리스별 스위치가 생겼고, 스스로 정리하며 로그를 순환합니다. 문제(Problems) 페이지에는 아직 남아 있는 문제만 표시합니다. 흐름 페이지에는 파이프라인이 하는 일을 항상 보여줍니다. 콘솔과 매뉴얼이 더 많은 언어로 제공됩니다(`i18n/`).
- **v1.124.107**: 워치독 테스트가 Claude Code나 OpenCode가 설치되지 않은 컴퓨터(GitHub 러너)에서도 통과합니다.
- **v1.124.95**: 키트는 UEFN 프로젝트에서만 동작하며, 직접 시작한 콘솔만 중지합니다. 포트만 점유한 프로그램은 중지하지 않습니다.
- **v1.124.94**: 자동 파이프라인이 자체 워커를 시작합니다(Claude Code headless 또는 설치된 OpenCode 중 하나, 설정 `pipeline.worker`). 워커 프로그램이 없으면 그 사실을 분명히 알려줍니다.
- **v1.124.92**: Cod가 스크립트로 모든 릴레이 패키지를 점유합니다(실행 폴더, 활성 임대, HEARTBEAT, 로드맵 작업). 작업 중에도 작업(Tasks) 페이지가 정확하게 표시됩니다.
- **v1.124.68**: 새로운 기능 페이지에서 게임 잼 카드가 제거되었고, 보류된 파일 목록은 자동으로 재시도합니다.
- **v1.124.67**: `exit`가 콘솔 서버와 파이프라인 가디언을 닫으며, 키트 업데이트 후 Stop 훅 오류가 해결되었습니다.
- **v1.124.66**: GitHub에서 릴리스 점검이 통과합니다. 멈춘 테스트가 더 이상 러너를 중단시키지 않으며, Windows 전용 reset-lab 테스트는 다른 플랫폼에서 건너뜁니다.

- **v1.124.61**: 라우터 보안 수정: 헤더 값이 더 이상 응답을 분할할 수 없고, 트랜스크립트 축소가 한 번의 패스로 텍스트를 읽으며, Origin 검사가 끝의 줄바꿈을 거부합니다.
- **v1.124.60**: 세 가지 비용 모드(유료/혼합/무료), 진행 상황 프로브가 시작된 패키지를 유지, 모델 키퍼 상한 해제, 워커별 핫 캐시, 가디언/워치독 수정, 단일 모델 결정 경로.

- **v1.119, 에이전트 영역별 하나씩.** 10개의 에이전트가 807개 에디터 도구 중 각자 한 영역을 맡습니다(읽기, 레벨과 PCG, 에셋, 디바이스, Scene Graph, Verse와 세션, UI, 이펙트와 오디오, 프로파일링, Sequencer). 가드가 각 에이전트를 자기 영역 안에 머물게 합니다.
- **v1.118, 메커닉.** 223개 메커닉 카탈로그(`/mechanic find`, `show`, `check` 포함), 9개 장르를 위한 90개 참조 레슨, 전달 게이트의 접근성 검사, 레슨 팩용 "모두 승인", Knowledge 숫자는 랩을 따릅니다.
- **v1.117, UEFN 43.00.** 새 도구 이름, 새로 추가되거나 이름이 바뀌거나 제거된 도구의 자동 감지, Epic의 스킬, 모든 릴리스의 `uefn-version-upgrade`, 퀘스트, 프로파일링과 PCG 스킬, Docs 페이지에 있는 각 릴리스의 루프 바, 콘솔이 워커의 스크립트를 봅니다.
- **v1.116, 정직한 검사.** 확인할 수 없었던 검사는 통과가 아니라 평가되지 않음으로 보고됩니다(전달 게이트, Score, `/kit-doctor`). 40KB를 넘는 문서는 전체가 아니라 부분별로 읽습니다.
- **v1.115, 장르 가이드와 설계 규칙.** 전략(타워 디펜스), 슈터, 데스런과 플랫포머, 어드벤처와 RPG, 시뮬레이션과 타이쿤, 그리고 서바이벌과 로그라이크의 시작 가이드, 7개 메커닉 레시피(루트 박스, 웨이브, 상점, 레벨, 욕구, 순서 단계, 체크포인트), 느낌, 레이아웃, 카메라와 사운드, 적에 대한 짧은 설계 규칙, Motion 버튼과 상단 전체의 빛 표시가 다시 작동합니다.
- **v1.114, 연구와 설계.** `/spec`와 `/game-plan`은 키트의 지식에서 시작하고 자신의 출처를 기록합니다. `/environment`은 당신만 할 수 있는 일을 나열합니다. 모든 콘솔 페이지에 하나의 디자인 시스템(`console-ui` 스킬과 `ui_lint.py`), 더 가벼운 펄스, 정렬된 숫자, 옆 줄무늬 없음. 아이디어와 철학을 글과 그림으로 담습니다.
- **v1.113, 명세에서 작업으로.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, 아이디어에서 시작.** 장르, 세 가지 변형, 측정 가능한 기준을 담은 `/spec`.
- **v1.111, 공유하는 모든 것을 위한 하나의 워크플로.** 레슨, 레시피, 스킬, MCP 증명이 상태와 버튼을 공유합니다.
- **v1.110, 탭별 Knowledge 페이지, LEARN, Fab 체크리스트.**
- **v1.109, Fab 제품, 경제 시뮬레이터, 안전한 편집**(에디터 잠금, 실행 취소 계획, 정적 Verse 검사).
- **v1.108, 잼과 Score 페이지 준비 완료**. 키트가 GitHub에서 스스로 업데이트됩니다.

모든 버전은 [CHANGELOG.md](CHANGELOG.md)에 있습니다.

## 시작하기

**[매뉴얼](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**을 읽으세요. 15분 빠른 시작, 전체 설정(컴퓨터마다 한 번, 그다음 프로젝트마다 한 번), 팀, 콘솔 페이지별 안내, 문제 해결이 담겨 있습니다. 콘솔 서버가 실행 중이면 같은 매뉴얼이 `http://127.0.0.1:8765/manual/`에서 키트 안에서도 실행됩니다. 설정에는 일부러 몇 가지 수동 단계가 있어서, 무엇이 설치되는지 직접 보실 수 있습니다.

## 저장소 구조

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## 기여

이슈와 풀 리퀘스트를 환영합니다. [`CONTRIBUTING.md`](CONTRIBUTING.md)을 참고하세요. 키트 자체에서 버그를 발견하면, 관련된 에이전트나 훅과 함께 기대한 동작과 실제 동작을 적어 이슈를 열어 주세요. [행동 강령](CODE_OF_CONDUCT.md)을 따라 주세요. 보안 문제는 [`SECURITY.md`](.github/SECURITY.md)에 설명된 대로 비공개로 보고해 주세요. Skills 메커닉의 설계 아이디어는 제3자 프로젝트에서 가져와 각색했습니다(MIT, `THIRD-PARTY-NOTICES.md` 참고).

## 라이선스

MIT, [`LICENSE`](LICENSE)을 참고하세요. 사용하고, 포크하고, 여러분 팀의 설정에 그대로 배포해도 됩니다.
