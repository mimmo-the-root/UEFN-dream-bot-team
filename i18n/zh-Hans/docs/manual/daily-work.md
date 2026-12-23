<!-- i18n: lang=zh-Hans source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 一个工作日

如何与团队沟通，一个任务从构思到完成是如何推进的，以及玩法测试之后哪些会自动运行。

## 调用 agent

在已在项目 `Content/` 文件夹中打开的会话内，你可以：

- 用自然语言提问：*使用 coder agent 实现复活检查点*；
- 明确指定要回答的 agent：`@\"coder (agent)\" implement the respawn checkpoint`；
- 或者只描述任务，让 Claude 从每个 agent 的描述中选择 agent。

## 开始新游戏：从构思

想先看完整的路径吗？在一个新的空白测试项目中运行 `/demo`（有你参与）或 `/demo --auto`（不提问）（永远不要在你的真实地图中运行）：它会构建一个完成的示例 Chicken Roundup，并对其计时。详情见 *From an idea to a playable game*。

新游戏从一个构思开始，可以是你的，也可以是 Claude 的。你不需要设计文档：几句话就够了。

1. **创建一个新的、空的 UEFN 项目。** 从它的 `Content` 文件夹打开会话。工具包会问这是一个地图还是一个 Fab 产品；回答 **map**，给出你的否（no），并等待设置完成。
2. **把构思给 Claude。** 有两种方式，你可以混合使用。
   - *你有想法。* 用自然语言说出来：玩家做什么、在哪里、为什么有趣。例如：“一场 4 人赛车，穿过坍缩的神庙，最后一个站着的人赢，三分钟一轮”。
   - *你还没有想法。* 索要一些：“给我 5 个 UEFN 游戏想法，两个人能在 4 天内完成”，并加入你在意的点（类型、主题、单人还是团队、移动还是不移动）。Claude 会使用类型技能，以及工具包所知的关于留存率的知识和 UEFN 真正能做什么。不要采纳第一个答案：要求变体、更小的版本，或两种结合。
3. **运行 `/spec`。** 它从你的构思开始（或提出三个），询问最少信息（构思、玩家、轮次时长、主题、剩余天数），并给出你要确认的类型：类型是你的决定，在跳蚤市场（jam）中它是从主题提出的。然后它用概念卡（七个质量标准，再加上 UEFN 能否做到以及是否适合你有的时间）对三个变体从 100 分评分。低于 60 时会说明如何提高分数；你仍可以继续，那是你的决定。
4. **写出循环并批准规格。** 对于胜者，`/spec` 会用五行（行动、规则、奖励、结束、为什么你会再玩一次）写出可玩循环，然后写成 `Claude/docs/GAME-SPEC.md`：一个涵盖整个循环的最初故事、三个到五个可衡量的成功标准、它为你做出的每一个选择（假设）、被裁掉的内容，以及一张技术风险表（API 不能做什么、你必须手动完成的步骤，例如 `@editable` 引用、资源、性能）。`python Claude/hooks/spec_check.py` 是规格的测试列表：它必须回答 *Spec is ready*。你批准一次，规格和分数一起批准。日后一个新机制是一个新故事，对已批准规格的修改会再次询问你。
5. **运行 `/game-plan`。** 只有在已批准的规格下运行。它会写出 `CONSTITUTION.md`（永远不变的规则：名称、预算、禁止什么、工具包可自行修复的哪些小缺陷）和 `PLAN.md`：每个故事一节，包括设备（一个已验证的配方、一个文档化的技能，或先要在测试项目中尝试的事）、真实存在的资源、只有你能做的步骤，以及两个阶段的构建顺序。你批准一次。
6. **运行 `/task-list`。** 它把计划拆分成 `ROADMAP.md` 中的任务，每个任务都有一个你可以在游戏中做的测试、它所属的故事、它等待什么、以及什么可以并行运行。前三个任务会降低风险最大的部分。`/consistency` 是随时对规格、计划和任务的只读检查；与宪法相悖的任务或计划是 CRITICAL 发现，且永远不会被争辩无效。
7. **在构建前运行 `/environment`。** 它读取计划，并在不改变任何内容的情况下告诉你：哪些资源仍需导入或创建、哪些手动步骤是你的、以及什么只有你能做（Beta Access、Python 脚本、MCP 工具集）。安全修复会立即执行；关闭或重新打开 UEFN 会先被询问，并在首次玩法测试前保存一个 Lore 检查点。
8. **构建第一个可玩版本，然后玩法测试。** 向 coder 请求计划的第一个任务，并让检查运行（`/verse-check`）。`/environment --playtest` 会根据规格写出 `PLAYTEST.md`：每个故事你期望什么和观察到什么，每个成功标准一个复选框。失败的行会变成回归任务；小缺陷遵循宪法的 Self-healing 块。然后正常流程接管。

如果你改变主意，在聊天中说明并让 planner 更新 `ROADMAP.md`：计划跟随你，而不是相反。

## 项目中的第一次会话

请求 **project-bootstrap**。如果已有代码，它会在几分钟内写出项目的地图（`SPEC.md`）、按修复顺序列出的缺陷列表（`BUGS.md`）和留存率想法（`RETENTION-NOTES.md`）。如果是空项目，它会向你提问，并把答案写进 `ROADMAP.md` 和 `STATUS.md`。它不会虚构你没有说的内容。只用一次；后续会话使用下面的正常流程。

## 正常流程

1. 在 UEFN 中打开项目，然后在其 `Content/` 文件夹中启动 `claude`。
2. 向 **coder** 询问你需要的内容。
3. 让 **qa-regression** 检查日志，或让它在玩法测试后自行运行。
4. 关闭前，请求 **planner-docs** 更新 `STATUS.md`。
5. 下次时，说 *read the project status*，Claude 就知道你停在哪里。

## 先计划：ROADMAP 和 STATUS

整个团队遵循一个顺序：**请求、任务创建、代码、评审、任务关闭。** 在有任务之前，没有人写代码。

`ROADMAP.md` 中的 `Tasks` 表是唯一的事实来源。

| ID | Feature | Status | Acceptance criteria | Priority |
|---|---|---|---|---|
| T-014 | Double-jump | Done | Player can jump a second time mid-air, once per fall | MVP |
| T-015 | Storm shrink phase 2 | In progress | Storm radius is 50% at the 3-minute mark | MVP |
| T-016 | Leaderboard UI | To do | Top 5 players shown at round end | Later |

只有 **planner-docs** 添加行、编辑行或标记为 **Done**，并且仅在 coder 得到两个 PASS 结论之后。coder 可以在 To do、In progress 和 Blocked 之间移动一行，别的不做。

一个功能请求，逐步进行：

1. 你说 *add a double jump*。目前没有匹配的任务。
2. coder 停止，并要求一行接受标准，而不是猜测。
3. planner 打开任务 T-014。
4. coder 标记它为 In progress，并询问 **intent-gate** 这些标准是否足够具体。如果不，问题会提交给你，而不是提交给 coder 的最佳猜测。
5. coder 编写代码并编译它。
6. **intent-reviewer** 检查结果是否符合标准，然后 **compliance-reviewer** 检查工具包的机械规则。两者都可以把工作退回。
7. planner 将任务标记为 Done 并更新 `STATUS.md`。发布前，**release-gate** 检查每个 MVP 任务是否都是 Done。

> **Note** `growth-manager`、`second-brain-librarian` 以及存放在 `BUGS.md` 中的小修复不需要任务。`~/.claude/CLAUDE.md` 中的规则 13 划定了确切的界线。

## 基本规则

一些规则存在于 `~/.claude/CLAUDE.md` 中，适用于每个项目，无需在每个项目中重复：

- **命名：** 新内容放在 `custom_*` 文件夹中，Outliner 文件夹以地图区域命名，设备命名为 `<DeviceType>_<Function>`。
- **一个记录器：** 单一 `DebugLoggingEnabled` 模式。当日志不够时，第一个动作是添加日志，而不是猜测。
- **总是多人：** coder 和 QA agent 关于权限和多个玩家进行推理，而不仅仅是 solo 预览。
- **性能：** bootstrap 标记每次 tick 的工作、无界循环和已废弃的 API 调用；QA 在玩法测试中标记帧率下降。
- **状态机** 用于基于阶段的逻辑。
- 每个 Verse 文件中的**表头注释**都要有最新的英文描述、真实日期和版本。它不保存变更历史：每次变更都写成一行，记录在 `Claude/logs/verse-changes.jsonl` 中（改了什么、为什么、结果），紧挨着 `verse-errors.jsonl`。在更新后的第一次会话中，工具包会将任何旧历史行移出现有表头，放入 `Claude/docs/archive/`；代码永远不会被触碰。
- 每个自定义 Verse 设备都有一个 **DemoDisplay stand**，其设备放在上面。位置对游戏玩法重要的设备保持原位。
- **一个不能删除的文件会被停放，而不是强行删除：** 当一个文件必须被移除（更新时被替换、已过时、测试残留）且团队不允许删除它时，它会移到项目根目录的 `_to_delete` 文件夹中，在一个带日期的子文件夹里，并告诉你。你确认后就清空该文件夹。工具包更新时也同样。
- **支持设备放在游戏区域之外，** 放在它们的支架上分组，以便玩家永远看不到也无法接触到它们。
## 每次玩测之后

Claude Code 有挂钩：事件发生时运行的命令。该工具包使用一个在玩测结束后触发的挂钩。MCP 服务器只暴露一个通用工具，所以该挂钩不能根据名称区分停止与其他任何调用。一个小脚本读取调用内容，并且仅当它确实是游戏停止时才采取行动。然后，它自己会：

1. **qa-regression** 读取日志，并将任何问题添加到 `BUGS.md` 的“Newly reported”下；
2. **planner-docs** 更新 `STATUS.md` 并对新 bug 进行排序；
3. 所有内容也会写入 `Claude/logs/`。

任何其他 MCP 调用都会立即退出，且不消耗任何成本。

> **提示** 每个项目一次，运行一次玩测，并检查是否只有在你**停止**时，`Claude/logs/` 才会出现日志。头几周，偶尔阅读 `BUGS.md` 和日志，以便你更正错误的报告。

## 长时间会话与交接

长时间会话会变慢并变得昂贵，因为对话会填满。三个习惯能让它保持健康：

- **`/handoff`** 写一段简短的说明，`Claude/docs/HANDOFF.md`（目标、已完成并验证的内容、触碰的文件、失败的内容、下一步）。然后运行 `/clear`（或通过 `/model` 切换模型）并以“读取 Claude/docs/HANDOFF.md 并继续”开始新会话。新会话读取一页，而不是整个旧对话。
- **`/compact` 并附带说明**，例如 `/compact keep the plan, the failing builds and the files we changed; drop the exploration`。没有说明时，摘要会保留它猜测重要的内容。
- **`/rewind`**（或按两次 Esc）回到更早的点，在代码、对话或两者中。它只撤销 Claude 用其自身文件工具所做的编辑：通过 shell 命令、由辅助 agent 或由你在 Claude Code 之外所做的更改不会被撤销。你项目的恢复点（`/restore-point`）和 Git 覆盖这些内容。

如果你让 UEFN 打开的会话在一夜里运行，Claude Code 可以等到“overloaded”错误过去，而不是停止。设置 `CLAUDE_CODE_RETRY_WATCHDOG=1`（需要较新的 Claude Code，2.1.186 或更高），并且为了限制等待时间，设置 `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000`（30 分钟；2.1.295 或更高）。电脑和 UEFN 必须保持唤醒并打开，关于花费上限的错误仍然会停止运行。

## 风险较大的变更：完成测试在代码之前

对于可能弄坏东西的变更，在代码之前请求“完成”测试：它们写在 `tests/acceptance/` 中，运行一次并显示为失败，只有在那时工作才开始。工作者之后不能编辑它们（禁止规则），所以它不能通过改变“通过”的含义让变更通过。错误的测试由 planner 修改，而不是由做工作的人修改。

要通过真正运行该工具包来检查结果，请使用 `verify` 技能：一个全新的克隆、在一个临时文件夹中的安装、已启动的控制台、加载的每个页面以及两个必须失败的用例。

## 只有当其文件位于 `relay/done` 时，包才算完成

使用免费模型的工作者可能会忘记他们做了什么。该工具包为每个工作者提供相同的四行：在夜间日志顶部写包、目标和剩余步骤；依次勾选提交、写入 `relay/outbox`、移到 `relay/done`、路线图行 Done；在停止前写 `STOPPED AT <step>`；在开始时先读取最后 20 行夜间日志和 `relay/running`。看门狗对此提供支持：一个已经有结果并有提交的运行中的包会被关闭，而不是重新启动；有结果但没有提交的包会被保留并记录，直到你或 Cod 查看。

## 构建之前查阅一个机制

在 coder 编写一个机制之前，`/mechanic find WORDS` 和 `/mechanic show ID` 会打印它的卡片：它需要什么、通常的参数范围、边界情况、人们遇到的 bug、平衡和无障碍说明，以及关于 UEFN 如何实现它的那句话（设备、Verse，或没有直接方式；每行都说明是否在编辑器中检查过）。`/mechanic check ID ID ...` 接收你选择的集合，并列出你遗漏的内容（需要另一个机制的机制）、冲突、你为多个机制构建一次的系统、粗略成本以及要构建的第一个分片。目录包含来自开放数据集（公有领域）的 223 个机制，以及随着设备被检查而增长的 UEFN 列。

## 当 Epic 发布新的 UEFN 时

大约每 15 天。技能 `uefn-version-upgrade` 是常规操作：更新前保存 Verse 摘要，更新后对它们进行差异比较（`digest_diff.py`），阅读工具自行学习的内容（Knowledge、*Editor tools*：新增、重命名、改写和移除的工具，也包括静默更新），只从发布说明中保留与工具包相关的内容，并为每次发布写一个简短文件。较旧版本上制作的项目首先构建，并读取第一个错误，而不是最后一个错误。

## 无需询问即可运行的命令

新项目在 `.claude/settings.json` 中带有一份简短的预批准命令列表：工具包的只读检查（`verse_check`、`verse_map`、`text_scan`、`agent_cost`，以及带有 `--check` 或 `--diff` 的 `ui_kit_check`，使用 `py -3`、`python` 或 `python3` 运行）以及只读 Git 命令 `git status`、`git diff` 和 `git log`。所有写入、删除或发布的内容仍会询问你。1.105.0 之前制作的项目保留其自己的设置而不作修改：要获得相同的便利，请将 `allow` 列表从工具包的 `project-template/.claude/settings.json` 复制到你的项目文件中，或通过 `/permissions` 逐个添加规则。

## 同时处理多个项目

每个项目的 `STATUS.md` 格式相同，因此一个简短的脚本可以扫描所有项目文件夹，并构建一个包含最后更新、下一步和未解决问题的表。该工具包不附带它，因为它取决于你如何布局磁盘。
