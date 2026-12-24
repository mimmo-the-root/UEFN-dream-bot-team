<!-- i18n: lang=zh-Hans source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../README.md">README.md</a>。</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team：用于 Fortnite 地图的 AI 代理与 MCP 工具

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** 是一个免费、开源的 Claude Code 套件，它借助一支 AI 代理团队来构建、测试和改进 **UEFN**（Unreal Editor for Fortnite）地图。您描述游戏；团队负责规划，通过 **UEFN MCP** 进行构建，编写 **Verse** 代码，由两名相互独立的审查员检查自己的工作，并在任何属于您的步骤上停下来询问您。绝不会在您背后删除任何内容，您不点头，就不会发布任何内容。

**[设计理念](docs/PHILOSOPHY.md)**（五分钟） | **[背后的故事](docs/MANIFESTO.md)** | **[使用手册](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114 是**第一个里程碑**，而不是终点：从一个创意到可玩原型的完整流程，以及一个可以继续改进的基础。我们不会止步于此。

## 您将获得什么

- **三十五个代理，各司其职**（二十个团队代理、五个用于实验室的 UEFN MCP 子代理，以及十个区域代理，每个负责编辑器工具的一个区域）。编写代码的那个代理从不审查自己的代码。
- **先规划的工作流程。** 创意、规格、计划、任务、环境、构建、审计、交付。只有当两名独立审查员意见一致时，任务才算完成；属于您的步骤会显示为“轮到您”，而不会显示为绿色。
- **完整映射并跟踪的 UEFN MCP。** 在 UEFN 6.0.0 上有 109 个工具集和 1676 个工具（服务器声明为 668 个读取、905 个写入、103 个执行；在 43.00 上为 807 个，在 42.40 上为 388 个），由套件自行发现并比对，因此悄悄的更新或被重命名的工具也会被察觉；每个工具都处于五种状态之一（在本 UEFN 上已验证、在较早的 UEFN 上已验证且可在此重放、已回答、未尝试、待重放），已知会导致编辑器崩溃的工具会被拒绝执行。
- **默认开启的免费模型保活器。** 一个小型后台助手只检查免费模型（每 10 分钟一轮，每天最多 100 次调用，在所有路由器模式下都不会检查付费模型）。要关闭它，请使用控制台“模型”页面上的保活开关，或创建文件 `Claude/KEEPER-STOP`；它不产生任何费用。
- **一个包含 223 种游戏机制的目录**（`/mechanic`）：每种机制需要什么、它的边界情况和常见缺陷，以及 UEFN 如何实现它。
- **Agent Console（代理控制台）。** 一个本地仪表盘：谁在工作、游戏处于什么阶段、什么需要您处理、花费了多少，以及一个“评分”页面，用于将游戏与其自身计划进行对比。
- **它从您的地图中学习，并将您的数据保存在您的电脑上。** 分享经验是可选的，默认为私密。
- **用于您所销售产品的 Fab 模式**：套件会根据 Epic 的规则检查包装，编写商品列表和用户手册，且不会在产品中安装任何东西。
- **免费，采用 MIT 许可**，适用于一座岛屿，也适用于五十座。

## 哪些已被证实，哪些没有

我们将在真实编辑器上运行过的内容，与仅经离线检查的内容区分开来。每个版本都会重复这张表。

| 部分 | 状态 |
|---|---|
| UEFN MCP 配方（614 个中的 599 个） | 每一个都在较早版本 UEFN（43.00 及更早）的真实编辑器上运行并回读过。目前尚未在当前 UEFN 版本（6.0.0）上得到证实：只有在记录了 UEFN 版本后，证明才会被计入，因此它们显示为在较早的 UEFN 上已证实，可在此重放 |
| Chicken Roundup 试验地图（通过 MCP 构建，Verse 可编译，引用已回读） | 已在真实编辑器中构建并回读；完整的玩家对局仍在验证中，该行会在游玩后更新 |
| 控制台页面、设计规则、套件测试 | 通过测试和 `ui_lint.py` 进行离线检查；`tools/shoot_consoles.py` 会在真实浏览器中打开每个页面 |
| Fab 检查、经济模拟器、比赛检查、静态 Verse 检查 | 在示例项目上进行离线检查 |

## 您不需要这个套件的情况

- 您只是修改一个设备或一行 Verse。直接询问 Claude Code；对于一个十分钟的修复来说，套件的计划、审查和文档属于额外负担。
- 您已经熟练编写 Verse，一个助手就够用了。当您要同时处理许多地图，或想要审计记录时，套件才会发挥作用。
- 您的项目不是 UEFN。配方、MCP 映射和代理都是针对 Unreal Editor for Fortnite 的。
- 您不使用 Claude Code，或者您不希望项目中出现额外文件。地图项目会获得一个 `Claude/` 文件夹和项目规则（Fab 产品则不会获得）。
- 您希望尽可能少地消耗令牌。两名审查员和持续更新的文档会有意地增加令牌消耗。

## 从创意到可玩的游戏

| 步骤 | 您输入 | Claude 编写 | 由您决定 |
|---|---|---|---|
| 创意、类型、规格 | `/spec "your idea"` | `GAME-SPEC.md`（五行循环、故事、成功标准、风险、来源） | 类型，一次批准 |
| 原则与计划 | `/game-plan` | `CONSTITUTION.md`、`PLAN.md` | 一次批准 |
| 任务 | `/task-list` | `ROADMAP.md` 中的任务表 | 无 |
| 检查 | `/consistency` | 一份只读报告 | 先修复哪一项 |
| 环境与试玩 | `/environment`、`/environment --playtest` | 环境概览、`PLAYTEST.md` | 只有您才能完成的步骤 |
| 审计 | `/audit` | `AUDIT.md`：小缺陷已修复，严重缺陷已列出 | 如何处理每个严重缺陷 |
| 交付 | `/delivery` | `DELIVERY-GATE.md` | 由您亲自勾选每一项，并完成私人发布 |

### 试用试玩演示

套件附带 Chicken Roundup：规格、计划、任务和一份试玩清单。**请勿使用您的真实地图。** 新建一个空白的 UEFN 项目，在其 `Content` 文件夹中打开 Claude Code，运行 `/kit-update`，然后运行 `/demo`（由您亲自操作）或 `/demo --auto`（AI 批准每一步）。文档页面上的秒表会为这次运行计时。如果它在红色处停止，只做它所说的内容，然后继续。

## Agent Console

所有页面使用同一套设计系统：颜色表示状态（绿色为已完成，琥珀色为轮到您，红色为受阻，青色为运行中，灰色为未开始），仅使用克制的动效、清晰的对比度和朴素的文字。参见[控制台设计](docs/console/DESIGN.md)和[控制台产品说明](docs/console/PRODUCT.md)。

**控制台**，团队工作状况（演示数据）：

![Agent Console](docs/images/agent-console.png)

**文档**，从创意到交付，并显示下一步操作和轮到您的事项：

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**技能**，等待您处理的事项以及套件学到的内容：

![Knowledge page](docs/images/agent-console-skills.png)

**流程**，以看板形式展示流水线，并显示每个代理的令牌：

![Flow page](docs/images/agent-console-flow-of-flows.png)

此外还有：**统计**（时间与令牌）、**评分**（游戏对照计划，逐项对比）、**动态**（套件的变更）、**Models**（免费路由与密钥）以及 **Fab**（产品包是否就绪）。

## 最新动态（v1.108 - v1.124.150）

- **v1.124.108 至 v1.124.150**：自动流水线有一个总开/关开关，并且每个任务或版本各有一个开关；它会自我清理并轮换日志；“问题”页面只列出仍然有问题的项目；“流程”页面始终显示流水线正在做什么；控制台和使用手册提供更多语言版本（`i18n/`）。
- **v1.124.107**：看门狗测试可在未安装 Claude Code 或 OpenCode 的机器上通过（GitHub 运行器）。
- **v1.124.95**：套件只对 UEFN 项目采取行动，并且只停止它自己启动的控制台，从不停止仅仅占用端口的程序。
- **v1.124.94**：自动流水线会启动自己的工作者（无界面的 Claude Code 或 OpenCode，以安装的为准；设置 `pipeline.worker`），并在缺少工作者程序时明确说明。
- **v1.124.92**：Cod 通过脚本认领每个中继任务包（运行文件夹、有效租约、HEARTBEAT、路线图任务），因此任务页面在其工作期间保持准确。
- **v1.124.68**：“最新动态”页面不再显示游戏比赛卡片，暂存的文件列表会自行重试。
- **v1.124.67**：`exit` 会关闭控制台服务器和流水线守护进程，套件更新后出现的 Stop 钩子错误已消除。
- **v1.124.66**：发布检查在 GitHub 上通过：挂起的测试不再导致运行器崩溃，仅限 Windows 的重置实验室测试在其他系统上跳过。

- **v1.124.61**：路由器的安全修复：标头值不再能拆分响应，转录缩减改为一次性读取文本，Origin 检查拒绝末尾的换行符。

- **v1.124.60**：三种成本模式（付费/混合/免费），进度探测保留已启动的任务包，模型保活不设上限，热缓存按工作者分开，守护进程/看门狗已修复，统一的模型决策路由。

- **v1.119，每个区域一个代理。** 十个代理各自负责 807 个编辑器工具中的一块（读取、关卡与 PCG、资产、设备、Scene Graph、Verse 与会话、UI、特效与音频、性能分析、Sequencer）；防护机制确保每个代理只在自己的区域内工作。
- **v1.118，机制。** 包含 223 种机制的目录，支持 `/mechanic find`、`show` 和 `check`；九种类型的 90 条参考经验；交付关卡中的无障碍检查；经验包的“全部批准”；经验数据随实验室更新。
- **v1.117，UEFN 43.00。** 新的工具名称，自动发现新增、重命名和移除的工具，Epic 的技能，每次发布都使用的 `uefn-version-upgrade`，任务、性能分析和 PCG 技能，文档页面上每次发布的循环进度条，以及控制台可以看到工作者的脚本。
- **v1.116，诚实的检查。** 无法检查的项目会报告为未评估，绝不会记为通过（交付关卡、评分、`/kit-doctor`），超过 40 KB 的文档会分段阅读，而不是整体阅读。
- **v1.115，类型指南与设计规则。** 策略（塔防）、射击、死亡跑酷、平台跳跃、冒险与角色扮演、模拟与经营，以及生存与肉鸽的入门指南；七种机制配方（战利品箱、波次、商店、关卡、需求、有序步骤、检查点）；关于手感、布局、镜头与声音以及敌人的简短设计规则；“动效”按钮和顶部的光带重新可用。
- **v1.114，研究与设计。** `/spec` 和 `/game-plan` 从套件的知识出发并写下其来源；`/environment` 列出只有您才能完成的事项；所有控制台页面使用同一套设计系统（`console-ui` 技能和 `ui_lint.py`），更轻的脉冲效果，对齐的数字，去掉了侧边条纹；创意与理念以文字和图片呈现。
- **v1.113，从规格到任务。** `/game-plan`、`/task-list`、`/consistency`。
- **v1.112，从创意开始。** 带类型、三个变体和可衡量标准的 `/spec`。
- **v1.111，共享内容的统一工作流程。** 经验、配方、技能和 MCP 证明共用同一套状态和按钮。
- **v1.110，按标签页组织的经验页面、LEARN、Fab 检查清单。**
- **v1.109，Fab 产品、经济模拟器、安全编辑**（编辑器锁、撤销计划、静态 Verse 检查）。
- **v1.108，为比赛和评分页面做好准备**；套件可以从 GitHub 自行更新。

每个版本都记录在 [CHANGELOG.md](CHANGELOG.md) 中。

## 入门

请阅读**[使用手册](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**：15 分钟快速入门、完整设置（每台机器一次，每个项目一次）、团队介绍、逐页的控制台说明以及故障排除。控制台服务器运行时，同一本手册也可以在套件内通过 `http://127.0.0.1:8765/manual/` 访问。设置过程中特意保留了几个手动步骤，以便您了解安装了什么。

## 仓库结构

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

## 贡献

欢迎提交 Issue 和 Pull Request，详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。如果您在套件本身中发现了缺陷，请提交 Issue，并注明相关的代理或钩子，以及您的预期与实际结果。请遵守[行为准则](CODE_OF_CONDUCT.md)；安全问题请按照 [`SECURITY.md`](.github/SECURITY.md) 中的说明私下报告。技能机制的设计思路改编自一个第三方项目（MIT 许可，参见 `THIRD-PARTY-NOTICES.md`）。

## 许可证

MIT，参见 [`LICENSE`](LICENSE)。可以使用、分支、发布，并将其用于您自己团队的设置中。
