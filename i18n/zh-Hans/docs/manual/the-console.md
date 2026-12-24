<!-- i18n: lang=zh-Hans source=docs/manual/the-console.md reviewed=no srcsha=c14787c90493 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 主控台

一个本地网页，展示你的团队在做什么、套件学到了什么、以及发生了什么变化。

主控台运行在你自己的电脑上。当你在项目中打开会话时，它会自行启动，地址为 `http://127.0.0.1:8765/`。其中的内容不会被发送到任何地方。顶部的菜单包括 Console、Stats、Roadmap、Flow、Knowledge、What's new、Score and Models，然后是 Problems 和 Settings。一个 Fab 产品还会有 Checklist。

> **提示** 请以该网页地址打开它，而不是从本地磁盘以文件的形式打开，并在套件更新后重新加载页面。

## Console

实时视图，像一个小型太阳系一样绘制。首席幕僚，也就是你的主要 Claude 会话，是太阳。六颗**行星**围绕它运行，每个组一颗：BUILD（coder）、CONTROL（intent-reviewer）、RELEASE（release-gate）、MEMORY（the Obsidian Vault）、UEFN MCP（the MCP server）和 UEFN AREAS（每个拥有编辑器工具一个区域的十个代理，参见 [Your team](ch:your-team)）。其他代理是各自行星的**月亮**：它们沿相反方向、更慢地围绕行星运行。代理在工作时会亮起，交接时有脉冲在它们之间传播。你是太阳附近那张小红卡片。每次编辑器调用都会让 MCP 服务器脉冲起来，无论调用来自会话还是经过实验包装器的脚本；这个脉冲带有调用者名称：首席幕僚、`cod` 或某个区域代理，工作中的代理、它的行星和太阳之间的连线也会在其工作时移动。等待你的代理有一个黄色徽章。

- **Session running for** 和 **tokens this session** 放在顶部一行紧凑的行中，这样整个系统无需滚动即可保持可见。token 数量是近似值，来自会话记录的汇总；其详情（in、out、cache）显示在总数旁边。当模型提供商不发送缓存计数时，缓存详情会显示 "not reported by this provider"，而不是显示一个误导性的零。
- **Summary line**（1.114）：菜单下方一行说明工作进展（已完成的任务、Claude 正在构建什么、已构建但等待你的游玩测试的内容、未关闭的 bug），并且当只有你能继续推进时，显示琥珀色的句子 "Your turn: play one round and tell Claude what you saw"。它从项目的路线图和 bug 列表读取，绝不会手动输入。
- **Look and screen size.** 默认外观是深靛蓝配紫色强调色；Aura 立方体仍提供另外五种颜色。每个页面都能适配手机（390px）和平板（820px）：页头会换行，标签栏在其内部滚动，表格在各自的框内滚动。
- **The kit's numbers**（1.114）：在 token 旁边的卡片中，有 **AI agents**、**skills**、**genre lessons** 和 **recipes proven on an earlier UEFN** 的徽章，并在它们下方显示代理的状态（idle、working、broken、waiting）。卡片下方是一条徽章条，显示 **UEFN MCP tools mapped** 以及套件的公共徽章（licence、release、downloads、stars、UEFN、Verse、Claude Code、Fortnite maps）。这些数字从套件读取，而不是由手动输入：如果条目缺失，请在重启主控台服务器后重新加载页面。带大脑图标的徽章会显示 [second brain](ch:the-second-brain)：`off` 时为灰色，或显示其 wiki 页面数量，琥珀色并显示仍有多少原始来源等待被摄入。
- **The five-stage rail** 遵循当前任务，从 intent-gate 到 planner-docs。
- 右侧的 **activity log** 列出每个代理开始和完成的事情。
- 围绕整个系统的一圈彩色弧线，每个组一条，长度等于该组使用的 token 数（最近 30 天）。弧线上的数字就是这些 token。
- 每张卡片上的一个小灯：空闲时为灰色，工作时为绿色，等待辅助时为黄色，运行时间异常久时为红色。

卡片下方，**Tokens per agent (last 30 days)** 打开一个表格，列出每个代理运行了多少次、使用了多少 token（input、output、cache read、cache write、total）以及使用的是哪个模型。它从 Claude Code 为每个辅助工具保留的记录中读取，因此只显示这台计算机上已存在的内容：如果没有找到任何内容，它会显示 "not available"，而不是零。它统计 token，不统计金钱，因为价格会变化，并且会排除你的主要会话，上方的框已经显示了它。首次打开可能需要几秒钟，因为会读取较旧的运行。

地图下方有一排六个圆形开关。每个开关显示或隐藏一件事，选择会保存在这个浏览器中：

- **Token**：系统周围的彩色弧线。
- **Queue**：当某个组的某些代理正在等待辅助时，在该组上显示一个红色 `⏳ n` 标签。
- **Chain**：正在工作的代理连线上的数字 1、2、3，按它们开始的顺序排列。
- **Detail**：点击任何卡片，查看它正在做什么、本会话运行了多少次以及它的 token，在地图下方的一张卡片中显示。
- **Pins**：在那张卡片中按 Pin，代理会保留在地图下方一排小卡片中。
- **Needs you**：当代理正在等待你的批准时，在地图下方显示一条红线。

所有动画的长篇说明已折叠在 **How to read this page** 之下。

**Why it is there.** 为了在不阅读日志的情况下回答一个问题：我的团队是否在工作、在做什么、以及是否有东西卡住了？环显示谁在忙，rail 显示任务进行到哪一步，红灯警告运行时间异常久的代理。

![任务运行期间的 Console 页面（演示数据）](images/shot-console.png)

**Your turn** 框列出只有你才能执行的步骤。

- **Queue depth**（1.124.60）：Cod 和 OpenCode 两张卡片各自显示有多少命令等待、多少正在运行、多少准备开始以及今天多少完成。当命令等待但没有运行时，卡片还会说明从何时起等待，从而让卡住的队列一目了然。
- **Backlog in the summary line**（1.124.60）：当摘要统计整个计划时，已完成且位于 Backlog 中的任务会被计为 `+N in Backlog`，而不会从总数中丢失。

## Stats

来自 Epic 关于你的岛屿的公共数据的真实数字：游玩次数、唯一玩家、游玩分钟数、人均游玩分钟数、收藏、推荐、峰值玩家，以及第 1 天和第 7 天的留存率，统计最近 7 天。每个图块都有一个小徽章，显示与前一天相比的变化（`+26.3%`，向上为绿色，向下为红色）。点击一个图块查看其图表：每天一根粗的渐变条，最好的天颜色更浅。没有 Epic 数据的一天是一个圆点，绝不会是虚构的条。

Epic 通常在地图发布并有访客后才显示数字，因此新地图会显示一条消息，而不是空的图块。该页面需要项目中已保存岛屿代码。

**Why it is there.** Epic 的数字告诉你人们是否来、是否停留以及是否回来。第 1 天和第 7 天的留存率是要关注的：它们显示最初的几分钟是否有效，以及这张地图是否值得回来。分析教练在提出更改时也使用这些数字。

![Stats 页面（演示数据）](images/shot-stats.png)
## 路线图

项目自己的文档，从 `Claude/docs/` 读取：游戏想法、规格与计划、路线图、缺陷、状态和发布准备情况。这只是一个只读视图，展示 agent 持续更新的内容。游戏完整路径见 *From an idea to a playable game* 一章。

**你会看到什么**

- 顶部三个进度条：**Roadmap progress**、**Bug fixing progress** 和 **Release status**。
- **Next action**（1.114）：卡片有固定顺序：**Found**（我们目前的位置）、**Advice**（Claude 做什么）、**Then**，以及最后在一个琥珀色框中是 **Question for you**。它有一个 **Copy text** 按钮：什么都不会自动运行，你把文本粘贴到 Claude Code 中，每个更改仍等待你的批准。一个已经构建好、只等你玩测验的任务显示为 "Your turn"，永远不会显示为 "Claude is building"。项目名称会显示在它旁边，以及在连接行中（对于 UEFN 项目，是 `Content` 上方文件夹的名称）。
- **The loop bar**（1.117）：在 Release to Play 和确认等步骤下方，一个条会显示正在进行的发布中的任务（例如 `P1-R1: 6/11 tasks`）。这些步骤会为每一次发布重复，因此它们有自己的颜色。当你在 *Play and confirm* 中确认发布时，该条会移动到 `ROADMAP.md` 的 Release 列的下一个发布；*Later* 是待办清单，不计入。同一步骤还显示已完成任务的计数。
- **Running means In progress**（1.124.117）：一旦 worker 接管一个包，它所覆盖的每个任务都会显示 **In progress**；如果包被归还，每个任务会恢复其之前的状态。
- **A switch per task, a whole release or section, and Fix all**（1.124.116）：每个发布，以及 Tasks、Bugs、Audit 和 Performance 部分，都有 **Put in pipeline** 和 **Take out**。它们像开关一样工作，每项任务一次，列出将要排队和跳过的内容（已完成、等待你、已经排队、运行中）。**Fix all** 还会将它激活的任务移动到 `ROADMAP.md` 中的活动发布（进行中任务的最低发布），并在 `Claude/backup` 保留文件副本。每个未关闭的任务行都有一个开关，*in the pipeline* 或 *off*。On asks first，然后只排队该任务：它的等待包会被移回队列，或者根据固定文本生成一条命令。Off 只在任务尚未开始时将该任务移出：包回到等待，planner 例行程序保留它，或者由开关生成的命令被停放在 `Claude/relay/withdrawn`。运行中的任务，或与其他任务共享的命令中排队的任务，其开关会锁定并显示原因。banner 和状态列显示 **Scheduled**、**In progress**，然后是 **Done**。Audit 标签会为每个发现显示承载它的任务和发布（`ROADMAP.md` 的 Source 列：`AUDIT #4`）。如果没有 Claude Code session 正在轮询 mailbox，banner 会显示 **Nobody is listening**；自 1.121.6 起，新 session 会自行启动 `/relay`（用空文件 `Claude/relay/NO-AUTOSTART` 关闭它）。
- **The Pipeline column**（1.124.119）：在任务表中，开关位于紧接 ID 之后的独立列中。它旁边的词是真实状态：**running**（worker 现在正在处理该任务）、**blocked**、**no worker**（其包已被占用，但没有 active worker 在它上面）、**shared command**、**in pipeline**（已排队）或 **off**。
- **The Roadmap tab**（1.122）：进行中或已排队的发布放置在每行最多四个的网格中，已完成的每个发布在其下方是一条细线：没有水平滚动条。每项工作都是一个带有 *Kind*（feature、bug、audit、perf）和 *Source*（`B-033`、`AUDIT #7`、`PERF #2`）的任务。
- **Audit and Performance tabs**（1.117）：在第二行标签中（Roadmap、Tasks、Bugs、Audit、Performance、Documents），*Audit* 显示最近的一次审计（按严重程度分类的缺陷、已验证和未验证的内容），*Performance* 显示 `PERFORMANCE.md`（与预算比较的指标、以 MB 为单位的内存、最差的区域）。第二行与顶部菜单外观相同。
- **The workflow as arrows**（1.114）：Idea、Spec、Genre、Plan、Release、Environment、Build、Your turn、Learn、Audit、Delivery、Play and confirm。进行中步骤的箭头会亮起并脉冲；已完成的步骤会完全变绿；未开始的步骤是灰色的。当一个步骤完成时，页面会自动打开下一个，所以当 Claude Code 工作时你无需点击：Build 会显示每一行任务在变化时亮起来，Environment 会显示每个风景行。一个只依赖你才能完成的阻塞任务会让 Build 箭头变红，并且流程在那里停止，直到你操作。Roadmap、Tasks、Bugs、Audit、Performance 和 Documents 是下方的小标签。每个步骤即使在还没有任何数据时也会显示其页面（灰掉，并带有填充它的命令），所以你可以看到接下来会发生什么。
- **Your turn and Play and confirm**（1.115）：两个只有你操作的步骤。"Your turn" 步骤列出构建等待的内容（工具无法填写的设备字段、一个选择），每个都有一个 **Done** 按钮；agent 会等待，全部完成后自行继续。最后一步列出玩家做的主要事情（来自游戏循环）；你进行游戏，只有在你看到它工作时才按 **Gameplay works: confirm**。构建期间 agent 自己检查的内容显示在 Build 面板中，不会再向你询问。
- **Ideas**（Idea 步骤）：每个想法一个标签，最多 5 个，每个都有其分数、结论、弱点和分数历史，以及一个 **Compare** 标签。通过 `/spec --improve N` 你可以重新改进一个想法以提高分数；`/spec --new-idea` 会添加另一个。如果你有自己的材料（笔记、写了一半的规格），把它交给 `/spec`：它是起点；没有任何材料时，Claude Code 会提出三个想法并与你合作。
- **A new map** 故意显示其他内容：三个顶部卡片变成旅程（0 步/8 步）、bugs 为 0、发布尚未开始，下一步行动卡只提供两种进入方式：你自己的游戏（`/spec`）或示例（`/demo`、`/demo --auto`），每个都带有一个复制按钮。
- **The demo clock** 是一个紧接在下一步行动旁边的框，除非你按下 **Hide next action and demo**，否则可见：以瓷块显示小时、分钟和秒，在 00:00:00 直到演示开始。运行期间它显示运行阶段；完成后它会说 "Last demo finished in ..." 并带有日期，因此旧的运行不会被误认为当前的运行。
- **The same header on every page**：岛屿条（地图尚未发布时附有注记），然后是页面的详细信息。session、token 和项目卡片只保留在 Console 页面上，因此其他页面仍有数据空间。条下方有一行显示该页面有用的命令，每个页面的底部都链接到 **All commands**，即 kit 的每个命令列表（`/commands` 章节，从命令文件编写，所以总是真实的）。
- **Pilot demo**（步骤上方的演示框）：`/demo`（与你一起）和 `/demo --auto`（独立）旁边的 **Copy text**。它们将完整的 Chicken Roundup 示例运行到测试项目；**Demo timer** 在顶部显示总时间，下面较小处显示运行阶段及其自身时间；当一切就绪时停止。
- **Files parked for cleaning**（What's new 和 Models 页面）：kit 永远不会删除你的文件；被替换或旧文件会等待在项目中的 `_to_delete` 文件夹中。**Open the folder to inspect** 会在文件管理器中显示它；**Delete everything** 或 **Delete this one**（一次一个停放文件夹，第二次点击确认）会在你决定时清理它。旧项目会在 `/kit-update` 时自动迁移：旧的演示副本文件夹会被移到那里。
- **Roadmap, open tasks by release**：仍然要做的事，按它所属的发布分组。
- **Open bugs, sorted by severity**：最严重的在前，并带有状态。
- **Recent status**：来自 `STATUS.md` 的优先级和等待你的行动。
- **Documentation**：每个文档一张卡片（`GAME-SPEC`、`CONSTITUTION`、`PLAN`、`STATUS`、`ROADMAP`、`SPEC`、`BUGS`、`RETENTION-NOTES`、`RELEASE-READINESS`；前三个带 NEW 徽章）。点击一个阅读它，渲染或作为原始文本。尚不存在的文档会显示 "not created yet"，而不是在打开时失败。
- **Live, who is working now**：此时 active 的 agent。

页面会遵循文件：当 agent 保存文档时，页面在约五秒内重新绘制，因此你可以保持标签页打开。

**为什么存在。** 这样你可以在不打开文件的情况下看到项目所处的状态，并检查 agent 写了什么。`planner-docs` 是唯一编辑路线图和状态的；你阅读，并批准需要你决定的内容。

![The Roadmap page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Roadmap page, Idea tab](images/shot-docs-idea.png)
## Flow

一张实时地图，用六列展示工具包的工作方式：Actors、Control、Hooks and guards、Orchestration、Router and skills，以及 MCP、UEFN 和 kit。

**你会看到什么**

- 顶部的数字：活跃轨道、relay、roadmap、已完成的 agent 和任务。
- 一个时间轴（15 min、1 h、6 h、24 h、**Live**），用于回放过去。
- 右侧是 Parallel tracks、Flows（选择一个，它的路径会高亮）和 Steps。
- 下方的标签页列出 agent、skills、hooks、MCP、providers、commands 和第二大脑。

**它为什么存在。** 为了看到一个任务在哪里、它正在做什么以及为什么等待。

![Flow 页面（演示数据）](images/shot-flow.png)

**当前正在运行什么。** 每个 worker 持有的每个包都有一行：谁持有它、任务、sub-agent（从它开始时起）、模型，以及它正在工作、等待模型、因免费模型繁忙而暂停、被阻塞或已停止，并附上原因。框上的红色三角形表明那里发生了什么失败：流水线守护进程卡住、步骤失败、roadmap 被锁定或租约已用尽。仅仅等待的 worker 不会点亮地图。

## Knowledge

**Knowledge** 展示工具包学到了什么，以及什么等待你。在顶部，有四张卡片（等待你做的事、教训、配方、工具包从中学习的项目），每张都有一个环，以及一个带一个按钮的 **LEARN** 块：*Learn from this map* 或 *Learn from this product*。在它们下面，标签页：

- **To approve**：来自你工作的教训、从社区返回的 lesson packs 和 recipes，以及 Fab 产品的教训。一个列表，每页五项，有 *Approve all*。你批准的内容会离开列表。
- **To share**：所有可以离开你电脑的内容（教训、recipes、UEFN MCP proof）在一个列表中，带有其状态（collected、ready、shared、private）和一个 **Keep private** 按钮。在维护者的电脑上，ready 的项目会随下一次发布发出；Community 标签页有一个 *View* 开关（Maintainer / Contributor），用于查看用户看到的内容。
- **Lessons**、**Recipes**、**Skills**：工具包所知道的一切，带有筛选器和搜索。
- **Maps & products**：工具包从中学习的每个项目，带有一个表示学习了多少的条。
- **This map**（或 Fab 产品中的 **This product**）：题材和类型、学习的步骤、项目你所在项目的蓝图和 recipes。
- **Editor tools**（43.00 之前：UEFN MCP）：同一五种状态下的整个工具集，适用于 tools 和 recipes：**proven on this UEFN**（在真实工作中确切的调用成功了，在当前打开的 UEFN 构建上）、**proven on an earlier UEFN, replay here**（它之前成功过，在 43.00 或更早上，或者构建未被记录（行早于 1.124.76）：在此构建上相同形式的调用成功之前，不算已在此证明）、**answered**（工具回复过一次）、**not tried** 和 **to replay**（一次失败的调用，或 Epic 更改了工具、重命名了参数或移除了某物）。*By area* 行默认关闭（它显示有多少个区域、多少个区域有已证明的工具以及三个最大的）；打开它，会显示一个条，每区域四种颜色，两列。该页面会记住你是否留下它打开，长区域名会用显示完整名称的工具提示缩短。旁边，*Autodiscovery* 显示由自己发现的内容（新的、重命名的、改写的、移除的工具；首次出现日期；Epic 的 skills）和一个紧凑的 *Not in the kit yet* 列表。在 recipes 行下，*Checked against the editor tools* 说明有多少 recipes 未变更、已重命名（新名称）、参数已更改、其工具已消失或有歧义，以及有多少使用服务器标记为 write 或 execute 的工具。*Validation* 行将每个工具计为 **ok**（它回复了）、**failed**（一次给出错误的调用，红色，仅在有错误时显示）或 **not tried**（还没有人调用过，灰色）：从未调用的工具不会被计为失败。数字遵循实验室：其分类账中的每个已回答调用都会将一个工具移至 *answered*。它会自动填充，参见 [The MCP engine](ch:mcp-engine)。
- **Community**：用于分享的开关，在 [Community](ch:community) 中介绍。

在 Fab 产品中，控制台还有一个 **Checklist** 标签页（参见 [A Fab product project](ch:fab-product-project)）。

标签页带有带真实数字的小计数器，在零时隐藏：**Knowledge** 显示等待你确认的教训或包更新（加上一个要确认的类型），**Roadmap** 显示等待你的任务（你的 playtest 或你的决定）。当前标签页是一个带柔和渐变的填充胶囊。更多内容参见 [Skills and lessons](ch:skills-and-lessons)。

**它为什么存在。** 工具包从你的地图中学习，你决定它保留什么。这个页面是你批准或拒绝一条教训、查看工具包真正使用多少 UEFN 工具集、并决定是否与社区共享任何内容的地方。

![Knowledge 页面（演示数据）](images/shot-skills.png)

## What's new

上一次发布用通俗的话说、改进的 skills、顶级贡献者、感谢，以及一个在 GitHub 上提交问题的链接。在数字下方，一个小卡片要求你在仓库点赞，并在 X 上关注获取更新。它还显示你自己的部分：分享是否开启、你分享了多少条教训，以及你的地图是否已发布。

**它为什么存在。** 更新后，为了知道什么变了以及是否与你有关，并看到社区在其中的部分。

![What's new 页面（演示数据）](images/shot-news.png)

## Models

Free 路由开启或关闭、Cod 如何工作（Free、Paid (plan)、Mixed (plan then free)、Safe）、你的 provider 密钥配合 **Test keys**、Keeper、最后 72 小时中使用的模型以及最后的错误。它需要运行免费路由器：参见 [Free models and 24/7](ch:free-models)。

**它为什么存在。** 这样你就可以选择一个会话的成本，并看到哪些免费模型真正回答了。

![Models 页面（演示数据）](images/shot-models.png)

## Score

项目与其自身计划相比的进度，按发布逐次发布。一个图表显示计划、已构建的内容和已证明的内容，并包含按当前速度预测的预报。下面，每条标准都有一个交通信号灯（红色立即行动、黄色观察、绿色正常）和一个说明从哪里先工作的数字。主要标准是竞赛或类型（70 分）的质量标准；附加标准是我们自己的（可行性、范围、留存、发布准备、文档；30 分）；奖励轨道会显示但不计分。

没有什么是手动输入的。该页面读取 ROADMAP、BUGS 以及项目的发布准备度判定，所以关闭文档中的任务或错误会自行移动分数。页面无法关联到标准的任务会被列出，团队对它们进行分类。新标准在 Knowledge 页面上提出并需要你的批准。

**Readiness**（1.114）：在四个瓷砖下，一个诚实的 100 分制数字。只有已证明的工作计算（未解决的错误会降低它）；由单个任务提供的标准计算一半，因为小样本证明很少；在该词之后没有书面证明的标记为 Done 的任务计算一半，页面会命名它。**Scope** 标准比较工作开始时的计划与任务数量：在计划仍在编写过程中，它不被视为范围蔓延。

**它为什么存在。** 为了在一眼中看出一个高级项目中缺什么，并将一次发布与上一次比较。

![Score 页面（演示数据）](images/shot-score.png)

## 每个页面的页头

Logo、标题和版本、菜单，然后是标题下的一行：**Aura**（六个小方块，改变强调色）、**Drift**（颜色从一个到下一个自动淡化）和 **Motion**（始终显示移动，即使你的系统的动画效果关闭）。然后是 **♪ Music** 和一个小音量滑块：工作时播放背景音乐（参见下文）。在菜单下，岛屿条：项目、岛屿代码（`0000-0000-0000`，直到地图发布，因此条不会移动）和类型 chip。

## 背景音乐

页头中的 **♪ Music** 依次播放你项目中 `Claude/music` 的音频文件，循环播放（mp3、m4a、mp4、ogg、wav；按字母顺序，所以以 `01 `、`02 `... 开头的名称来选择）。它旁边的滑块设置音量。开关、音量、曲目和位置由你的浏览器保留，因此另一个控制台页面会继续音乐；在页面切换后，浏览器可能需要一次点击：按钮然后显示 **Resume**。工具包发布了一首曲目 `Nocturnal Focus.mp3`，只一次：删除它或添加自己的，工具包更新不会再触及该文件夹。说明也在 `Claude/music/README.md` 中。
## 页面如何展示与运动（1.114）

每个页面都由相同的部分构建，因此你学会一个页面，就能知道它们所有。

- **颜色表示状态**：绿色表示完成并已验证，琥珀色表示轮到你，红色表示被阻塞，青色表示正在运行，灰色表示尚未开始。点的形状或文字总会与颜色一起出现。
- **运动表明生命，且几乎不耗费**：正在运行的内容周围有一圈环，等待的内容缓缓呼吸，进行中的步骤上有光移动。没有运行时，任何内容都不运动。如果你的系统要求减少动画，所有动画都会停止。
- **数字对齐**，出现在表格和计数器中，文本行保持足够短以便阅读。
- **面板有呼吸感**，各自节奏不同（3 到 6 秒），页面关注的那张卡会稍微强一些。每隔几秒，一道薄光会横跨页面顶部，“live” 点会脉动，变化的数字会发出轻微的提示。
- **像素波**：当面板内的真实数据变化时，一短波小的半透明立方体会穿过它，快或慢，方向随机。每个面板最多每 8 秒一次。要关闭它，在页面的浏览器控制台中运行 `localStorage.setItem("kit-pixel-wave","off")`。
- **Aura**：标题下方的六个小立方体（Cyan、Blue、Violet、Magenta、Teal、Ice）会改变辉光、像素波和标题的强调色。状态颜色（绿色、琥珀色、红色）永远不会被主题化。立方体依次脉动，每个有自己的速度。你的选择会保存在这个浏览器中。
- **Aura Auto**：立方体旁边的 `Drift` 按钮会让 aura 自己漂移，渐变从一种颜色淡到下一种颜色（3 到 8 秒），然后休息一个不规则的时间（一两秒，或最多 15 秒）。点击立方体可以重新掌控。
- **条和环**：进度条会平滑过渡到新宽度（第一次时从零增长），光沿完整的条运行，环以柔和的曲线填充，百分比递增。
- **Motion**：Drift 旁边的按钮。Off 跟随你的系统；on（点亮）始终显示运动，即使 Windows 的“动画效果”关闭。
- **Hover**：鼠标经过时，每个框会轻微上移并开始自己的动画：一波立方体，条从零重新增长，环重新填充，百分比递增。它在每个页面上都表现相同，包括 Skills。
- **Reduced motion**：如果 Windows 的“动画效果”关闭，页面会停止所有运动的东西（顶部的光、提示、hover 时的上移）；呼吸和点会保留，因为它们只改变亮度。
- **选中的选项卡有下划线**，不是侧边的彩色条。
- **键盘**：每个按钮和字段在你用 Tab 键到达时都会显示清晰的轮廓。

规则和原因在 [the console design](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md)，每个页面的用途在 [the console product notes](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md)。如果你添加或更改页面，请运行 `python Claude/hooks/ui_lint.py`：它必须打印 `ui_lint: ok`。

**更新横幅。** 当你的计算机保存的版本比你所在的项目更新时，控制台会提示。运行 `/kit-update`，打开新会话，然后重新加载页面。

## 你的语言中的页面文本

标记为翻译的页面文本会遵循设置页面的控制台语言。英文页面按原样提供，没有翻译的文本保持英文。文本的标记方式在工具包的 `i18n/README.md` 中。审查屏幕是第一个页面：它的完整文本（包括脚本显示的文本）都来自语言文件。检查 `python tools/i18n_lint.py` 会列出控制台页面中仍以英文书写且没有标记的文本；它只警告。

## 自动管道的开/关开关

开关位于路线图页面上，紧挨工作流箭头。

一个开关打开或关闭自动管道。其位置显示实际正在运行的内容：**on**、**off**，或当前周期完成期间的 **stopping**（再次点击它可以取消停止）。关闭它时会要求你确认。

它旁边的 **Lock** 开关有意保留管道的锁，因此不会启动新的流水线（正在运行的流水线继续运行）。关闭它会移除手动设置或已消失的进程留下的锁。对于超过 30 分钟仍未完成一个周期的进程，它会先询问，并且不会杀死该进程。下方的行显示谁持有锁、锁的年龄以及控制台正在读取的项目文件夹。

打开它时，会根据所用的 Python 和真实的实验室文件夹本身构建守护程序命令（`python tools/pipeline_guardian.py supervise --lab <lab>`）。手写的 `plan/START-KIT-GUARDIAN-LOOP.cmd` 会被忽略。如果 8 秒内没有出现守护程序，按钮会显示原因（最后一条守护程序日志行）而不是保持红色。`/kit-doctor` 会列出指向缺失文件夹的旧启动文件。

如果想在不打开控制台的情况下运行流水线，请双击 `Claude/start-pipeline.cmd`（Windows）。它会在后台启动流水线和免费模型路由器：没有控制台页面，没有浏览器，也不启动 UEFN。启动两次时，每个项目仍只保留一条流水线。如果 **Lock** 开关处于开启状态，它不会启动流水线，并会说明如何解锁。

## 工具包会自我清理

离开数天或数周后，旧遗留物不得阻塞管道。每次工具包启动时，以及管道运行时每天一次，工具包都会整理项目：

- 过期的租约，以及任务已经是 Done 或 Out of scope 的包，会被移开；
- 所有者已消失的锁会被移除（你手动设置的锁不会）；
- 一个等待你已经发布的版本的单个工作者刹车（`relay/STOP-cod`）会被移开；
- 停留在 **In progress** 且没有人正在处理的任务会回到 **To do**；
- 指向已完成任务的 `after:` 视为已满足。

你的任何内容都不会被删除。移动的文件会在 `Claude/relay/archive/self-clean/` 中保留 30 天（设置 `pipeline.archive_retention_days`，0 意味着永远保留），之后只删除整理程序放入那里的文件。Problems 页面会显示上次整理程序做了什么。`Claude/logs/self-clean.log` 会记录发生了什么。你的 `STOP` 文件永远不会被触碰。要查看它会做什么而不改变任何内容：`python tools/cleanup.py --self-clean --lab <lab>`。

日志每天轮换一次，并在错过一天时于工具包启动时轮换。过去几天的行会从每个日志移动到 `logs/archive/`，作为压缩的 `.gz` 文件，每个日志和每个天一个。超过 7 天的文本日志（`*.log`）归档会被删除（设置 `logs.keep_days`）。`.jsonl` 记录的归档永远不会被删除：控制台会把它们和当前文件一起读取，因此数字不会改变。这涵盖项目的 `Claude/logs`、工具包自身的日志和路由器的日志。数据文件（令牌账本、模型健康、配方、MCP 地图）永远不会被触碰。其他程序正在打开的日志会被重试，并留到下一次运行。

设置页面还有“Sub-agents”开关（默认开启）和数字“Max sub-agents”（1 到 5）：付费工作者可以为一个包启动辅助者；免费模型永远不会这样做。

管道还不再自己结束：一个周期中的错误会被报告，下一个周期会运行，并且在工具包更新后会自行开始其新版本。

## 设置

设置位于菜单最后，按主题分两列打开工具包设置，带有搜索框、**语言**列表和一个会要求确认的**全部重置**按钮。模型设置在 Models 页面；pipeline 的开启和关闭在 Roadmap 页面。

![Settings](images/shot-settings.png)

## Problems 页面

该页面只列出仍有问题的内容。相同的消息占一行；事件最多的行排在前面，每次一页，带有 **Previous** 和 **Next**。

不需要勾选任何事项。在管道的每个周期中，一个已解决的问题会被移除：包已完成，被阻塞的分支已合并，缺失的文件已返回，工作者已重新运行。一个被暂停的包会保留，直到你拆分它、修复它或丢弃它。工具包无法检查的消息会在 7 天后被移除（设置中的 `console.problems_retention_days`）。

只等待轮到的包不会被报告为问题。

![Problems 页面（演示数据）](images/shot-problems.png)
## 自动 pipeline 启动哪个 worker

自动 pipeline 会为每个等待中的包启动一个 worker 程序。有两种，且两者都不是必需的：**Cod**（以 headless 方式运行 Claude Code，`claude -p`，通过与你所用的 Cod 相同的路由器和免费模型）和 **OpenCode**。设置位于 `Claude/config/kit-settings.json` 的 `pipeline.worker` 中：

- `auto`（默认值）使用已安装的内容。包会被发送到其 `worker:` 标题行中指定的 worker（没有该行则为 Cod）。如果只安装了 Claude Code，OpenCode 包只是等待。
- `cod` 或 `opencode` 强制使用一个 worker。

kit 会根据它找到的程序构建命令，因此没有需要手写的路径。未安装的 worker 永远不会造成整个 pipeline 的错误：它只在 `logs/watchdog.log` 和 pipeline 框中说明一次（"opencode: not installed, 0 packages affected"、"cod: ready"），并且只有它自己的包会等待。当找不到任何程序时，框中会显示 "No worker program found: install Claude Code or set pipeline.worker"。`pipeline.max_parallel`（默认 5）限制同时运行多少个 Cod 包。watchdog 将你的交互会话、pipeline 和 OpenCode 视为三个独立的通道（T-838）：交互会话的最近活动不再阻止 pipeline 启动下一个包；但当每个通道中都装有 `relay/running` 中的包，或在最近出现用量限制或阻止时，它仍然会等待。

kit 只触碰 UEFN 项目，并且只触碰自己的控制台。具有相同 `Claude/` 布局但没有 `.uefnproject` 文件（在它旁边或上方）且没有安装程序标记的文件夹，会被同步忽略。重启控制台只会停止该项目启动的服务器，依据项目的 kit id、进程编号和命令行进行检查；仅仅占据控制台端口的程序，或另一个项目的控制台，都不会被停止。
