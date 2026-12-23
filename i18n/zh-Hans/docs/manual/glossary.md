<!-- i18n: lang=zh-Hans source=docs/manual/glossary.md reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/glossary.md">docs/manual/glossary.md</a>。</em></p>

# 术语表

本手册中所用词语的简短定义。

## ***anonymized***
套件在报告、文档和日志中用来替代个人标识符（Windows 用户名、电子邮件、主路径）的词语，遵循 GDPR（欧盟第 2016/679 号条例）的数据最小化原则。在二进制资产中，名称会被等长的星号覆盖。它仅适用于您自己的文件，绝不适用于 Epic 创建的资产。

## Agent（代理）
一个职责单一、带有自身指令的助手，例如 coder 或 QA 代理。代理是 `~/.claude/agents/` 中的文件。参见[您的团队](ch:your-team)。

## Aura（光晕）
控制台的强调色（六种可选，通过标题下方的小方块选择）。状态颜色从不属于它。

## Blueprint（蓝图）
套件对您这类地图如何构建所学到的内容：布局、游戏循环、设备及其连线、带有观测数值的规则、构建顺序。它保存在类型技能中，并在您的地图改变时重写。

## Console（控制台）
位于 `http://127.0.0.1:8765/` 的本地网页，用于显示正在工作的代理。参见[控制台](ch:the-console)。

## Constitution（宪法）
由 `/game-plan` 写入 `CONSTITUTION.md` 的游戏单页规则：带理由的原则、禁用词、名称和预算，以及自我修复块。破坏它的计划或任务是 CRITICAL 发现。参见[从创意到可玩的游戏](ch:from-idea-to-game)。

## Content folder（Content 文件夹）
UEFN 项目的 `Content/` 文件夹。Claude Code 从这里启动，套件的项目文件也位于其中。

## Curator（策展人）
社区流水线中提议推广哪些经验的一个步骤。维护者在每次发布之前验证每项提案。参见[社区](ch:community)。

## Doctor（医生）
`/kit-doctor`，一个检查项目套件文件健康状况的命令。

## Drift（漂移）
控制台的一个按钮，让光晕从一种颜色逐渐自行过渡到下一种颜色。

## Five needs（五项需求）
`/kit-doctor` 在项目中检查的五个方面：指令、状态、验证、范围和交接。

## Game spec（游戏规格）
`GAME-SPEC.md`，由 `/spec` 撰写：创意、循环、故事、成功标准和风险。它说明游戏是什么以及为什么，而从不说明它如何构建。它与 `SPEC.md` 不同，后者是从现有代码推导出来的。

## Genre（类型）
Epic 官方 Discover 类型之一。在保存任何内容之前，套件会请您确认类型和地图类型。

## Hook（钩子）
当某个事件发生时（例如试玩结束），Claude Code 自行运行的一个命令。

## Kit（套件）
整个软件包：代理、技能、规则、项目脚手架和控制台。

## Lesson（经验）
从一张地图中学到的一条简短、通用的内容，带有一个信任等级。您可以批准、编辑或拒绝每一条。参见[技能与经验](ch:skills-and-lessons)。

## Loop (MVP)（循环，MVP）
用五行描述的最小可玩游戏：Action、Rule、Reward、End、Replay（为什么您还会再玩）。规格的第一个故事就是循环本身。

## Map type（地图类型）
类型内部某种地图的自由命名，例如 pillars 或 checkpoint-race。

## MCP
模型上下文协议，是 Claude 与正在运行的 UEFN 编辑器通信的方式。服务器监听端口 8000。参见[MCP 引擎](ch:mcp-engine)。

## Pilot demo（试点演示）
Chicken Roundup，一个随套件提供的完整示例（规格、宪法、计划、任务、试玩清单）。`/demo`（或 `/demo --auto`）会在一个全新的空白测试项目中运行它，绝不会在您的真实地图中运行。

## Pixel wave（像素波）
当面板数据变化时，从其上方掠过的一小波半透明的小方块。

## Plan（计划）
`PLAN.md`，由 `/game-plan` 撰写：按故事列出设备、Verse 文件、资产、手动步骤、构建顺序，以及降低每项风险的任务。

## Plan first（先规划）
一条规则：在 `ROADMAP.md` 中开立带有验收标准的任务之前，不编写任何代码。

## Published map（已发布的地图）
在 Epic 一侧拥有岛屿代码的地图。只有来自已发布地图的经验才能与社区分享。

## Readiness（就绪度）
“评分”页面上一个诚实的百分制数字：只计入已被证实的工作。

## Recipe（配方）
如何重建某物（设备、机制、地图模板、材质）的分步说明，附带其 Verse 代码。它与经验不同：经验是一条简短的规则。参见[社区](ch:community)。

## Restore point（还原点）
使用 `/restore-point` 制作的 Verse 代码和文档快照。

## Second brain（第二大脑）
位于任何项目之外的一个纯文本文件夹（Obsidian 库），由 `second-brain-librarian` 维护。它保存有效的做法、无效的做法、经验以及套件自身的知识，每个项目都会读取它。在您提供文件夹之前它是关闭的。参见[第二大脑](ch:the-second-brain)。

## Hot cache（热缓存）
第二大脑中的 `wiki/hot.md`：十几行内容，说明您正在做什么、最近改动了什么以及仍有哪些未解决的问题。它是每次会话中最先读取的内容。

## Self-healing（自我修复）
套件自行修复小缺陷，但只修复宪法中封闭清单上的缺陷（每个缺陷 3 次尝试，每次会话 10 次，并设有还原点和撤销功能）。更大的缺陷会先询问您。

## Skill（技能）
一个知识文件夹，只有当任务需要时 Claude 才会读取它。参见[技能目录](ch:skill-catalog)。

## Sources consulted（已查阅的来源）
规格和计划中的一节，列出研究步骤使用的内容（第二大脑、类型经验、技能、配方）。“None found”是一个诚实的回答。

## UEFN
Unreal Editor for Fortnite，即 Fortnite 的 Unreal 编辑器。

## Verse
UEFN 的编程语言。
