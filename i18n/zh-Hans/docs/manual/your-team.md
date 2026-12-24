<!-- i18n: lang=zh-Hans source=docs/manual/your-team.md reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 你的团队

三十-five 个 agent，每个只做一项狭窄的任务，这样写代码的人从来不会是批准的人。

你不需要记住它们所有。在日常工作中，你会与 Claude 交谈，由它调用正确的 agent。你也可以按名字来请求某个 agent。

## 如何调用一个 agent

- 用自然语言：*使用 coder agent 加入重生检查点*。
- 按名称调用，它能保证交接：`@"coder (agent)" add the respawn checkpoint`。
- 或者只描述任务。Claude 可以在每个 agent 的描述中为你挑选。

## 一个任务的路径

每一次改动都遵循相同的五个阶段，在控制台上实时显示：

1. **planner-docs** 在路线图中打开一个任务，并附上它的接受标准。
2. **intent-gate** 检查该任务是否具体到足以构建而无需猜测。
3. **coder** 编写代码并编译它。
4. **intent-reviewer** 逐行检查结果是否符合接受标准。
5. **compliance-reviewer** 检查该工具包的机械规则：日志、命名、多人权限等。只有这样，**planner-docs** 才会将任务标记为 Done。

> **Note** coder 永远不会自己关闭自己的任务。在此之前必须有两个独立的审阅者通过。

## agent 及其模型

成本很重要。该工具包在大多是检查或记账的工作上使用更便宜的模型，在需要判断和代码的地方使用更强的模型。

| Agent | 模型 | 它做什么 |
|---|---|---|
| project-bootstrap | Sonnet | 项目开始时使用一次：梳理现有代码，或为新项目提问。 |
| planner-docs | Haiku | 负责路线图和状态。开启和关闭任务。 |
| intent-gate | Haiku | 在写任何代码之前检查任务是否清楚。 |
| coder | Sonnet | 编写并修复代码，处于编译与修复的循环中。 |
| coder-prep | Sonnet | 内部助手：并行编写一个独立的代码区域。 |
| intent-reviewer | Sonnet | 第一道审查门：它是否做到了任务要求的事？ |
| compliance-reviewer | Haiku | 第二道审查门：它是否遵守工具包的规则？ |
| qa-regression | Sonnet | 在改动和试玩之后发现回归问题和未见过的缺陷。 |
| release-gate | Sonnet | 发布前根据项目自身的文档决定通过或不通过。 |
| codebase-auditor | Sonnet | 按需对整个代码库做独立审计。 |
| skill-reflector | Haiku | 在真实试玩之后为你的类型提出经验教训。 |
| piece-orchestrator | Sonnet | 把大任务切成小块，每块在全新的短会话中运行（`/pieces`）；失败的块会再次切分（最多 3 层），然后在至少 10 个其他免费模型上尝试，之后跳过：运行永远不会因一次失败而停止。 |
| learn-slicer | Sonnet | 内部：用全新上下文运行地图学习的一个切片（一批代码、一批文档、装置、蓝图）；仅由 `/learn-map` 启动。 |
| growth-manager | Sonnet | 一切与让地图被发现和游玩有关的事：标题、缩略图、预告片、发布计划。 |
| materials-expert | Sonnet | 审计并复用项目中的材质。 |
| template-reader | Sonnet | 以只读方式阅读 Epic 模板。 |
| second-brain-librarian | Sonnet | 可选：维护一个存放可复用机制的共享 Obsidian 知识库。 |
| second-brain-trainer | Sonnet | 可选：有意识地扫描项目以填充该知识库。 |
| Explore | Haiku | 只读搜索与阅读：查找文件、读取日志、列出文件夹内容、总结长文档。用它代替 general-purpose agent（后者使用会话的模型，同样的阅读成本约高十倍）。它从不编辑，也不做决定。 |
| second-brain-scout | Haiku | trainer 的内部助手：只读分析一个区域。 |

Haiku 更轻、更便宜；Sonnet 更强。没有 agent 使用 Opus。

> **Tip** 只负责检查的 agent 会有意让他们的报告简短：他们的报告会落到你的主会话中，而那里是花费字数最昂贵的地方。

## 五个 MCP 子 agent

三十五个中的五个是通过 UEFN 的 MCP 动手做工作的子 agent（标记为 “Exploration lab” 的三个不会安装到您的用户配置中）。你不会自己调用它们：`coder` 会调用它们，每个只做一项狭窄的任务（大约 15 次 MCP 调用，回复最多 10 行），然后组装结果。一次只有其中一个写入，因为编辑器是单个共享实例。

| Sub-agent | Model | Job |
|---|---|---|
| mcp-build | Haiku | Exploration lab: Verse writes, `BuildAll`, scripting batches, in a disposable lab project. Not used to build your game. |
| mcp-session | Sonnet | Play-in-editor smoke test and the log verdict. |
| mcp-level | Sonnet | Exploration lab: actors, devices, event bindings, entities, meshes, physics assets, in a disposable lab project. Not used to build your game. |
| mcp-ui-assets | Haiku | Widget Blueprints, assets and data tables. |
| mcp-material-vfx | Haiku | Exploration lab: materials, material instances and Niagara, in a disposable lab project. Not used to build your game. |

## 十个领域 agent

为了你的游戏，还有十个 agent，每个负责 UEFN 工具的一个领域。主会话（或作为协调者的 Cod）将一步交给正确的 agent；每个 agent 都会读回它更改的内容，并用十行来回答。该工具包的守卫会拒绝属于其他 agent 的工具，并说明是谁负责的，因此两个 agent 永远不会就编辑器争夺。对编辑器核心的读取对所有人开放。

| Agent | Model | Owns |
|---|---|---|
| scene-scout | Haiku | Reads of the scene and assets; scene capture. Never changes anything. |
| env-builder | Sonnet | Actors, components, folders, data layers, camera, PCG, geometry, physics assets. |
| asset-builder | Sonnet | Materials, textures, data tables, collections, meshes, imports. |
| device-builder | Sonnet | Place devices, properties, event bindings, gameplay tags. |
| entity-builder | Sonnet | Scene Graph entities, components, prefabs. |
| verse-dev | Sonnet | Verse build, push, sessions, logs. |
| ui-builder | Sonnet | Widgets, view models, widget animations. |
| fx-audio | Sonnet | Niagara and MetaSound. |
| perf-profiler | Sonnet | Spatial Profiler and Insights measurements. |
| cinematics | Sonnet | Sequencer sequences, tracks, keys. |

## 报告告诉你什么

审计 agent（`qa-regression`、`release-gate`、`codebase-auditor`）在每份报告的最后都以两行结束：它们**验证**了什么，以及没有**验证**什么。一次通过永远不会对它没有检查的内容保持沉默。

## 为一个项目覆盖一个 agent

在该项目的 `.claude/agents/` 文件夹中创建一个同名的 agent。它只在那里获得优先。

## 更少地使用 token

负责编写的会话保留在一个模型上（中等努力下的 Sonnet 5.5 就足以处理范围明确的编码），并且是唯一在编辑器中写入的。节省来自于谁去阅读，而不是来自更大的模型。

- **阅读交给 `Explore`（Haiku）。** 查找文件、读取日志、列出文件夹或关卡、总结长文档：请求 `Explore`，而不是通用 agent。在 Haiku 上阅读费用约为 Sonnet 上阅读费用的十分之一。`coder`、审阅者和审计员保持自己的模型。
- **不要设置 `CLAUDE_CODE_SUBAGENT_MODEL`。** 根据 Claude Code 的版本，它可能在没有警告的情况下把所有 agent（包括 coder）都强制到小模型上。
- **学习分片进行**（`/learn-map`）：每个分片一个新的 `learn-slicer`。旧的单个 agent 反复恢复，每次恢复都会重新阅读 136k 到 425k token，并曾经是测量项目中最大的单项成本。
- **保持任务的第一条消息简短而精确**，包含文件名，这样没有 agent 需要扫描项目。

### 在真实工作中测量

在做其他任何更改之前，请在真实工作中测量（游戏黑客松是个好例子）。对于每个完成的任务，向 `Claude/logs/token-notes.md` 添加一行：日期、任务 ID、会话的模型和努力程度、运行的子 agent（类型和模型），以及 `/usage` 的数字（以及会话开始时的 `/context`）。只比较大小相同的任务。

之后一次只更改一项并针对这些行进行测试：
1. 带自动检查的任务（`/verse-check`、测试、Fab 检查清单）：在低努力下运行，仅当检查失败时再在高努力下重复。
2. `learn-slicer` 改用 Haiku 而不是 Sonnet：只有当它排队的提案保持同样好时才保留。
3. `CLAUDE_CODE_SUBAGENT_EFFORT`（Claude Code 2.1.316 或更高）用于子 agent，先在实验项目中。
4. 把两个 `CLAUDE.md` 文件中的情境部分移到按需读取的引用中，在 `/context` 显示固定部分实际有多大之后。
只有当它每个完成任务的成本不高于单个 writer，且具有相同的最终检查时，才采纳一个启动 writer agent 的协调者。
