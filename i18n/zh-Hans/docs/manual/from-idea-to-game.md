<!-- i18n: lang=zh-Hans source=docs/manual/from-idea-to-game.md reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 从想法到可玩的游戏

新游戏在工具包中的完整路径，逐步说明：你输入什么、Claude 写入什么、你决定什么，以及你在 Docs 页面看到什么。普通项目和游戏黑客松（jam）中的路径相同。

## 路径一览

| 步骤 | 你输入 | Claude 写入 | 你决定 | Docs 页面显示 |
|---|---|---|---|---|
| 1. 想法与类型 | `/spec "a farm game: round up the chickens"` | 想法卡片、三个带分数的变体 | 类型、变体 | **Idea** 标签页，包含分数和类型徽章 |
| 2. 规范 | (same command) | `GAME-SPEC.md`：五行循环、故事、成功标准、风险 | 规范与分数的批准 | **Spec** 标签页，包含故事和风险等级 |
| 3. 原则与计划 | `/game-plan` | `CONSTITUTION.md` 和 `PLAN.md` | 批准计划 | **Plan** 标签页，每个故事一个区块 |
| 4. 任务 | `/task-list` | `ROADMAP.md` 中的任务表 | 无，除非你想重排 | **Roadmap** 标签页，下一个任务在顶部 |
| 5. 检查 | `/consistency` | 只读报告，从 CRITICAL 到 LOW | 先修复什么 | 下一步操作横幅 |
| 6. 环境 | `/environment` | 只读读取，然后是安全修复 | 关闭或重新打开 UEFN，只有你能做的步骤 | **Status** 标签页 |
| 7. 构建与玩测 | `/environment --playtest`，然后是 coder | `PLAYTEST.md`，回归任务 | 什么算 bug，什么算正常 | **Bugs** 和 **Roadmap** 标签页 |
| 8. 审计 | `/audit` | `AUDIT.md`：单独修复的小 bug，其余列出 | 每个严重发现 | **Bugs** 标签页 |
| 9. 交付 | `/delivery` | `DELIVERY-GATE.md` | 你勾选每个框，写记忆百分比，私下发布 | **Status** 标签页 |

你可以在任何步骤后停止。每个文件都是 `Claude/docs/` 中的纯文本，所以你可以用任何编辑器读取或编辑它。

## 第 1 步和第 2 步：`/spec`

`/spec` 从一个想法开始：你的想法，或者 Claude 根据类型技能提出的三个想法（在黑客松中还包括主题）。**在提出任何内容之前，它会研究**：第二大脑、工具包已学习的类型教训、留存和竞争对手技能、可行性技能（设备陷阱、关卡设备、MCP 合同）以及已验证的配方。它发现的内容写在规范中的 *Sources consulted* 下；"none found" 是诚实的回答，当该部分为空时，检查会发出警告。

然后它询问最小内容（想法、**多少玩家**、回合长度、主题、剩余天数），要求你确认类型，为三个变体评分（70 个判断分数加 30 个可构建分数），并写出循环：**Action、Rule、Reward、End、Replay**。规范说明什么和为什么，永远不说明如何。质量检查清单 `spec_check.py` 就是它的测试：第一个故事是整个循环，并且有你在玩中就能完成的测试、可衡量的成功标准、风险表、没有未决问题。低于 60 分你仍然可以继续：你强行继续，这会被记录下来。

![Idea tab](images/shot-docs-idea.png)

![Spec tab](images/shot-docs-spec.png)

## 第 3 步：`/game-plan`

只有在获得批准的规范时才会执行（`python spec_check.py --gate`）。它会写出**宪法**（带理由和来源的原则、禁用词、名称和预算，以及 **Self-healing** 区块：工具包可自行修复的小 bug，每个 bug 3 次尝试、每个会话 10 次修复）和**计划**：每个故事的设备（已验证的配方、文档化的技能，或 "explore"：先试试）、Verse 文件、资源（已存在、导入、创建）、只有你能做的手动步骤、两轮进行的构建顺序，第一轮先单独试一个样本，以及减少每个风险的第一个任务。这里的研究同样在前。

![Plan tab](images/shot-docs-plan.png)

## 第 4 步和第 5 步：`/task-list` 和 `/consistency`

`/task-list` 将计划转换为任务，每个任务都有一个你在玩中就能完成的测试、它服务的故事、它等待什么以及什么可以并行运行。前三个任务覆盖高风险。`/consistency` 可随时运行：它不会更改任何文件，会列出不匹配之处（没有任务的故事、没有测试的任务、宪法禁止的词）。与宪法冲突总是 CRITICAL。

![Roadmap tab](images/shot-docs-road.png)

## 第 6 步和第 7 步：`/environment` 和玩测

`/environment` 读取计划，并在不触碰任何内容的情况下告诉你：哪些资源仍需导入或创建，以及什么只有你能做（Beta Access、Python 脚本、MCP 工具集）。地图的风景（计划中的 `## Environment` 表：地面、天空和光、道具、声音、边界）是游戏的一部分：读取之后，它按行构建到地图中，只有在读回后才将每一行标记为 `built`。第一次玩测前会保存一个 Lore 检查点。`/environment --playtest` 根据规范写出 `PLAYTEST.md`：每个故事你期望什么和观察什么，每个成功标准一个框。失败的行会变成回归任务；小 bug 遵循 Self-healing 区块。

## 玩家与岛屿设置

玩家数量在第 1 步询问，并写入规范（`Players:`、`Teams:`）：多人游戏不能稍后固定。`/game-plan` 然后写入一个 **Island settings** 表格（最大玩家数、开始的最小玩家数、队伍、回合、重生、进行中加入）。其中大部分是在 UEFN Island Settings 中手动设置的：`/environment` 会逐条向你读取它们，玩测检查清单包含 1 名玩家和全部玩家的情况。检查会阻止最大玩家数低于规范的计划。

## 每步之后的审查

每一步都由其脚本检查，然后由第二个 agent（`intent-reviewer`、`qa-regression`）带着新鲜眼睛阅读，然后你决定。任何需要决定的事都会作为问题提交给你。如果你更改了规范，计划和任务会列为需要重做。

## 第 8 步和第 9 步：`/audit` 和 `/delivery`

构建完成后，`/audit` 会查找 bug。宪法列表上的小 bug 由工具包修复（每个 bug 3 次尝试、每次审计 10 次，并有一个恢复点）；破坏成功标准或涉及规范的 bug **不会**被单独修复：它会连同建议提交给你。`/delivery` 会写出 `DELIVERY-GATE.md`：Claude 不能做什么（Beta Access、Python 脚本、Island 设置、手动步骤）、私有发布，以及你从 UEFN 读取的内存：`Memory used: NNN MB`（UEFN 43.00 会在每次 cook 时检查它，限制 300 MB）或较旧的百分比。**只有你勾选框。** 达到限制时阻止，达到 85% 时警告。该门槛有第六部分，包括十项普通的无障碍检查（可读文本、不能仅靠颜色、没有快速闪烁、没有仅长按操作、足够时间、宽容的开始等）。`/performance` 先用性能分析器测量开放地图，并写出 `PERFORMANCE.md`。一次良好的玩测之后，游戏交付，循环重新开始：新想法、`/spec`、`/game-plan`、`/task-list`。

## 阅读 Docs 页面

该页面保留其标题和三个进度环（Roadmap、Bug fixing、Release status）。在它们下面：

- **Next action**：现在要做的那件事，按固定顺序（Found、Advice、Then，最后是向你提的问题），并带有 **Copy command** 按钮（粘贴到聊天中）。当 Claude 能构建的一切都已构建，只等你的玩测时，它会显示 "Your turn"。
- **Tabs** 标签页：Idea、Spec、Plan，然后是 Roadmap、Bugs、Status、Documents。一个点表示每个步骤的状态：灰色 = 未开始、琥珀色 = 现在这一步、绿色 = 已完成。已经有任务但没有游戏规范的旧项目看不到前三个标签页。
- **Documents** 每个文件一张卡片；新文件带 NEW 徽章，还不存在的文件显示 "not created yet"。
- 页面跟随文件，并在约五秒内重新绘制。

![Documents tab with the pilot demo card](images/shot-docs-docs.png)
## 试点演示：Chicken Roundup

这个演示展示了一整套工具的实际应用，构建在以 Epic 农场示例为基础的小型游戏之上。它完成了**完整流程**：创意、规格（先询问玩家数量）、包含岛屿设置的计划、任务、环境检查、在 UEFN 中逐任务构建地图、通过 Fab 和岛屿合规扫描进行审计、交付列表以及玩法测试检查清单。它在私人发布和发布之前停止，这两件事属于你。

有两种运行方式，工作完全相同：**`/demo`** 会在每次批准时向你提问，**`/demo --auto`** 不会停下来提问（AI 会代表你批准每一项，并把批准内容写在旁边）。计时器从开始一直运行到一切就绪的时刻；Docs 页面会显示总的较大的时间，以及正在进行的阶段及其各自的较小时间。适合用于计算促销视频的时间。

**不要在你的真实地图上运行它。** 演示需要一个测试项目：

1. 在 UEFN 中新建一个**仅用于测试的空项目**（Fortnite > Create）。
2. 在其 `Content` 文件夹中打开 Claude Code，并在工具要求安装时回答 **map**。
3. 在 Docs 页面的 **Documents** 选项卡中，按 **Copy /demo** 或 **Copy /demo --auto**，然后粘贴到聊天中。仅此而已。

如果项目已经包含你自己的规格、计划或任务，演示就会拒绝运行，且它永远不会覆盖文件。要在同一个测试项目中再次运行，只需再次运行即可：先前演示的文件会被移到 `_to_delete`。它永远不会启动 UEFN，也永远不会删除任何内容。

## 当某事不清楚时

- 规格显示“not ready”：从 `Claude/hooks` 运行 `python spec_check.py` 并阅读 BLOCK 行。
- `/game-plan` 会在此处停止：规格没有批准，或者有一个未决问题。用 `/spec` 修复它。
- 缺少一个选项卡：项目有任务，但没有 `GAME-SPEC.md`；运行 `/spec` 或在测试项目中运行演示。
