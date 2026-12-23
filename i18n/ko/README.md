<!-- i18n: lang=ko source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](README.md)
<!-- /langs -->

<p><em>기계 번역본입니다. 수정 제안을 환영합니다. 영어 원문 기준 (버전 1.124.144).</em></p>

<p align="center"><img src="docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: Fortnite 맵을 위한 AI 에이전트와 MCP 도구

[![라이선스: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![최신 릴리스](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![테스트](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub 스타](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse 코드](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![형식: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![마지막 커밋](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code 키트](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite 맵](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![사이트맵](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![다운로드](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![매핑된 UEFN MCP 도구](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![검증된 UEFN MCP 레시피](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI 에이전트](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![스킬](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![교훈](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team**은 AI 에이전트 팀과 함께 **UEFN**(Unreal Editor for Fortnite) 맵을 만들고, 테스트하고, 개선하는 무료 오픈소스 Claude Code 키트입니다. 게임을 설명하면 팀이 계획을 세우고, **UEFN MCP**를 통해 만들고, **Verse** 코드를 작성합니다. 두 명의 독립적인 검토자가 결과물을 확인하며, 사용자의 몫인 단계에서는 멈춰서 질문합니다. 사용자 몰래 아무것도 삭제되지 않으며, 사용자가 말하기 전에는 아무것도 게시되지 않습니다.

**[이 키트의 아이디어](docs/PHILOSOPHY.md)**(5분) | **[이야기](docs/MANIFESTO.md)** | **[매뉴얼](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114는 **첫 번째 이정표**이지 끝이 아닙니다. 아이디어에서 플레이 가능한 MVP까지의 전체 흐름과, 계속 개선할 수 있는 기반을 제공합니다. 여기서 멈추지 않을 것입니다.

## 제공되는 것

- **35개의 에이전트, 각자 하나의 역할**(팀 에이전트 20개, 실험실용 UEFN MCP 하위 에이전트 5개, 편집기 도구의 각 영역을 맡는 영역 에이전트 10개). 코드를 작성하는 에이전트는 그 코드를 검토하지 않습니다.
- **계획 우선 흐름.** 아이디어, 명세, 계획, 작업, 환경, 빌드, 감사, 전달 순서로 진행합니다. 작업은 두 명의 독립적인 검토자가 동의해야 완료되며, 사용자의 몫인 단계는 초록색이 아니라 "your turn"(사용자 차례)으로 표시됩니다.
- **UEFN MCP 전체를 매핑하고 따릅니다.** UEFN 6.0.0에서 109개의 도구 세트와 1676개의 도구를 확인했습니다(서버가 선언한 대로 읽기 668개, 쓰기 905개, 실행 103개. 43.00에서는 807개, 42.40에서는 388개). 키트가 스스로 찾아 비교하므로 조용한 업데이트나 이름이 바뀐 도구도 감지합니다. 모든 도구는 다섯 가지 상태 중 하나에 속합니다(이 UEFN에서 검증됨, 이전 UEFN에서 검증되었고 여기서 재실행 가능, 응답 완료, 시도하지 않음, 재실행 대기). 알려진 편집기 충돌 도구는 실행이 거부됩니다.
- **기본으로 켜져 있는 무료 모델 관리자.** 작은 백그라운드 도우미가 무료 모델만 확인합니다(10분마다 한 라운드, 하루 최대 100회 호출, 유료 모델은 절대 사용하지 않으며, 모든 라우터 모드에서 동일). 끄려면 콘솔의 모델 페이지에 있는 Keeper 스위치를 사용하거나 파일 `Claude/KEEPER-STOP`을 만드세요. 비용은 들지 않습니다.
- **게임 메커니즘 카탈로그 223개**(`/mechanic`): 각 메커니즘에 필요한 것, 예외 상황, 흔한 버그, 그리고 UEFN에서 구현하는 방법을 담고 있습니다.
- **Agent Console.** 로컬 대시보드입니다. 누가 작업 중인지, 게임이 어느 단계에 있는지, 무엇이 사용자를 기다리는지, 비용이 얼마인지 보여주며, 게임을 자체 계획과 비교하는 Score 페이지가 있습니다.
- **사용자의 맵에서 배웁니다.** 데이터는 사용자의 컴퓨터에 보관됩니다. 교훈 공유는 선택 사항이며 기본적으로 비공개입니다.
- **판매용 제품을 위한 Fab 모드.** 키트가 패키지를 Epic의 규칙과 대조해 확인하고, 상품 등록 설명과 사용자 매뉴얼을 작성합니다. 제품에는 아무것도 설치하지 않습니다.
- **무료, MIT 라이선스.** 섬 하나든 50개든 사용할 수 있습니다.

## 검증된 것과 아닌 것

실제 편집기에서 실행된 것과 오프라인에서만 확인된 것을 구분합니다. 모든 릴리스에서 이 표를 반복합니다.

| 구성 요소 | 상태 |
|---|---|
| UEFN MCP 레시피(614개 중 599개) | 각각 이전 UEFN(43.00 이하)의 실제 편집기에서 실행되고 결과가 다시 읽혔습니다. 현재 UEFN 빌드(6.0.0)에서는 아직 검증되지 않았습니다. 검증은 UEFN 빌드 기록과 함께 있을 때만 인정되므로, 이전 UEFN에서 검증되었고 여기서 재실행할 수 있는 것으로 표시합니다 |
| Chicken Roundup 파일럿 맵(MCP를 통해 제작, Verse 컴파일 성공, 참조 다시 읽기 성공) | 실제 편집기에서 제작되고 다시 읽혔습니다. 플레이어와 함께하는 전체 라운드는 검증 중이며, 플레이가 끝나면 이 줄을 변경합니다 |
| 콘솔 페이지, 설계 규칙, 키트 테스트 | 테스트 및 `ui_lint.py`로 오프라인 확인. `tools/shoot_consoles.py`가 실제 브라우저에서 모든 페이지를 엽니다 |
| Fab 검사, 경제 시뮬레이터, 잼 검사, 정적 Verse 검사 | 샘플 프로젝트로 오프라인 확인 |

## 이 키트가 필요 없는 경우

- 장치 하나나 Verse 한 줄만 바꾸는 경우입니다. Claude Code에 직접 물어보세요. 10분짜리 수정에 키트의 계획, 검토, 문서는 불필요한 부담입니다.
- Verse를 능숙하게 작성하고 있고 어시스턴트 하나로 충분한 경우입니다. 키트는 여러 맵을 동시에 다루거나 감사 기록이 필요할 때 효과가 큽니다.
- 프로젝트가 UEFN이 아닌 경우입니다. 레시피, MCP 맵, 에이전트는 모두 Unreal Editor for Fortnite를 위한 것입니다.
- Claude Code를 사용하지 않거나 프로젝트에 추가 파일을 원하지 않는 경우입니다. 맵 프로젝트에는 `Claude/` 폴더와 프로젝트 규칙이 생성됩니다(Fab 제품에는 생성되지 않습니다).
- 토큰 사용량을 최소화하고 싶은 경우입니다. 검토자 두 명과 살아 있는 문서는 의도적으로 토큰을 더 씁니다.

## 아이디어에서 플레이 가능한 게임까지

| 단계 | 입력 | Claude가 작성 | 직접 결정 |
|---|---|---|---|
| 아이디어, 장르, 사양 | `/spec "your idea"` | `GAME-SPEC.md` (5줄 루프, 스토리, 성공 기준, 위험 요소, 출처) | 장르, 승인 한 번 |
| 원칙과 계획 | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | 승인 한 번 |
| 작업 | `/task-list` | `ROADMAP.md`의 작업 표 | 없음 |
| 점검 | `/consistency` | 읽기 전용 보고서 | 먼저 고칠 항목 |
| 환경과 플레이테스트 | `/environment`, `/environment --playtest` | 환경 요약, `PLAYTEST.md` | 직접 해야 하는 단계만 |
| 감사 | `/audit` | `AUDIT.md`: 작은 버그는 수정, 심각한 버그는 목록화 | 심각한 버그 각각을 어떻게 할지 |
| 전달 | `/delivery` | `DELIVERY-GATE.md` | 각 항목은 직접 체크하고 비공개 릴리스를 만드세요 |

### 파일럿 데모 체험

키트에는 Chicken Roundup이 포함되어 있습니다. 사양, 계획, 작업, 플레이테스트 체크리스트입니다.

**실제 맵은 사용하지 마세요.** 새 빈 UEFN 프로젝트를 만들고, 그 `Content` 폴더에서 Claude Code를 여세요. `/kit-update`을 실행한 다음 `/demo`(당신과 함께) 또는 `/demo --auto`(AI가 모든 단계를 승인)를 실행하세요.

문서 페이지의 스톱워치가 실행 시간을 잽니다. 빨간색에서 멈추면 안내된 내용만 하고 계속 진행하세요.

## Agent Console

모든 페이지에 하나의 디자인 시스템을 적용합니다. 색은 상태를 뜻합니다(초록은 완료, 주황은 당신의 차례, 빨강은 차단됨, 청록은 실행 중, 회색은 시작 전). 움직임은 최소한만 쓰고, 대비는 읽기 쉽게, 말은 쉽게 씁니다. [콘솔 디자인](docs/console/DESIGN.md)과 [콘솔 제품](docs/console/PRODUCT.md)을 보세요.

**콘솔**, 작업 중인 팀(데모 데이터):

![Agent Console](docs/images/agent-console.png)

**문서**, 아이디어부터 전달까지, 다음 작업과 당신의 차례를 보여 줍니다:

![문서 페이지, 계획 탭](docs/images/agent-console-docs-plan.png)

**스킬**, 당신을 기다리는 일과 키트가 배운 내용:

![지식 페이지](docs/images/agent-console-skills.png)

**흐름**, 파이프라인을 보드로 보여 주며, 에이전트별 토큰을 표시합니다:

![흐름 페이지](docs/images/agent-console-flow-of-flows.png)

또한 **통계**(시간과 토큰), **점수**(게임을 계획과 기준별로 비교), **새 소식**(키트에서 바뀐 내용), **모델**(무료 라우팅과 키), **Fab**(제품 패키지가 준비되었는지)이 있습니다.

## 새로운 기능 (v1.108 - v1.124.143)

- **v1.124.108 ~ v1.124.143**: 자동 파이프라인에 켜기/끄기 스위치가 하나 생기고, 작업이나 릴리스마다 스위치가 생겼습니다. 스스로 정리하고 로그를 순환합니다. 문제 페이지는 아직 남은 문제만 보여 줍니다. 흐름 페이지는 파이프라인이 무엇을 하는지 항상 보여 줍니다. 콘솔과 매뉴얼을 더 많은 언어로 볼 수 있습니다(`i18n/`).
- **v1.124.107**: Claude Code나 OpenCode가 설치되지 않은 컴퓨터(GitHub 러너)에서도 워치독 테스트가 통과합니다.
- **v1.124.95**: 키트는 UEFN 프로젝트에만 작동하고, 자신이 시작한 콘솔만 멈춥니다. 포트만 잡고 있는 프로그램은 절대 멈추지 않습니다.
- **v1.124.94**: 자동 파이프라인이 자체 워커를 시작합니다(설치된 쪽의 Claude Code 헤드리스 또는 OpenCode, 설정 `pipeline.worker`). 워커 프로그램이 없으면 분명하게 알려 줍니다.
- **v1.124.92**: Cod가 스크립트로 모든 릴레이 패키지를 점유합니다(실행 폴더, 실시간 임대, HEARTBEAT, 로드맵 작업). 그래서 작업이 진행되는 동안 작업 페이지가 정확하게 표시됩니다.
- **v1.124.68**: 새 소식 페이지에서 게임 잼 카드가 빠지고, 보류된 파일 목록은 스스로 다시 시도합니다.
- **v1.124.67**: `exit`이 콘솔 서버와 파이프라인 가디언을 닫습니다. 키트 업데이트 후 Stop 훅 오류도 사라졌습니다.
- **v1.124.66**: GitHub에서 릴리스 검사가 통과합니다. 멈춘 테스트가 더 이상 러너를 충돌시키지 않고, Windows 전용 reset-lab 테스트는 다른 환경에서 건너뜁니다.

- **v1.124.61**: 라우터의 보안 수정입니다. 헤더 값이 더 이상 응답을 나눌 수 없고, 대화 기록 축소가 텍스트를 한 번에 읽으며, Origin 검사가 끝에 붙은 줄바꿈을 거부합니다.

- **v1.124.60**: 비용 모드 세 가지(유료/혼합/무료), 진행 상황 탐침이 시작된 패키지를 유지, 모델 관리자 제한 없음, 워커별 핫 캐시, 가디언/워치독 수리, 모델 결정 경로 단일화.

- **v1.119, 에이전트 영역별 하나씩.** 에이전트 10개가 807개 에디터 도구의 각 영역(읽기, 레벨과 PCG, 에셋, 디바이스, Scene Graph, Verse와 세션, UI, 이펙트와 오디오, 프로파일링, Sequencer)을 하나씩 담당합니다. 가드가 각 에이전트를 자기 영역 안에 머물게 합니다.
- **v1.118, 메커닉.** `/mechanic find`, `show`, `check`를 포함한 223개 메커닉 카탈로그, 9개 장르의 레퍼런스 레슨 90개, 납품 게이트의 접근성 검사, 레슨 팩용 "Approve all", Knowledge 숫자가 랩을 따릅니다.
- **v1.117, UEFN 43.00.** 새 도구 이름, 새 도구, 이름이 바뀐 도구, 삭제된 도구의 자동 감지, Epic의 Skills, 모든 릴리스의 `uefn-version-upgrade`, 퀘스트, 프로파일링과 PCG Skills, 문서 페이지에 있는 각 릴리스의 루프 막대, 콘솔에서 워커의 스크립트가 보입니다.
- **v1.116, 정직한 검사.** 들여다볼 수 없었던 검사는 통과가 아니라 평가되지 않음으로 보고합니다(납품 게이트, 점수, `/kit-doctor`). 40KB가 넘는 문서는 전체가 아니라 부분별로 읽습니다.
- **v1.115, 장르 가이드와 디자인 규칙.** 전략(타워 디펜스), 슈터, 데스런과 플랫포머, 어드벤처와 RPG, 시뮬레이션과 타이쿤, 그리고 서바이벌과 로그라이크의 시작 가이드, 7가지 메커닉 레시피(루트 박스, 웨이브, 상점, 레벨, 욕구, 순서 단계, 체크포인트), 손맛, 배치, 카메라와 사운드, 적에 대한 짧은 디자인 규칙, 모션 버튼과 상단 빛이 다시 작동합니다.
- **v1.114, 학습과 디자인.** `/spec`과 `/game-plan`은 키트의 지식에서 시작하고 출처를 작성합니다. `/environment`은 오직 여러분만 할 수 있는 일을 나열합니다. 모든 콘솔 페이지에 하나의 디자인 시스템(`console-ui` 스킬과 `ui_lint.py`)을 적용하고, 펄스를 가볍게 하고, 숫자를 맞추고, 옆 줄무늬를 없앴습니다. 아이디어와 철학을 글과 그림으로 담습니다.
- **v1.113, 스펙에서 작업으로.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, 아이디어에서 시작.** 장르, 세 가지 변형, 측정 가능한 기준을 갖춘 `/spec`.
- **v1.111, 공유하는 모든 것의 하나의 워크플로.** 레슨, 레시피, 스킬, MCP 증명이 상태와 버튼을 공유합니다.
- **v1.110, 탭으로 나뉜 Knowledge 페이지, LEARN, Fab 체크리스트.**
- **v1.109, Fab 제품, 경제 시뮬레이터, 안전한 편집**(에디터 잠금, 실행 취소 계획, 정적 Verse 검사).
- **v1.108, 잼 준비 완료와 점수 페이지**. 키트는 GitHub에서 스스로 업데이트됩니다.

모든 버전은 [CHANGELOG.md](CHANGELOG.md)에 있습니다.

## 시작하기

**[매뉴얼](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**을 읽어 주세요. 15분 빠른 시작, 전체 설정(컴퓨터마다 한 번, 프로젝트마다 한 번), 팀, 콘솔 페이지별 설명, 문제 해결이 담겨 있습니다. 콘솔 서버가 실행 중일 때는 같은 매뉴얼이 키트 안 `http://127.0.0.1:8765/manual/`에서도 열립니다. 설정에는 일부러 몇 가지 수동 단계를 두었으니, 무엇이 설치되는지 직접 확인할 수 있습니다.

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

## 기여하기

이슈와 풀 리퀘스트를 환영합니다. 자세한 내용은 [`CONTRIBUTING.md`](CONTRIBUTING.md)을 참고해 주세요. 키트 자체에서 버그를 발견하면 관련 에이전트나 훅과 기대한 결과 및 실제 결과를 함께 이슈로 남겨 주세요. [행동 강령](CODE_OF_CONDUCT.md)을 따라 주시고, 보안 문제는 [`SECURITY.md`](.github/SECURITY.md)에 설명된 대로 비공개로 신고해 주세요. Skills 메커닉의 디자인 아이디어는 제3자 프로젝트에서 가져와 각색했습니다(MIT, `THIRD-PARTY-NOTICES.md` 참고).

## 라이선스

MIT, 자세한 내용은 [`LICENSE`](LICENSE)을 참고해 주세요. 자유롭게 사용하고, 포크하고, 여러분 팀의 설정에 담아 배포하셔도 됩니다.
