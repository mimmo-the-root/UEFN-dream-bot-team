<!-- i18n: lang=zh-Hans source=docs/manual/your-team.md reviewed=no srcsha=7f2b312d6417 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/your-team.md">docs/manual/your-team.md</a>。</em></p>

# 您的团队

二十二个代理，每个都有一个职责单一的工作，使编写代码的人永远不是批准代码的人。

您不需要记住所有代理。在日常工作中，您与 Claude 交谈，它会调用合适的代理。您也可以按名称请求某个代理。

## 如何调用代理

- 用平实的语言：*use the coder agent to add the respawn checkpoint*。
- 按名称，这能保证交接：`@"coder (agent)" add the respawn checkpoint`。
- 或者只描述任务。Claude 可以根据每个代理的描述挑选代理。

## 一项任务的路径

每项更改都遵循相同的五个阶段，并在控制台上实时显示：

1. **planner-docs** 在路线图中开立一项任务，并写明其验收标准。
2. **intent-gate** 检查任务是否足够具体，能够在不靠猜测的情况下完成。
3. **coder** 编写代码并进行编译。
4. **intent-reviewer** 逐行检查结果是否符合验收标准。
5. **compliance-reviewer** 检查套件的机械规则：日志、命名、多人权限等等。只有在此之后，**planner-docs** 才会将任务标记为 Done。

> **注意** coder 从不关闭它自己的任务。必须先由两名相互独立的审查员通过。

## 代理及其模型

成本很重要。套件把较便宜的模型用于主要是检查或记账的工作，而把较强的模型用于需要判断力和代码的工作。

| 代理 | 模型 | 它做什么 |
|---|---|---|
| project-bootstrap | Sonnet | 每个项目开始时只使用一次：梳理现有代码，或为新项目提出问题。 |
| planner-docs | Haiku | 负责路线图和状态。开立和关闭任务。 |
| intent-gate | Haiku | 在编写任何代码之前检查任务是否清楚。 |
| coder | Sonnet | 在编译与修复循环中编写和修复代码。 |
| coder-prep | Sonnet | 内部辅助：并行编写一个独立的代码区域。 |
| intent-reviewer | Sonnet | 第一道审查关卡：它是否做到了任务所要求的？ |
| compliance-reviewer | Haiku | 第二道审查关卡：它是否遵循套件的规则？ |
| qa-regression | Sonnet | 在更改和试玩之后发现回归问题和未被察觉的缺陷。 |
| release-gate | Sonnet | 发布前根据项目自身文档给出“通过”或“不通过”。 |
| codebase-auditor | Sonnet | 按需对整个代码库进行独立审计。 |
| skill-reflector | Haiku | 在一次真实试玩之后，为您的类型提出经验。 |
| piece-orchestrator | Sonnet | 将大任务切分为小块，每块在一个全新的短会话中运行（`/pieces`）；失败的块会被再次切分（最多 3 层），然后在至少 10 个其他免费模型上尝试，之后跳过：整个运行从不会因失败而停止。 |
| learn-slicer | Sonnet | 内部：在全新上下文中运行地图学习的一个切片（一批代码、一批文档、设备、蓝图）；仅由 `/learn-map` 启动。 |
| growth-manager | Sonnet | 有关让地图被发现和被游玩的一切：标题、缩略图、预告片、发布计划。 |
| materials-expert | Sonnet | 审计并复用项目中的材质。 |
| template-reader | Sonnet | 只读地阅读一个 Epic 模板。 |
| second-brain-librarian | Sonnet | 可选：维护一个共享的、记录可复用机制的 Obsidian 库。 |
| second-brain-trainer | Sonnet | 可选：对项目进行有计划的扫描，以填充该库。 |
| Explore | Haiku | 只读的搜索与阅读：查找文件、阅读日志、列出文件夹内容、总结长文档。应使用它，而不是通用代理（通用代理使用会话所用的模型，完成同样的阅读成本约高出十倍）。它从不编辑或作出决定。 |
| second-brain-scout | Haiku | 训练器的内部辅助：只读地分析一个区域。 |

Haiku 是较轻、较便宜的模型；Sonnet 是较强的模型。没有代理使用 Opus。

> **提示** 只做检查的代理，其报告被有意保持简短：它们的报告会进入您的主会话，那是花费文字最昂贵的地方。

## 五个 MCP 子代理

三十二个代理中有五个是子代理，通过 UEFN 的 MCP 完成动手工作。您不需要自己调用它们：`coder` 会调用它们，每个只负责一项狭窄的任务（大约 15 次 MCP 调用，回复最多 10 行），然后汇总结果。同一时间只有其中一个会写入，因为编辑器是一个共享的单一实例。

| 子代理 | 模型 | 职责 |
|---|---|---|
| mcp-build | Haiku | 探索实验室：在一次性实验室项目中进行 Verse 写入、`BuildAll`、脚本批处理。不用于构建您的游戏。 |
| mcp-session | Sonnet | 编辑器内试玩冒烟测试与日志判定。 |
| mcp-level | Sonnet | 探索实验室：在一次性实验室项目中处理 Actor、设备、事件绑定、实体、网格体、物理资产。不用于构建您的游戏。 |
| mcp-ui-assets | Haiku | 控件蓝图、资产和数据表。 |
| mcp-material-vfx | Haiku | 探索实验室：在一次性实验室项目中处理材质、材质实例和 Niagara。不用于构建您的游戏。 |

## 十个区域代理

对于您自己的游戏，另外还有十个代理，各自负责 UEFN 工具的一个区域。主会话（或作为协调者的 Cod）会把一个步骤交给合适的代理；每个代理都会回读它所做的更改，并用十行回答。套件的防护会拒绝属于其他代理的工具，并说明由谁负责，因此两个代理永远不会争抢编辑器。对编辑器核心的读取对所有人开放。

| 代理 | 模型 | 负责 |
|---|---|---|
| scene-scout | Haiku | 读取场景和资产；场景捕获。从不更改任何内容。 |
| env-builder | Sonnet | Actor、组件、文件夹、数据层、摄像机、PCG、几何体、物理资产。 |
| asset-builder | Sonnet | 材质、纹理、数据表、集合、网格体、导入。 |
| device-builder | Sonnet | 放置设备、属性、事件绑定、游戏玩法标签。 |
| entity-builder | Sonnet | Scene Graph 实体、组件、预制体。 |
| verse-dev | Sonnet | Verse 构建、推送、会话、日志。 |
| ui-builder | Sonnet | 控件、视图模型、控件动画。 |
| fx-audio | Sonnet | Niagara 与 MetaSound。 |
| perf-profiler | Sonnet | 空间分析器与 Insights 测量。 |
| cinematics | Sonnet | Sequencer 序列、轨道、关键帧。 |

## 报告告诉您什么

审计代理（`qa-regression`、`release-gate`、`codebase-auditor`）会在每份报告末尾写两行：它们**验证**了什么，以及它们**没有**验证什么。通过的判定从不会对其未检查的内容保持沉默。

## 为某个项目覆盖代理

在该项目的 `.claude/agents/` 文件夹中创建一个同名的代理。它只在那个项目中生效。

## 节省令牌

负责编写的会话保持在一个模型上（Sonnet 5.5 中等强度对于范围明确的编码已经足够），并且仍然是唯一在编辑器中写入的会话。节省来自于由谁来阅读，而不是来自于使用更大的模型。

- **阅读交给 `Explore`（Haiku）。** 查找文件、阅读日志、列出文件夹或关卡、总结长文档：请求 `Explore`，而不是通用代理。在 Haiku 上阅读的成本约为在 Sonnet 上阅读的十分之一。`coder`、审查员和审计员保持各自的模型。
- **不要设置 `CLAUDE_CODE_SUBAGENT_MODEL`。** 根据 Claude Code 版本的不同，它可能会在没有任何警告的情况下，把每个代理（包括 coder）都强制设为小模型。
- **学习以切片方式运行**（`/learn-map`）：每个切片使用一个全新的 `learn-slicer`。过去那个被反复恢复的单一代理，每次恢复都会重新读取 136k 到 425k 个令牌，是所测量项目中最大的单项成本。
- **保持任务的第一条消息简短而精确**，写明文件名，使任何代理都无需扫描整个项目。

### 在真实工作中进行测量

在更改其他任何东西之前，先在真实工作中进行测量（游戏比赛是很好的一个场景）。每项完成的任务都要在 `Claude/logs/token-notes.md` 中添加一行：日期、任务 ID、会话的模型和强度、运行了哪些子代理（类型和模型），以及来自 `/usage` 的数字（以及会话开始时的 `/context`）。只比较相同规模的任务。

之后要逐项测试的内容，每次只改一项，并与这些记录行进行对照：
1. 带有自动检查的任务（`/verse-check`、测试、Fab 清单）：以低强度运行，只有在检查失败时才以高强度重复。
2. 将 `learn-slicer` 从 Sonnet 改为 Haiku：只有在它排队的提案质量保持一样好时才保留。
3. 为子代理设置 `CLAUDE_CODE_SUBAGENT_EFFORT`（Claude Code 2.1.316 或更高版本），先在实验室项目中测试。
4. 在 `/context` 显示固定部分到底有多大之后，把两份 `CLAUDE.md` 文件中依情况而定的部分移到按需阅读的参考资料中。
只有当一个启动写入代理的协调者，每完成一项任务的成本不高于单一写入者，并且最终检查相同时，才会被采用。
