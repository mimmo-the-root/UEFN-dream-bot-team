<!-- i18n: lang=ko source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../README.md)
<!-- /langs -->

<p><em>기계 번역본입니다. 수정 제안을 환영합니다. 영어 원문 기준 (버전 1.124.144).</em></p>

# 질문과 답변

## 이 키트가 제 맵을 바꾸나요?

코더에게 변경을 요청할 때만, 그리고 에디터 자체 도구를 통해서만 바꿔요. 키트는 자체 파일도 작성합니다: `Claude/docs/`의 문서, `Claude/logs/`의 로그, 그리고 `Claude/hooks/`에서 관리하는 파일입니다.

## 돈이 드나요?

키트는 무료입니다(MIT 라이선스). Claude 사용료는 평소와 같이 직접 내시면 됩니다. 키트는 이 비용을 낮추려고 노력합니다. 검사와 보조 작업에는 더 저렴한 모델을 쓰고, 작업 크기를 조절하며, 기록을 줄입니다. [팀 챕터](ch:your-team)에서 각 에이전트가 어떤 모델을 쓰는지 확인할 수 있어요.

## Obsidian, API 키, Discord 계정이 필요한가요?

세 가지 모두 필요하지 않아요. 세컨드 브레인은 선택 사항이에요. 커뮤니티 큐레이터의 분류기는 선택 사항인 API 키가 필요하지만, 키트는 이것 없이도 작동해요. Discord는 질문에 답변을 받는 곳일 뿐이에요.

## 여러 맵에서 사용할 수 있나요?

네, 바로 그런 용도로 만들어졌어요. 1단계는 한 번만 진행하고, 2단계는 프로젝트마다 진행하세요. 키트가 장르에 대해 배우는 내용은 여러 맵에 걸쳐 공유됩니다. 각 맵의 개인 메모는 해당 맵 안에만 남아요.

## 제 컴퓨터에서 무엇이 나가나요?

아무것도 나가지 않아요. 커뮤니티 공유를 켜고 레슨에서 Contribute 버튼을 누르면, 정확한 텍스트를 확인한 뒤에만 공유돼요. 맵 이름, 코드, 블루프린트, 메모는 절대 나가지 않아요. [커뮤니티](ch:community)를 참고하세요.

## macOS나 Linux에서도 작동하나요?

이 매뉴얼의 명령어는 UEFN이 실행되는 환경인 Windows를 기준으로 먼저 안내합니다. 키트의 스크립트는 Python과 셸로 작성되어 있고, 콘솔 서버는 Python과 PowerShell 두 가지 모두로 제공됩니다.

## Claude가 UEFN에서 제 프로젝트를 볼 수 없다고 해요.

MCP 서버는 UEFN에서 열린 프로젝트를 제공합니다. 먼저 올바른 프로젝트를 여세요. 그다음 Claude가 UEFN 연결을 잃는 경우를 [확인](ch:troubleshooting#claude-loses-uefn)하세요.

## 콘솔이 비어 있어요.

`http://127.0.0.1:8765/`으로 여세요. 파일로 열지 마세요. 상단의 점이 빨간색이면 [콘솔에 빨간색 상태가 표시됨](ch:troubleshooting#the-console-shows-a-red-status)을 참고하세요.

## 새로운 소식이 비어 있어요.

[‘새로운 소식’ 페이지가 비어 있음](ch:troubleshooting#the-what-s-new-page-is-empty)을 참고하세요.

## 업데이트는 어떻게 하나요?

세션에서 `/kit-update --fetch`를 실행한 다음, 새 세션을 여세요. [문제 해결](ch:troubleshooting)을 참고하세요.

## 에이전트를 바꿀 수 있나요?

네. 같은 이름의 에이전트를 프로젝트의 `.claude/agents/` 폴더에 넣으세요. 그러면 그 프로젝트에서만 사용자 수준의 에이전트보다 우선 적용돼요.

## 오류를 신고하거나 기능을 요청하려면 어디로 가야 하나요?

[GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose)에 이슈를 등록하거나, [Discord](https://discord.gg/WXF9UgzvRX)에서 질문해 주세요.

## 공식 제품인가요?

아니요. 이 키트는 Epic Games와 제휴 관계가 아닙니다. Fortnite와 UEFN은 Epic Games의 상표입니다.
