# ko: needs review

Machine translation by Claude Haiku (paid plan), checked by script: same keys, placeholders, code blocks, links, headings, names and numbers. No native speaker has read it and no back-translation was made.

## Layout not checked

- No overflow list: the console pages were not measured with Korean text.

## Numbers not found in the translation

- none

## Sentences about keys, privacy, deleting or paying

Lines could not be paired in `README.md`, `docs/manual/daily-work.md`, `docs/manual/epic-ai-megajam.md`, `docs/manual/mcp-engine.md`, `docs/manual/mcp-tool-reference.md`, `docs/manual/skill-catalog.md`, `docs/manual/skills-and-lessons.md`, `docs/manual/the-console.md`, `docs/manual/troubleshooting.md`: the English sentences are listed, read the Korean file next to them.

### `console.json`

- console.settings.routing.mode.help: 실행할 모델: 자동, 계획, 무료, 안전 또는 유료.
- console.settings.pipeline.subagents.help: 유료 작업자는 더 빨리 끝내려고 보조자를 시작할 수 있습니다. 무료 모델은 절대 시작하지 않습니다.
- console.settings.pipeline.archive_retention_days.help: 정리 중 보관된 항목을 삭제하기까지의 일수입니다. 사용자 파일은 절대 삭제하지 않습니다. 0이면 유지합니다.
- console.settings.budget.block_pct.help: 유료 작업이 차단되는 주간 사용률입니다.
- console.problems.tidy.worktrees: 남은 작업 폴더 삭제: {n}
- console.problems.tidy.pruned: 오래된 보관 파일 삭제: {n}

### `README.md`

- (English) **Dream Bot Team** is a free, open-source Claude Code kit that builds, tests and improves **UEFN** (Unreal Editor for Fortnite) maps with a team of AI agents. You describe the game; the team plans it, builds it through the **UEFN MCP**, writes the **Verse** code, checks its own work with two independent reviewers, and stops to ask you whenever a step is yours. Nothing is deleted behind your back and nothing is published until you say so.
- (English) - **A free-model keeper, on by default.** A small background helper checks free models only (one round every 10 minutes, at most 100 calls a day, never a paid model, in every router mode). To turn it off, use the Keeper switch on the Models page of the console or create the file `Claude/KEEPER-STOP`; it costs nothing.
- (English) - **It learns from your maps** and keeps your data on your computer. Sharing lessons is optional and private by default.
- (English) - You already write Verse comfortably and one assistant is enough. The kit pays off when you juggle many maps or want an audit trail.
- (English) | Delivery | `/delivery` | `DELIVERY-GATE.md` | tick each box yourself, make the private release |
- (English) - **v1.124.60**: three cost modes (paid/mixed/free), progress probe keeps started packages, model keeper uncapped, hot cache per-worker, guardian/watchdog repaired, single model decision route.
- (English) - **v1.117, UEFN 43.00.** New tool names, autodiscovery of new, renamed and removed tools, Epic's skills, `uefn-version-upgrade` for every release, quests, profiling and PCG skills, the loop bar of each release on the Docs page, and the console sees the worker's scripts.

### `docs/manual/commands.md`

- | `/delivery` | 전달 전: 소유자만 할 수 있는 일 목록, 비공개 릴리스, 소유자가 표시한 항목으로 메모리 점검, 그 다음 플레이테스트 | 비공개 릴리스 전에. |

### `docs/manual/community.md`

- 2. **공유 예정** 탭을 열고 *준비됨* 상태인 교훈이나 레시피 옆의 **기여하기**를 누르세요. 컴퓨터를 떠날 정확한 JSON을 볼 수 있으며, GitHub가 파일 이름, 제목, 설명이 이미 채워진 상태로 열립니다. 당신은 클릭만 하면 됩니다. 모든 항목은 같은 상태를 거칩니다: *수집됨*(대기 중, 이유 표시) → *준비됨* → *공유됨*. 공유되기 전 언제든지 **비공개 유지**를 누르면 항목이 제외되며(**공유 가능으로 설정**을 누르면 다시 돌아옵니다).
- > **참고** 파일을 제안함으로써 당신은 익명화된 교훈이 저장소 라이선스에 따라 키트의 일부가 되는 것에 동의하며, 당신의 핸들이 크레딧으로 표시되는 것에 동의합니다.
- 자동 검사가 풀 리퀘스트를 읽습니다: 당신의 교훈 파일만 있는지, 형식이 유효한지, 그리고 어시스턴트에게 지시하려는 내용이 있는지 선별합니다. 아무것도 삭제되지 않습니다. 교훈은 네 단계를 거칩니다: 선별됨, 가설, 확인됨, 보관됨. 단일 교훈은 "검증 필요" 표시와 함께 가설로 게시됩니다. 서로 다른 두 크리에이터가 같은 교훈을 보내거나 관리자의 결정이 있으면 확인됨이 됩니다. 큐레이터 에이전트가 주간 제안을 준비하며, 관리자가 릴리스 전에 이를 검증합니다.
- **레시피**는 무언가를 단계별로 다시 만드는 방법입니다(디바이스, 메카닉, 맵 템플릿, 머티리얼 등). Verse 코드도 포함됩니다. 키트는 당신의 맵과 Fab 제품의 Verse 코드로부터 스스로 레시피를 준비합니다. 레시피는 **공유 예정** 탭에서 **비공개 유지**를 누르지 않는 한 자동으로 키트에 들어갑니다(공개, 코드 포함, 저장소 라이선스에 따라). 당신이 공유한 레시피는 교훈과 같은 방식으로 커뮤니티에 보낼 수 있으며, 커뮤니티에서 도착한 레시피는 링크, 비밀 정보, 그리고 어시스턴트에게 지시하는 내용이 있는지 선별됩니다.
- 관리자는 자신의 교훈과 레시피를 GitHub를 통해 보내지 않습니다. `publish.ps1`는 자신의 프로필에서 직접 가져옵니다: 비공개로 유지하지 않은 레시피는 공식 레시피에 합류하고, 비공개로 유지하지 않은 교훈은 저장소의 커뮤니티 팩(`genre/<skill>/community/`)이 됩니다. 둘 다 개인정보 검사를 거치며, 문제가 발견된 파일은 건너뛰고 보고됩니다. 키트에 아직 없는 당신의 스킬은 릴리스 때 전체가 포함됩니다(지식 탭에 *신규*로 표시됨). 이미 있는 스킬은 교훈만 받습니다. 릴리스 후 사용자는 **승인 대기**에서 이를 받습니다. 교훈 탭의 *키트에 포함됨* 열과 *아직 키트에 없음* 필터에서 이미 전달된 항목을 확인할 수 있습니다.

### `docs/manual/daily-work.md`

- (English) - **A file that cannot be deleted is parked, not forced:** when a file has to go (replaced in an update, obsolete, a test leftover) and the team is not allowed to delete it, it moves to a `_to_delete` folder at the project root, in a dated subfolder, and tells you. You empty that folder when you are sure. The same holds for the kit when it updates.
- (English) About every 15 days. The skill `uefn-version-upgrade` is the routine: save the Verse digests before updating, diff them after (`digest_diff.py`), read what the tools learned by themselves (Knowledge, *Editor tools*: new, renamed, reworded and removed tools, also from silent updates), keep from the release notes only what touches the kit, and write a short file per release. A project made on an older version is built first, and the first error is read, not the last.
- (English) New projects come with a short list of pre-approved commands in `.claude/settings.json`: the kit's read-only checks (`verse_check`, `verse_map`, `text_scan`, `agent_cost`, and `ui_kit_check` with `--check` or `--diff`, run with `py -3`, `python` or `python3`) and the read-only Git commands `git status`, `git diff` and `git log`. Everything that writes, deletes or publishes still asks you. Projects made before 1.105.0 keep their own settings untouched: to get the same convenience, copy the `allow` list from the kit's `project-template/.claude/settings.json` into your project's file, or add the rules one by one with `/permissions`.

### `docs/manual/epic-ai-megajam.md`

- (English) - **The UEFN MCP, mapped, with recipes proven on an earlier UEFN** (none yet on the current build), with a guard against calls that save or delete too much. See *The UEFN MCP engine*.
- (English) - A **private version code** of your island, created during the contest period: the final build you want judged. Live island codes and playtest codes are not accepted, and later updates are not judged.
- (English) The kit checks what it can see in your files. It cannot know the private version code, the video, the licences or whether your idea honours the theme, so `/jam-check` lists them from the rules for you to tick. The "How AI was used" part of the dev log is your own account of what you decided: the kit proposes a draft and you correct it.

### `docs/manual/fab-product-project.md`

- 또한 작동하는 것: **학습**입니다. 이름에 FAB이라는 단어가 들어간 폴더(예: `root_FAB_rainbow`)는 질문 없이 그 자체로 Fab product입니다. 지식 페이지에서 *Learn from this product*를 누르면, 에이전트가 교훈을 제안하고(주로 오류만이 아니라 작업 방법에 관한 것입니다) 여러분의 장치와 메카닉의 레시피를 준비합니다. 그러면 *To approve*에서 승인할 수 있습니다. Fab 레시피는 에디터에서 직접 확인하므로 바로 확정된 것으로 처리됩니다. 키트는 프로젝트에 아무것도 설치하지 않으므로, 대신 에디터 작업을 사용자 프로필에 기록합니다(`~/.claude/fab-lab/<Product>/`). 성공했거나 실패했거나 모든 MCP 호출이 맵에서와 같이 기록됩니다. `fab_lab.py status <project>`은 기록된 내용을 보여 주고, `fab_lab.py card <project>`은 완성된 머티리얼이나 메카닉에 대한 초안 마무리 카드를 작성합니다(무엇이 바뀌었는지, 무엇이 실패했는지, 최종 레시피와 서드파티 에셋에 대한 TODO). `fab_lab.py console <project> --foreground`은 그 데이터를 대상으로 Agent Console을 엽니다(포트 8766을 사용하므로 맵 콘솔과 충돌하지 않습니다. 자신의 PowerShell 창에서 실행하고 그 창을 열어 두세요. 콘솔을 멈추려면 창을 닫으면 됩니다). 콘솔은 실행 중인 에이전트(예: `materials-expert`)의 작업도 보여 줍니다. 카드는 여러분이 승인해야만 스킬이나 레시피가 됩니다. Fab 콘솔의 지식 페이지에 있는 **FAB LAB** 섹션에는 "Learn from this product" 버튼이 있습니다. 이 버튼은 실패한 호출에서 후보를 모으고, 에이전트에게 (다음 답변 끝에) 교훈을 요청합니다. 여러분은 거기에서 후보를 편집하고, 승인하거나 거부할 수 있으며, 승인된 교훈은 시작할 때 모든 Fab product가 읽습니다. Fab product에서 저장한 레시피는 바로 확정된 것으로 처리됩니다. 머티리얼 외에도 독립형 장치, 게임 메카닉, 맵 템플릿 전체를 위한 **mechanics** 레시피 유형이 있습니다. `fab_lab.py draft-recipe <project> "<name>"`은 제품으로부터 초안을 작성합니다(Verse 파일과 그 코드, 성공한 에디터 호출). 에이전트가 장치, 설정, 배선, 에셋, 검증 방법을 채운 뒤 `skills_lib.py recipe-add mechanics`로 저장합니다. 다시 만들려면 이름으로 요청하거나 `skills_lib.py recipes mechanics <keyword>`를 실행하세요. 키트는 Verse 코드로부터 이 레시피를 스스로 준비합니다(Fab product는 콘솔이 읽을 때, 맵은 세션을 시작할 때마다). 지식 페이지에서 학습된 각 레시피에는 **Share in the kit** 또는 **Keep private**가 있습니다. 공유한 레시피만 `publish.ps1`이 수집하여(`tools/collect_recipes.py`, 개인정보 확인 완료) 키트의 공식 레시피에 넣으므로, 모든 사용자가 다음 업데이트에서 받게 됩니다. 공유된 레시피는 Verse 코드와 함께 공개되며, 키트의 MIT 라이선스가 적용됩니다. 레시피도 교훈처럼 커뮤니티를 통해 전달됩니다. **Send to the community**는 여러분이 직접 마무리하는 GitHub 제안을 엽니다. 다른 사람이 공유한 내용은 키트 업데이트와 함께 지식 페이지의 받은편지함에 도착하며, 다시 검사를 거친 뒤 여러분이 승인한 후에만 사용됩니다. 이를 위해서는 프로필 업데이트(`update-my-profile.cmd`)와 새 세션이 필요합니다.
- 에디터는 파일을 어디에서 가져왔는지 기억하므로, 텍스처에 Windows 사용자 이름이나 다른 프로젝트의 이름이 남아 있을 수 있습니다. 모든 `check`와 `zip` 전에 키트는 이런 이름을 같은 길이의 별표(*)로 바꾸고(파일 크기는 바뀌지 않습니다), 원본은 프로젝트 밖의 사용자 프로필에 보관하며, 무엇을 정리했는지 알려 줍니다. 키트의 보고서에는 그 이름이 `***anonymized***`로 적힙니다. 에셋의 다른 부분은 건드리지 않습니다.
- **개인정보 규칙 (GDPR).** 유럽연합에서 시행되는 규정 (EU) 2016/679 (GDPR)은 필요한 개인정보만 처리하도록 요구합니다 (데이터 최소화, 제5조 1항 (c)). 공유하는 파일에 있는 Windows 사용자 이름, 이메일 주소 또는 홈 폴더 경로는 개인정보입니다. 키트가 작성하는 모든 텍스트 (보고서, 목록, 문서, 로그, 커밋 메시지)에서 개인 식별자는 `***anonymized***`로 적습니다. 텍스트 길이를 바꿀 수 없는 자체 바이너리 자산에서는 이름을 같은 길이의 별표로 덮어씁니다 (파일 크기는 그대로 유지됩니다). 이 규칙은 자신의 파일에만 적용됩니다. Epic이 만든 자산 (라이브러리, 템플릿, Fortnite 및 엔진 콘텐츠)은 편집기 및 Epic 검증 문제를 피하기 위해 절대 건드리지 않습니다. 익명화된 데이터는 GDPR 적용 대상이 아닙니다 (전문 제26항). 이는 법률 자문이 아닙니다.
- Fab 제품의 콘솔에는 **Checklist** 탭이 나타납니다 (다른 프로젝트에는 없습니다). 이 탭은 모든 검사를 여덟 단계로 묶습니다. 프로젝트, 콘텐츠, 빌드 (Verse 빌드, UEFN 검증, 플레이 세션에서 `/performance`로 측정한 성능), 등록 정보, 문서 (README, AUTHOR, SETTINGS, 등록 정보 및 서드파티 선언, 각각 TODO 개수 표시), 추가 (메모리 계산 및 비공개 릴리스, 검증 한 번 더), 압축, 제출입니다. 텍스처는 키트가 열린 편집기에서 읽습니다. 해당하지 않는 검사 (사운드 없는 오디오, Verse 코드 없는 장치와 플레이 루프)는 자동으로 건너뜁니다. 각 줄은 키트가 무엇을 확인했는지와 해야 할 일을 설명합니다. 라벨은 누가 확인하는지를 나타냅니다. 키트, 편집기 (UEFN 기록), 사용자, 또는 "extra" (거절 후 추가된 검사)입니다. 업로드를 막는 항목이 남아 있으면 판정에 NOT READY가 표시되며, 통과한 검사 비율과 막대가 함께 나옵니다.
- Fab은 **프로젝트 전체를 압축한** 파일을 요구하므로, 생성된 모든 파일은 `Content` 안, 제품의 에셋이 있는 폴더(`Content/<Product>/`)에 놓입니다. 도우미는 파일이 가장 많은 Content 폴더를 선택합니다(`Collections`, `Developers` 또는 `VerseUIKit` 같은 서드파티 라이브러리는 제외). 다른 폴더를 고르려면 `--product NAME`을 사용하세요. 이전 버전이 `Content` 옆에 `Documentation/` 또는 `FabListing/`를 남겨 두었다면, `docs --apply`이 이들을 안으로 옮깁니다(덮어쓰는 파일은 없습니다). 그리고 압축 파일 안의 이름에는 하이픈이 들어가면 안 되므로 `third-party.md`의 이름을 `third_party.md`로 바꿉니다.
- 기존 문서는 절대 덮어쓰지 않습니다. `--apply` 없이는 아무것도 쓰지 않습니다.

### `docs/manual/faq.md`

- ## 돈이 드나요?
- 키트는 무료입니다(MIT 라이선스). Claude 사용료는 평소와 같이 직접 내시면 됩니다. 키트는 이 비용을 낮추려고 노력합니다. 검사와 보조 작업에는 더 저렴한 모델을 쓰고, 작업 크기를 조절하며, 기록을 줄입니다. [팀 챕터](ch:your-team)에서 각 에이전트가 어떤 모델을 쓰는지 확인할 수 있어요.
- ## Obsidian, API 키, Discord 계정이 필요한가요?
- 세 가지 모두 필요하지 않아요. 세컨드 브레인은 선택 사항이에요. 커뮤니티 큐레이터의 분류기는 선택 사항인 API 키가 필요하지만, 키트는 이것 없이도 작동해요. Discord는 질문에 답변을 받는 곳일 뿐이에요.
- 네, 바로 그런 용도로 만들어졌어요. 1단계는 한 번만 진행하고, 2단계는 프로젝트마다 진행하세요. 키트가 장르에 대해 배우는 내용은 여러 맵에 걸쳐 공유됩니다. 각 맵의 개인 메모는 해당 맵 안에만 남아요.

### `docs/manual/free-models.md`

- | **Paid (plan)** | Claude 플랜만 사용합니다. 무료 모델은 없습니다 | 항상 사용됩니다 |
- 1. 여러 제공업체의 무료 계정. 각 계정에서 **API 키**를 하나씩 받습니다. 라우터가 무료 모델을 호출할 때 사용하는 긴 비밀번호입니다. 구독도 카드도 필요 없습니다.
- | DeepSeek (유료, 저렴) | https://platform.deepseek.com/api_keys | 무료가 아닙니다. 입력 토큰 100만 개당 약 0.30 USD입니다. 무료 체인에 포함되지 않아 무료 모드에서는 절대 사용되지 않습니다 |
- | ZenMux (유료) | https://zenmux.ai | 토큰당 종량제입니다. DeepSeek처럼 무료 체인에 포함되지 않습니다 |
- 콘솔을 열고 **Models** 페이지에서 각 키를 해당 칸에 붙여 넣은 뒤 **Save**를 누르세요. 키는 이 PC의 `%USERPROFILE%\.dream-router\keys.env`에만 저장되며, 마지막 4자리만 표시됩니다. 라우터는 시작할 때, 30분마다, 그리고 키를 저장한 후에 모든 키를 테스트합니다. **Test keys**를 누르면 지금 바로 테스트합니다. 제공업체는 키가 작동하면 초록색, 확인 중이면 회색, 작동하지 않으면 이유와 함께 빨간색으로 표시됩니다.
- - **모델 상태** (1.124.60): 무료 모델마다 한 행씩 있는 표입니다. 작동 중인지, 실패했는지, 아직 테스트하지 않았는지 보여줍니다. 실패 이유(한도 도달, 무료 아님, 사라짐, 서버 문제, 너무 느림), 다음 테스트 시점, 정상 응답 빈도도 나옵니다. **테스트 키**의 결과도 여기에 기록됩니다. 유료로 확인된 모델은 영구 표시되며 다시 시도하지 않습니다.
- - **합계** (1.124.120): 위쪽 칩의 합은 상단 줄에 표시된 제공 모델 수와 같습니다. 작동 + 실패 + 유료 + 키 필요 + 미테스트를 더한 값입니다. 현재 표시된 제공자가 나열하는 모델만 계산합니다(이전 기록은 디스크에 그대로 남습니다). 나열되어 있지만 한 번도 테스트하지 않은 모델은 미테스트로 계산합니다. **기한 초과 테스트**는 키퍼를 기다리는 테스트 수를 보여줍니다. 키퍼는 하루에 일정 횟수만 호출합니다.
- 작은 도우미인 **모델 키퍼**가 백그라운드에서 무료 모델을 천천히, 한 번에 하나씩, 제공자 사이에 간격을 두고 확인합니다. 유료 모델이나 가격을 알 수 없는 모델은 요청을 보내기 전에 거부하므로, 확인 작업이 비용을 발생시키지 않습니다. 허용된 무료 제공자 목록(주소와 가격)은 카탈로그 파일에 있습니다. 팀이 작업을 무료 모델로 보낼 때는 정상 작동하는 모델을 고르고, 병렬 작업을 여러 제공자에 나눠서 같은 한도에 한꺼번에 걸리지 않도록 합니다.
- *제공자 및 키* 상단의 **키퍼** 스위치로 모델 키퍼를 켜거나 끕니다. 기본값은 켜짐이며, 모든 라우터 모드(무료, 혼합, 유료)에서 작동하고 무료 모델만 사용합니다. 켜져 있으면 별도의 작은 프로세스(`python tools/model_keeper.py loop --lab <Claude folder>`)가 10분마다 무료 모델 하나만 확인합니다. 다른 작업은 없습니다. 패키지, 파이프라인, 작업이 필요 없으므로 파이프라인이 멈춰 있어도 계속 실행됩니다. 스위치 옆 줄에는 실행 중인지, 마지막 실행 시각, 다음 실행 시각, 오늘 100회 중 사용한 호출 수가 표시됩니다.
- 키퍼는 다음을 절대 하지 않습니다. 유료 제공자나 무료가 아닌 모델을 호출하지 않습니다(`is_free`와 유료 제공자 목록이 요청 전에 판단합니다). 하루 100회를 넘게 호출하지 않습니다(숫자는 코드에 있으며, 명령으로는 낮출 수만 있습니다). 같은 제공자를 2분 안에 두 번 호출하지 않습니다. 응답을 멈춘 제공자를 계속 호출하지 않습니다. 에이전트가 쉬기를 기다리지 않습니다. 키퍼는 무료 모델만 호출하므로 모든 라우터 모드(유료, 혼합, 무료)에서 실행되며, 파이프라인용 파일인 `Claude/STOP`는 무시합니다. 키퍼를 멈출 수 있는 것은 `Claude/KEEPER-STOP`뿐입니다(스위치가 이 파일을 만들고 지웁니다). 시작할 때 `lockout.json`와 `pauses.json`에서 시간이 이미 지난 항목을 지웁니다. 프로젝트마다 키퍼는 한 번에 하나만 실행됩니다(`Claude/logs`의 잠금 파일로 관리합니다).
- ## 라우터가 토큰을 절약하고 Cod가 계속 작동하게 하는 방법
- **끄는 방법:** Models 페이지의 키퍼 스위치를 누르거나, 파일 `Claude/KEEPER-STOP`을 만드세요. 몇 초 안에 루프가 멈춥니다. 파일을 삭제하면 다음 세션 시작 때 다시 시작됩니다. **비용:** 없습니다. 무료 프로브만 보내며, 10분마다 한 라운드, 하루 최대 100회 호출입니다. 키퍼는 **기본적으로 켜져 있습니다**(1.124.79). 설정이 없는 프로젝트는 켜진 것으로 간주되며, 명시적인 `false`(스위치 끔) 또는 `Claude/KEEPER-STOP`만 키퍼를 멈춥니다. 스위치는 `Claude/config/kit-settings.json`의 `model_keeper.enabled`에 저장됩니다. 세션이 시작될 때마다 `ensure-keeper.ps1`가 루프를 시작합니다. 스크립트는 `~/.claude/kit-template/tools`에서 찾으며, `update-my-profile.cmd`가 `model_keeper.py`와 필요한 모듈을 그곳에 넣습니다. `model_keeper.script`는 사용자 지정 위치일 때만 사용합니다.
- **무료 모델을 자동으로 찾습니다**(1.124.81): 하루에 한 번, 그리고 아무것도 작동하지 않을 때 시작 시점에 키퍼는 사용 가능한 각 제공자의 모델 목록을 읽습니다. Kilo는 키가 필요 없습니다. 나머지는 키가 `keys.env`에 들어간 뒤부터 읽으며, 새로 추가한 키는 다음 라운드에서 인식됩니다. 키퍼는 목록만 읽고, 이 용도로 모델을 호출하지 않으며, 하루 100회 한도를 지킵니다. 모델은 무료인 경우(가격 0, `:free` 이름, 또는 카탈로그의 무료 규칙)에만, 그리고 목록에 텍스트만 응답한다고 나와 있을 때만 "한 번도 테스트하지 않음" 상태로 추가됩니다. 목록에 모델이 무엇을 생성하는지 나와 있지 않으면 그 모델은 제외됩니다. 목록 내용이 서로 모순되는 모델(가격은 0인데 무료가 아니라고 표시되었거나 그 반대)도 제외합니다. 다만 이름이 `:free`로 끝나거나 카탈로그에 무료 규칙이 있으면 예외입니다. Models 페이지에는 "Discovering free models: X of Y checked, Z working"이 표시되며, 아직 키가 없으면 "Add a provider key to find more"가 표시됩니다.
- **다음에 시도할 모델** (1.124.79): 먼저 한 번도 테스트하지 않은 모델을 시도하고, 다음은 작동하던 모델을 갱신하기 위해 가장 오래된 것부터, 마지막으로 실패한 모델을 시도합니다. 스윕에서 찾은 모델은 카탈로그 모델과 마찬가지로 해당 제공자의 주소로 호출됩니다. 실패한 모델은 1시간 기다리며, 연속으로 실패할 때마다 대기 시간이 두 배로 늘어나 최대 24시간까지 갑니다. "not found"(404 또는 410)로 응답하는 모델은 3회 연속이면, 스윕이 다시 목록에 올릴 때까지 제외합니다. **무료인지 유료인지**는 매번 카탈로그와 제공자 자체 목록에서 계산하며, 저장된 플래그에서 가져오지 않습니다. 가격 정보가 없는 모델은 알 수 없음으로 처리되어 호출되지 않습니다.
- - **고정된 모델은 첫 번째 선택일 뿐입니다.** 하나의 모델(`--model dream:provider/model`)에 고정된 작업은 그 모델이 일시 중지되거나 실패하면 다음 무료 모델로 넘어가며, 유료 모델로는 절대 넘어가지 않습니다. 고정된 모델만 사용하고 다른 모델은 쓰지 않으려면 `routing.json`에서 `"pin_strict": true`를 설정하세요.
- | 유료(계획) | 항상 사용하며, 계획 자체의 거부가 중지 조건입니다 |
- - 12개월보다 오래된 파일은 그대로 둡니다(자동 삭제 없음).
- | 혼합(요금제 후 무료)에서 빨간 줄이 "요금제 로그인이 라우터에 닿지 않는다"고 표시함 | 이 PC에서는 요금제가 라우터를 통과할 수 없습니다. 유료(요금제) 또는 무료를 선택하세요 |

### `docs/manual/from-idea-to-game.md`

- 빌드가 끝나면 `/audit`이 버그를 찾습니다. 헌법 목록에 있는 작은 버그는 킷이 직접 고칩니다(버그당 3회, 감사당 10회, 복원 지점 포함). 성공 기준을 깨뜨리거나 스펙에 영향을 주는 버그는 **절대** 단독으로 고치지 않고, 권장 사항과 함께 사용자에게 전달합니다. `/delivery`은 `DELIVERY-GATE.md`을 작성합니다. 여기에는 Claude가 할 수 없는 작업(베타 액세스, Python 스크립팅, 아일랜드 설정, 수동 단계), 비공개 출시, 그리고 UEFN에서 확인한 메모리 값이 포함됩니다. 메모리는 `Memory used: NNN MB`(UEFN 43.00은 매 쿠크마다 확인하며 한도는 300 MB)이나 이전 방식인 백분율로 기록합니다. **체크 상자는 사용자만 선택할 수 있습니다.** 한도에 도달하면 차단되고, 85%에 도달하면 경고합니다. 출시 게이트에는 10개의 간단한 접근성 검사로 이루어진 여섯 번째 섹션이 있습니다(읽기 쉬운 텍스트, 색상만으로 전달하지 않기, 빠른 깜박임 없음, 길게 누르기만 하는 동작 없음, 충분한 시간, 관대한 시작 등). `/performance`은 먼저 프로파일러로 열린 맵을 측정하고 그 결과를 `PERFORMANCE.md`에 기록합니다. 플레이테스트가 잘 끝나면 게임을 전달하고 주기가 다시 시작됩니다. 새로운 아이디어(`/spec`, `/game-plan`, `/task-list`)가 이어집니다.
- 데모는 Epic 농장 예제를 바탕으로 만든 작은 게임에서 킷 전체가 어떻게 작동하는지 보여 줍니다. **전체 라운드**를 진행합니다. 아이디어, 스펙(플레이어 수를 먼저 묻습니다), 아일랜드 설정이 포함된 계획, 작업, 환경 검사, 작업별로 UEFN에서 만드는 맵, Fab과 아일랜드 준수 검사가 포함된 감사, 전달 목록, 플레이테스트 체크리스트까지 진행합니다. 비공개 출시와 게시는 사용자의 몫이므로 그 전에 멈춥니다.
- 프로젝트에 이미 사용자의 스펙, 계획 또는 작업이 있으면 데모는 실행을 거부하며, 기존 파일을 덮어쓰지 않습니다. 같은 테스트 프로젝트에서 다시 실행하려면 그냥 다시 실행하면 됩니다. 이전 데모의 파일은 `_to_delete`으로 옮겨집니다. 데모는 UEFN을 실행하지 않으며 아무것도 삭제하지 않습니다.

### `docs/manual/glossary.md`

- ## ***익명화***
- 키트가 보고서, 문서, 로그에서 개인 식별 정보(Windows 사용자 이름, 이메일, 홈 경로) 대신 쓰는 표기입니다. GDPR(Regulation (EU) 2016/679)의 데이터 최소화 원칙을 따릅니다. 바이너리 자산에서는 이름을 같은 길이의 별표로 덮어씁니다. 사용자의 파일에만 적용되며, Epic이 만든 자산에는 적용되지 않습니다.

### `docs/manual/how-the-kit-thinks.md`

- 대부분의 "자율" AI 설정에는 비밀이 숨어 있습니다. **바로 당신이 루프라는 점**입니다. AI가 쓰고, 당신이 읽습니다. AI가 "완료"라고 말하면 당신이 확인합니다. 무언가 망가뜨리면 당신이 설명합니다. 그러고 나면 다시 입력하죠.
- - **3. 하네스:** 강합니다. 모든 에디터 도구가 매핑되어 있습니다. 계획, 메모, 결정은 파일입니다. 아무것도 삭제되지 않습니다. 사서함이 계획자와 작업자를 분리합니다. 아이디어에서 전달까지의 경로는 이미 하나의 사람 게이트를 가진 그래프입니다. 다음 목표는 나란히 놓이는 작업을 더 늘리고, 게이트를 되돌리는 비용에 맞춰 크기 조정하는 것입니다(아래 참고).
- 아래의 모든 선택은 문제를 관리하는 것이 아니라 제거합니다.
- 게이트는 도우미가 얼마나 확신하는지가 아니라 **되돌리기의 대가**에 따라 정해집니다. 읽기는 비용이 없습니다. 변경은 여러분에게 보여집니다. 공개에는 여러분의 승인이 필요합니다. 삭제는 절대 일어나지 않습니다: 항목은 안전한 폴더에 보관되고, 결정은 여러분이 합니다. 규칙은 아래 표와 같습니다:
- | 되돌리기의 대가 | 출시 조건 | 증명 |
- | 되돌릴 수 없음 (공개, 삭제, 전송, 금전) | 소유자의 결정만 | DECISIONS.md 또는 릴레이 발신함에 기록된 명시적 승인 |
- 무언가 잘못되면 키트가 교훈을 제안합니다. 여러분이 승인합니다. 기본적으로 비공개로 유지됩니다. 수정된 답변은 한 번의 실행을 돕고, 수정된 시스템은 모든 실행을 돕습니다.

### `docs/manual/install.md`

- ### 이전 키트에서 업그레이드하기: 폐기된 에이전트 삭제
- `user-level-agents/`을 `~/.claude/agents/`에 복사하면 파일이 추가되거나 교체될 뿐입니다. 키트에서 이름이 바뀌었거나 폐기된 에이전트 파일은 디스크에 그대로 남아 습관적으로 여전히 호출될 수 있습니다. 콘솔에서는 명단에 없는 에이전트로 표시됩니다. 새 버전을 복사하기 전에 파일 목록을 `~/.claude/agents/`에 있는 항목과 비교하고, [팀 구성](ch:your-team)에 나열된 35개 에이전트에 해당하지 않는 파일은 모두 삭제하세요.
- **언제든 덮어써도 안전한 항목:** `Claude/hooks/`(콘솔, 서버 및 모든 훅), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md`, 그리고 `.claude/settings.json`(훅 매처를 수정했다면 먼저 diff로 비교하세요).
- | 포함 내용 | 개인 환경설정(테마, 업데이트 채널) | 해당 프로젝트의 플레이테스트 후 훅과 권한 |

### `docs/manual/mcp-engine.md`

- (English) - the **news**: the tools added, removed or changed since the last map, with a line on what each new tool does;
- (English) When UEFN changes a tool, the recipes that use it are no longer proven. `python Claude/hooks/recipes_status.py --stale` lists the recipes whose tool changed or was removed since the last retest, from the saved map history. Replay them with the lab guard, then run `--retested` to stamp today: from then on only newer changes are listed.
- (English) - **In a real project** the lab only writes inside a `KitTest` folder, needs a switch for level and play-session tools, and never deletes.
- (English) - **In a laboratory project** (a clean project you can throw away) you set `LAB_AGGRESSIVE=1` and `LAB_ROOT=/<project name>` and create the file `Claude/LAB-PROJECT.txt`. The lab starts only if that file exists and the open level is really inside that project. Then it can delete, place devices, run game sessions, edit Verse and run Python. It never quits or restarts the editor and never touches a disk path outside the project.
- (English) Three more suites repeat things to find what a single call hides: `soak` repeats create, edit, compile, save and delete many times and warns if the editor gets slower; `session` runs the game-session loop several times with timings and always stops the session; `mapcheck` confirms the saved map still matches the server.
- (English) You do not have to do anything. Every call your agents make to UEFN during real work is noted by a small hook (`Claude/hooks/mcp_work_log.py`) in `Claude/logs/explore-ledger.jsonl`, on your computer only, and the proof builds up by itself. The proof is also kept in your profile (`~/.claude/mcp-evidence.json`, only the names of the argument fields), so deleting a project from the disk does not lose it. To see where you stand, run `python Claude/hooks/recipes_status.py --report`: it only reads and prints, it writes nothing. The Knowledge tab shows the same count in the UEFN MCP tools card: four rings with the percentage of recipes (proven, tool answered, not verified, failed), one bar per area to see where proof is missing, and a small line with the proven recipes of the last weeks.
- (English) To share what you proved, open the Knowledge tab (Contribute to the community is on by default) and press **Contribute** next to *UEFN MCP evidence* in *To share*. In the *UEFN MCP* tab the box *Not in the kit yet* lists the recipes your work proved with their state and the same **Keep private** / **Promote all** buttons. You see the exact JSON, then finish on GitHub with your own account; nothing is sent by the kit. (From a terminal, `recipes_status.py --export out.json` makes the same file.) The file holds only a count per recipe (how many times it worked, how many failed, the last short error). It has no arguments, no paths and no project names, so it cannot reveal your islands. The maintainer merges the counts from many people and, with `--apply --write`, marks the recipes as proven in the next release. The next battery skips recipes that are already proven, and a recipe it replays with its own arguments and that works becomes proven too.
- (English) **A silent update is noticed.** The 43.00 server reports no version at all, so the kit compares a fingerprint of the whole catalog and finds renames (same description, or the same name with other case or underscores), new tools with their first-seen date, reworded tools and removed tools, even between two UEFN releases. A cheap look at the list of tools runs at most every ten minutes; the full map and tests only when the fingerprint changed.
- (English) **Tools that stop the editor.** A tool that closed the connection or crashed the editor goes on an avoid list (`mcp-avoid.json`, plus a list the map learns on your computer). The guard refuses it, the safe tests skip it, and only you can remove it after trying it in a throwaway project. Tools that wait for you to act in the viewport (like the PCG spline drawing) are on the list too. `tests/test_guard_names.py` checks, offline against the saved map, that every tool name in the avoid list, the rejection hints and the recipes still exists; a name that is gone is deleted from the guard files, or listed with a reason in `guard-names-allowlist.json`. `kit_doctor` shows the result in one line.
- (English) - **"Overwrite Existing Object":** creating an asset with a name that already exists opens a window that waits for a click and blocks the MCP. Pick a new name, or check first that it does not exist.

### `docs/manual/mcp-tool-reference.md`

- (English) | Delete | see mcp_map.py --find | ? | no recipe |
- (English) | DeleteExpression | see mcp_map.py --find | ? | no recipe |
- (English) | DeleteFolder | see mcp_map.py --find | ? | no recipe |
- (English) | DeleteParameterGroup | see mcp_map.py --find | ? | no recipe |
- (English) | DeleteUnusedExpressions | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveActorsFromDataLayer | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveAssetsFromCollection | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveCollisions | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveComponent | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveFromScene | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveGradient | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveLods | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveRow | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveRows | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveSocket | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveTag | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveUserAssetTags | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveViewCondition | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveWidgetViewBinding | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveEmitter | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveModule | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveRenderer | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveSetParameterEntry | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveUserVariables | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveCommentBox | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveGraphParams | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveNode | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveBody | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveConstraint | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveShape | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveUIComponent | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveWidget | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveEventBinding | see mcp_map.py --find | ? | no recipe |
- (English) | DeleteEntity | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveComponent | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveVerseField | see mcp_map.py --find | ? | no recipe |
- (English) | Delete | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveWidgetAnimation | see mcp_map.py --find | ? | no recipe |
- (English) | RemoveWidgetBinding | see mcp_map.py --find | ? | no recipe |
- (English) | delete_all_marked_frames | see mcp_map.py --find | ? | no recipe |
- (English) | delete_anim_layer | see mcp_map.py --find | ? | no recipe |
- (English) | delete_marked_frame | see mcp_map.py --find | ? | no recipe |
- (English) | delete_space | see mcp_map.py --find | ? | no recipe |
- (English) | remove_actors_from_binding | see mcp_map.py --find | ? | no recipe |
- (English) | remove_all_bindings | see mcp_map.py --find | ? | no recipe |
- (English) | remove_binding | see mcp_map.py --find | ? | no recipe |
- (English) | remove_binding_tag | see mcp_map.py --find | ? | no recipe |
- (English) | remove_invalid_bindings | see mcp_map.py --find | ? | no recipe |
- (English) | remove_key_at_frame | see mcp_map.py --find | ? | no recipe |
- (English) | remove_root_folder | see mcp_map.py --find | ? | no recipe |
- (English) | remove_section | see mcp_map.py --find | ? | no recipe |
- (English) | remove_track | see mcp_map.py --find | ? | no recipe |
- (English) | remove_track_from_sequence | see mcp_map.py --find | ? | no recipe |

### `docs/manual/mcp-toolsets.md`

- **숫자의 출처.** 라이브 에디터는 `/mcp-snapshot`에 의해 2026-12-20(UEFN 6.0.0-61568780)에 매핑되었습니다: **툴셋 109개, 도구 1676개**(서버 자체의 accessMode 기준 읽기 668, 쓰기 905, 실행 103). 이 맵은 맵을 만든 컴퓨터에만 속하며, 이 장은 `tools/build_toolset_manual.py`에 의해 그 맵에서 생성됩니다. 에디터 없이 다시 측정한 값은 없습니다. 용도 열은 Epic의 문구가 아니라 키트가 쉬운 말로 설명한 각 계열의 내용입니다.
- | EditorToolset.AssetToolset | 에셋: 찾기, 생성, 복사, 이동, 삭제, 태그, 저장 | 24 | 13 | 11 | 0 | 16 |
- | PhysicsToolsets.PhysicsAssetToolset | 에셋: 찾기, 생성, 복사, 이동, 삭제, 태그, 저장 | 17 | 5 | 12 | 0 | 17 |

### `docs/manual/skill-catalog.md`

- (English) | `uefn-create-use-remove-one-script` | Create, use and remove a test object in ONE script call, so a failure never leaves clutter in the level. |
- (English) | `uefn-assets-data` | Create, find, copy, move and delete assets and data tables through the MCP. |
- (English) | `uefn-private-publish` | Upload a private island build, keep the access code, and verify it on a client before calling it publishable. |
- (English) User-level skills are installed in `~/.claude/skills/<name>/`. The kit does not delete skills you added yourself. A project can override any agent by putting an agent with the same name in its own `.claude/agents/` folder; the project's version wins, only there.

### `docs/manual/skills-and-lessons.md`

- (English) Your map names, task ids, notes and evidence stay in a private layer called `local/` and never leave. Only generalized patterns can be shared, after a privacy check, and only if you choose. See [Community](ch:community).
- (English) Then the tabs, in groups. **Queues**: *To approve* (lessons from your work, lesson packs and recipes that came back from the community, Fab lessons; one list, five per page, with *Approve all*, which includes the lesson packs without a conflict and asks once; a pack with a conflict is reviewed by hand) and *To share* (every lesson, recipe and the UEFN MCP proof, with its state). **Knowledge**: *Lessons*, *Recipes* and *Skills*. Every list has the same *State* column and the same buttons: an item is *Collected* (learned, waiting for something, the reason is shown), *Ready*, *Shared* (sent to the community, or released with the kit) or *Private*. **Keep private** takes an item out and **Make shareable** brings it back; **Promote all** and **Keep all private** act on the list on screen, and the filters are the states. Nobody chooses a section or decides recipe by recipe: a recipe goes out unless you keep it private. **Sources**: *Maps & products* (every project the kit learns from, with a bar) and *This map* or *This product*. **Engine**: *UEFN MCP*. **Settings**: *Community*. An item that you approve or send leaves its queue, and the numbers on the tabs always match the lists.

### `docs/manual/spending-fewer-tokens-with-mcp.md`

- 토큰은 글자 수를 4로 나눈 추정치입니다. 토큰 콘솔은 PC의 모든 세션을 집계하므로, 그 차이값(기준 실행의 934,210)은 공유된 값이며 세트별 수치에는 사용하지 않습니다. 사전 점검 훅과 에이전트 규칙은 측정하지 않았습니다. 실시간 실행 이후에 병합되었기 때문에 이들 자체의 절감량은 **측정되지 않았습니다**.

### `docs/manual/the-console.md`

- (English) - **Files parked for cleaning** (What's new and Models pages): the kit never deletes your files; replaced or old ones wait in the `_to_delete` folder of the project. **Open the folder to inspect** shows it in the file manager; **Delete everything** or **Delete this one** (one parked folder at a time, with a second click to confirm) cleans it when you decide. Old projects are migrated automatically on `/kit-update`: the old demo copy folder is moved there.
- (English) - **To share**: everything that can leave your computer (lessons, recipes, the UEFN MCP proof) in one list, with its state (collected, ready, shared, private) and a **Keep private** button. On the maintainer's computer ready items go out with the next release; the Community tab has a *View* switch (Maintainer / Contributor) to see what a user sees.
- (English) - **Editor tools** (before 43.00: UEFN MCP): the whole toolset in the same five states, for tools and for recipes: **proven on this UEFN** (the exact call worked while doing real work, on the UEFN build that is open now), **proven on an earlier UEFN, replay here** (it worked before, on 43.00 or earlier, or the build was not recorded (rows before 1.124.76): not proven here until a call of the same form works on this build), **answered** (the tool replied once), **not tried** and **to replay** (a call that failed, or a tool Epic changed, renamed its arguments or removed). The *By area* line is closed by default (it says how many areas there are, how many have a proven tool and the three largest); open it for a bar with the same four colours per area, in two columns. The page remembers if you left it open, and a long area name is shortened with a tooltip that shows the full name. Beside it, *Autodiscovery* shows what was found by itself (new, renamed, reworded, removed tools; first-seen dates; Epic's skills) and a compact *Not in the kit yet* list. Under the recipe line, *Checked against the editor tools* says how many recipes are unchanged, renamed (new name), have arguments changed, have their tool gone or are ambiguous, and how many use a tool the server marks write or execute. The *Validation* line counts every tool as **ok** (it answered), **failed** (a call that gave an error, in red, only when there is one) or **not tried** (nobody has called it yet, in grey): a tool that was never called is never counted as failed. The numbers follow the lab: every answered call in its ledger moves a tool to *answered*. It fills by itself, see [The MCP engine](ch:mcp-engine).
- (English) Free routing on or off, how Cod works (Free, Paid (plan), Mixed (plan then free), Safe), your provider keys with **Test keys**, the Keeper, the models used in the last 72 hours and the last errors. It needs the free router running: see [Free models and 24/7](ch:free-models).
- (English) **♪ Music** in the header plays the audio files of `Claude/music` in your project one after the other, in a loop (mp3, m4a, mp4, ogg, wav; alphabetical order, so start names with `01 `, `02 `... to choose it). The slider next to it sets the volume. The switch, the volume, the track and the position are kept by your browser, so another console page continues the music; after a page change a browser may want one click: the button then says **Resume**. The kit ships one track, `Nocturnal Focus.mp3`, once: delete it or add your own, a kit update never touches that folder again. Instructions are also in `Claude/music/README.md`.
- (English) The **Lock** switch next to it holds the pipeline's lock on purpose, so that no new one starts (a running one keeps running). Turning it off removes a lock set by hand or left by a process that is gone. For a process that has not finished a cycle for over 30 minutes it asks first, and it never kills the process. The line below shows who holds the lock, its age and the project folder the console is reading.
- (English) - a lock whose owner is gone is removed (a lock you set by hand never is);
- (English) Nothing of yours is deleted. Moved files stay in `Claude/relay/archive/self-clean/` for 30 days (setting `pipeline.archive_retention_days`, 0 keeps them forever), then only the files the tidy-up put there are deleted. The Problems page shows what the last tidy-up did. `Claude/logs/self-clean.log` says what happened. Your own `STOP` files are never touched. To see what it would do without changing anything: `python tools/cleanup.py --self-clean --lab <lab>`.
- (English) Logs are rotated once a day, and at kit start when a day was missed. The lines of past days move from each log into `logs/archive/` as compressed `.gz` files, one per log and day. Archives of the text logs (`*.log`) older than 7 days are deleted (setting `logs.keep_days`). Archives of the `.jsonl` records are never deleted: the console reads them together with the live file, so its numbers do not change. This covers the project's `Claude/logs`, the kit's own logs and the router's. Data files (token ledger, model health, recipes, MCP map) are never touched. A log another program holds open is retried and left for the next run.
- (English) The Settings page also has the switch "Sub-agents" (on by default) and the number "Max sub-agents" (1 to 5): paid workers may start helpers on a package; free models never do.
- (English) Nothing has to be ticked off. At every cycle of the pipeline a problem that is solved is removed: the package is finished, the blocked branch is merged, the missing file is back, the worker is up again. A parked package stays until you split it, fix it or drop it. Messages the kit cannot check are removed after 7 days (`console.problems_retention_days` in the settings).

### `docs/manual/the-second-brain.md`

- | `status` | 마지막 인제스트 이후 새로 추가, 변경, 삭제된 원본 파일(날짜가 아니라 내용 기준)과 오래된 페이지. 예: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
- - **처음에는 비어 있습니다.** 페이지가 약 50개 미만이면 좋은 검색 도구처럼만 동작합니다. 많은 맵에 걸쳐 쓸수록 가치가 커집니다.
- - **입력한 만큼만 좋습니다.** 비공개 파일, 아일랜드 코드, 키는 `raw/`에 넣지 마세요. 도우미가 읽는 내용은 모델로 전송됩니다.
- | 페이지가 계속 `quotes`에 실패합니다 | 인용문이 원본 파일에 단어 그대로 없습니다. 인용문을 정확히 다시 복사하거나 인용 줄을 삭제하세요 |

### `docs/manual/troubleshooting.md`

- (English) The official check is `python tests/run_all.py`, run from the kit repository root. It runs every test file in its own process, then the privacy, skill and token checks, and ends with a line such as `247/247 steps passed`. Use that number to say whether a change is safe. A step that passes leaves no temp files and a green run keeps only its summary; after a failure the log in `_private/test-runs/` says which temp folder was kept.
- (English) `/restore-point` makes a snapshot of your Verse code and documents, shows what changed since, or undoes a change. Run it without arguments to see what changed. A restore always shows what would change before it does anything, and never deletes files.
- (English) `/editor-changes` lists what the agents wrote to the open editor, session by session (created, set, moved, deleted; reading calls are left out). `/editor-changes undo-plan` prints the steps that would undo the newest session. It never touches the editor: a creation can be undone by deleting what it created, but a changed value, a move or a rename cannot, because the old value was not recorded. For those it says "manual": use the editor's own Undo, or a restore point for the Verse code. Deleting in a real project always waits for your yes.
- (English) Only one session at a time may write to the editor. If a second Claude session tries, its write is refused with a message that names the first session; reading is never blocked. The lock goes stale after ten minutes without a write. `python Claude/hooks/editor_lock.py status` shows who holds it, `release` removes it, and `UEFN_KIT_LOCK=0` switches it off for a session.
- (English) `update-my-profile.cmd` offers an optional block for auto mode. It tells Claude Code's safety check which folder and scripts are yours, and that pushing and publishing stay blocked there. It shows the difference first and writes only if you type GO; your own entries are not changed. To also trust a test project, set `DREAM_KIT_LAB` to its `Content` folder before you run it. See the difference at any time with `python tools\auto_mode_block.py show`, and take the block out with `python tools\auto_mode_block.py remove`. The block trusts scripts that helpers can edit, so read it before you type GO. `/kit-doctor` also points out allow rules that are too broad, stale, or that let a push through.

### `docs/manual/uefn-map-project.md`

- 프로젝트의 `Content` 폴더에서 세션을 여세요. 프로젝트에 아직 키트가 없으면 키트가 맵인지 Fab 제품인지 묻습니다. **맵**이라고 답하면 키트가 복사할 파일 수를 보여주고 승인을 요청합니다. 승인하면 `project-template/`의 내용을 `Content/`에 복사합니다(이미 있는 파일은 절대 덮어쓰지 않아요). 그다음 설정 단계를 실행합니다. 훅은 다음 세션부터 동작해요. 수동으로 하는 방법은 *빠른 시작*에 있습니다.
- | `Claude/docs/` | 아래에 나열된 프로젝트 고유의 문서. 이것은 여러분의 데이터입니다. 키트는 절대 덮어쓰지 않아요. |
