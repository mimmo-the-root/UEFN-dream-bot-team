<!-- i18n: lang=zh-Hans source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/skill-catalog.md">docs/manual/skill-catalog.md</a>。</em></p>

# 技能目录

技能是一些小型的知识文件夹，只有当任务需要时 Claude 才会读取它们。每个技能都有一段简短的描述（让 Claude 无需加载全文即可判断它是否相关）、一个内容密集的正文，以及一个 `references/` 文件夹，其中是按需加载的细节。这使您的会话保持低成本。对于那些从您自己的地图中学习的技能，请阅读[技能与经验](ch:skills-and-lessons)。

## 构建地图

| 技能 | 它为您提供什么 |
|---|---|
| `verse-patterns` | 可复用的 Verse 惯用写法：状态机、多人权限、集中式日志与计时器、物品池、回合推进。当 coder 要从头编写一个常见模式时，会先阅读对应的文件。 |
| `uefn-device-gotchas` | 各类设备的特殊行为：DemoDisplay 的尺寸与朝向、Elimination Manager 与 Item Granter 的时序、Storm Controller 与 Player Spawner 的放置。 |
| `uefn-lessons` | 您所有项目中出现过的 Verse、UEFN 和 MCP 错误。在编写或调试 Verse 之前阅读，发现不明显的问题时会进行扩充。 |
| `mcp-tool-contracts` | 一张表，列出“我想通过 MCP 服务器做什么”以及“对此有效的确切工具”。coder、QA 和 bootstrap 代理都使用它，而不是各自用自己的话描述检查方式。 |
| `performance-uefn-checklist` | bootstrap 在静态审查中运行、QA 在观察帧率时使用的简短清单。 |
| `brand-collections-uefn` | 识别项目基于哪个官方 Fortnite 合集（TMNT、LEGO、Fall Guys 等），以及如何为新合集记录标记。 |
| `game-ui-designer` | 游戏内屏幕（商店、任务或传送器）的风格指南。仍是草稿，会随着您添加参考示例而不断扩充。 |
| `ui-motion-decisions` | 决定某个游戏内 UI 时刻是否应该产生动画，然后在制作任何动效之前确定其目的、频率、属性、曲线和时长。 |
| `motion-review` | 审查现有的 UI 动效，并给出按优先级排列的发现、具体的修复方案，以及 BLOCK、APPROVE WITH CHANGES 或 APPROVE 的结论。 |
| `motion-performance` | 诊断卡顿或掉帧的 UEFN UI 动效，指出原因、最小的修复方案，以及在目标硬件上证明它的测量方法。 |
| `motion-audit-plan` | 审计 UEFN 项目中的全部 UI 动效，并在不修改源文件的前提下编写按优先级排列、自成一体的修复计划。 |
| `ui-stress-test` | 将真实的最坏情况数据输入 UEFN 屏幕，提供一个仅供开发使用的演示/最坏情况开关，并在修复之前报告哪些地方会出错。 |
| `motion-vocabulary` | 将对某种动效效果的模糊描述转化为精确术语、相近的替代项，以及可能的 UEFN 实现位置。 |
| `verse-ui-kit` | 如何使用 Epic 免费的 Verse UI Kit 构建和连接屏幕：焦点、手柄、返回、共享的点击事件，以及 Epic 更新指南时该怎么做。仍是草稿。 |
| `console-ui` | 如何根据套件共享的颜色和组件构建或修改控制台的任何页面，使每个页面的外观和脉动都保持一致。`Claude/hooks/ui_lint.py` 会对其进行检查。 |
| `dream-illustration` | README、宣言和理念文档的手绘图片风格，以及绘制它们的脚本，使新图片与旧图片保持一致。 |
| `project-scoring` | 控制台的“评分”页面如何根据计划衡量项目：每项标准计入什么，任务如何与标准关联，以及新标准如何提出和批准。 |
| `fab-product` | 为 Fab 产品做准备：依据 Epic 的规则检查包，从代码生成 Documentation 和 FabListing 文本，并编写一个干净的 zip。 |
| `economy-sim` | 用数字规划大亨或竞技场经济：每个里程碑需要多长时间，以及哪个生成器永远不值得购买。纯算术，无需编辑器。 |
| `genre` | 您的类型技能，由您的真实地图填充。参见[技能与经验](ch:skills-and-lessons)。 |
| `uefn-disciplines` | 一个索引：您说出一个概念（反馈、布局、镜头、敌人、波次、商店、任务）或一个类型，它会告诉您应阅读哪个技能或配方。 |
| `game-feel-uefn` | 结合声音、特效和屏幕文字的分层反馈，其强度与每个事件的重要程度相称。 |
| `uefn-pcg` | 通过 MCP 制作的 PCG 图，在一个区域上散布道具、树木和岩石：顺序、放置陷阱，以及需要向所有者询问什么。 |
| `uefn-profiling` | 通过 MCP 测量性能：空间分析器的指标与热点、Insights 追踪和内存快照，以及应报告哪些内容。 |
| `uefn-asset-budget` | 生成或导入道具的关卡：三角面数范围、一种材质、简单碰撞、纹理尺寸、以厘米为单位的缩放、在编辑器中的测试和记录。 |
| `uefn-quests` | 使用 UEFN 43.00 允许您发布的 Verse 进度 API 制作自定义任务：组件、工作流程、编译错误及其修复方法，以及一个最小示例。 |
| `uefn-version-upgrade` | 每个新 UEFN 版本（大约每 15 天一次）的例行流程：比较 Verse API 和工具，更新少数几处保存版本信息的套件位置，并在发布前检查项目。按版本记录说明，43.00 优先。 |
| `uefn-epic-skills` | 何时阅读 MCP 提供的 Epic 自有编辑器技能（PCG、Sequencer、MetaSound、光照、生成媒体），以及当 Epic 的技能与套件的技能都适用时哪个优先。 |
| `level-design-uefn` | 先做白盒，用真实角色测量尺寸，安排紧张与休息的节奏，让关卡在考验之前先教学，并且没有死胡同。 |
| `camera-audio-uefn` | 何时更改镜头以及如何将其交还，以及一个保持清晰可读的音频混音。 |
| `game-ai-uefn` | 敌人和生物的角色、数量与压力，以及如何让地图保持流畅。 |

## 减少令牌消耗

| 技能 | 它为您提供什么 |
|---|---|
| `token-aware-coding` | 适用于任何代理的习惯：有针对性的搜索，而不是读取整个文件；精确地提及文件；不重复读取上下文中已有的内容。 |
| `docs-librarian` | 文档变更的一次性规则：对变更进行分类，更新每个被触及的文件（控制台、手册、CHANGELOG、发布文本），一次性重建并检查，然后用五行进行报告。 |
| `second-brain-query` | 以狭窄的方式查询第二大脑的规则，使答案保持简短，以及不消耗令牌的免费检查（`status`、`done`、`quotes`、`links`、`hot`）。 |
| `discover-retention` | Discover 所使用信号（跳出率、QPTR 等）的事实，以及已尝试过的留存想法及其结果的日志。 |

## 发展地图

这八个技能关注地图存在之后的事情：被发现、被点击、被玩得更久并被再次访问。您无需记住它们的名称。请用平实的语言与 **growth-manager** 交谈（*help me plan the launch*、*why is my CTR low*、*write a thumbnail for this map*），它会选择一个技能，或按合理的顺序串联多个技能。您也可以自己指定某个技能：*use the fortnite-thumbnail-pro skill for this*。

| 技能 | 何时使用 |
|---|---|
| `fortnite-analytics-coach` | 您粘贴 Creator Portal 的数据（CTR、游玩时长、第 1 天和第 7 天留存、CCU），或要求进行表现分析。它会返回一份按优先级排列的计划。 |
| `fortnite-competitor-analyzer` | 您询问您的类型中什么是有效的。它会研究公开追踪数据中的热门地图，并找出您可以脱颖而出之处。 |
| `fortnite-marketing-launch` | 您即将发布，或想推广一张正在运行的地图。包含内容日历的发布前、发布时和发布后计划。 |
| `fortnite-retention-gamedesign` | 玩家过早离开。针对新手引导、核心循环、成长和节奏的设计层面修复。 |
| `fortnite-social-trailer` | 围绕强有力的第一秒构建的预告片脚本、短视频开场和字幕。 |
| `fortnite-thumbnail-pro` | 遵循 Epic 规则（1920x1080，不使用标题党）的缩略图概念和生成提示词。 |
| `fortnite-title-description` | 完整的发布包：标题、描述、类型、四个标签和三行玩法说明，并检查字符数，外加一段社区博客文本。 |
| `fortnite-update-writer` | 补丁说明、简短的 Discord 版本以及能让玩家想要回来的公告。 |
| `fortnite-growth-lessons` | 增长工作中真正有效或失败的内容的共享记录。在阅读上面八个技能之前阅读它，并在获得真实结果时进行扩充。 |

> **注意** `growth-manager` 不触及 Verse 或设备，并且从不写入 `STATUS.md`、`ROADMAP.md` 或 `BUGS.md`。

## UEFN MCP 技能

十四个技能是根据 Epic MCP 的 388 个工具构建的，并在实验室项目中进行了测试。按区域的细节、配方（每个都带有 `verified` 或 `unverified` 状态）以及覆盖率报告都位于 `mcp-tool-contracts` 的参考资料中。

| 技能 | 它为您提供什么 |
|---|---|
| `uefn-mcp-lab-guard` | 代理如何在实验室项目中安全地尝试 MCP 工具：GUID 路径形式、防护拒绝了什么以及原因，绝不绕过拒绝。 |
| `uefn-validation-failure-diagnosis` | 当 `StartSession` 以 `Validation failed` 失败时（例如因为遗留的 TargetPoint Actor）该怎么办，以及如何阅读验证日志。 |
| `uefn-create-use-remove-one-script` | 在一次脚本调用中创建、使用并移除测试对象，使失败永远不会在关卡中留下杂物。 |
| `uefn-mcp-heavy-calls` | 沉重的 MCP 读写操作的成本限制：哪些调用很慢或数据量很大，以及如何批量处理或过滤它们。最糟糕的两个也会被一个钩子拒绝。 |
| `uefn-ui-widgets` | 通过 MCP 处理控件蓝图：控件树、文本、Verse 字段、MVVM 绑定、动画。 |
| `uefn-assets-data` | 通过 MCP 创建、查找、复制、移动和删除资产与数据表。 |
| `uefn-editor-logs` | 在一次操作之后只读取新的编辑器日志行；日志过滤器和客户端日志的限制。 |
| `uefn-level-devices` | 放置和编辑 Actor 与设备、标签、文件夹、事件绑定、实体以及设备属性。 |
| `uefn-editor-dispatch` | 编辑器写入的一个经过检查的入口：检查岛屿，说明被触及的资源，串行化冲突，并回读。 |
| `uefn-plan-verify` | 带有书面 Done.when 检查的小型任务单元，然后以独立证据进行诊断、修复、验证。 |
| `uefn-private-publish` | 上传私人岛屿构建，保存访问码，并在客户端上验证后才称其可以发布。 |
| `uefn-safe-verification` | 在一次性状态中验证构建或脚本；回读结果，且不在所有者的项目中留下任何痕迹。 |
| `uefn-agent-discipline` | 效率与证据规则：批量读取，只搜索一次，坚守自己的职责，优先使用已映射的工具，并证明结果。 |
| `uefn-verse-build` | 通过 MCP 读取、写入、构建和修复 Verse：写入、BuildAll、读取错误、修复循环。 |
| `uefn-session-regression` | 编辑器内试玩冒烟测试：StartSession、StartGame 就绪、日志判定、StopGame、StopSession。 |
| `uefn-scripting-batch` | 在一个服务器端脚本中运行五个或更多 MCP 调用，以及其中的陷阱（没有回滚，防护在脚本内部是盲的）。 |
| `uefn-materials` | 材质与材质实例：创建、参数、父级、用途标志。 |
| `uefn-vfx-niagara` | Niagara 系统与发射器：创建、添加和设置模块、读取与还原。 |
| `uefn-physics-mesh` | 通过 MCP 处理静态与骨骼网格体、物理资产和纹理，并标明已知会被拒绝或容易崩溃的工具。 |
| `scenegraph` | 在 Verse 中处理 Scene Graph 实体、组件和 Entity Prefab：在服务器权限下生成、查询、库存发放、摄像机与回读。 |
| `virtualpointer` | 跨平台指针输入：TouchMapping、PointerSelect/PointerZoom、点按和滑动手势、屏幕反投影以及世界追踪。 |
| `localization` | 项目本地化、PO 导出、经过审阅的自动和手动翻译、L10N 资产，以及可本地化的 Verse 或 UMG 文本。 |
| `animation` | 导入、重定向、烘焙和播放骨骼动画：Mixamo/FBX、IK Rig、AnimSequence、Animated Mesh 设备和玩家动画控制器。 |
| `playtester` | 带有步骤脚本、逐步证据以及多名并行测试者的简短观察式试玩，用于判断玩家实际看到和做了什么。 |
| `asset-authoring` | 集成式 3D 创作流程：建模、雕刻、UV、PBR、绑定，并对资产进行 QA，然后对照 UEFN 预算进行检查并导出。 |
| `blender` | 通过 MCP 驱动 Blender 进行 UEFN 资产工作：检查场景、运行 bpy 编辑、清理 UV、材质和碰撞，并以明确的轴和缩放导出到 UEFN。 |
| `asset-optimization` | 导入前的预算关卡：三角面、一种材质、简单碰撞、纹理尺寸、厘米缩放、LOD 以及编辑器的判定。 |
| `unreal-export` | 从 Blender 导出到 UEFN：UCX 碰撞命名、已应用的变换、稳定的插槽与骨骼、LOD、材质槽以及导入后的检查。 |
| `islandsettings` | 会话核心设置：MaxPlayers、起始职业、队伍与出生规则，每个槽位一个 Player Spawn Pad，并检查满员大厅。 |
| `metahuman` | 用于 UEFN 的 MetaHuman 流程：Creator、Mesh to MetaHuman、UEFN Export、NPC Spawner 连线、面部/身体动画以及毛发预算。 |
| `tester` | 可重复的 UEFN 测试：设备图模拟、Verse 测试框架断言，以及带有清理和记录判定的会话探测。 |
| `game-design-review` | 跨学科的设计分诊：将平淡、迟缓或不公平的反馈转化为三项按优先级排列的修复方案，附带所有者技能和证据。 |
| `balance-check` | 找出过强的选项、被破坏的成长路线和占主导地位的策略，然后给出可重复检查的单一旋钮修复方案。 |
| `art-bible` | 岛屿的一页式视觉契约：游玩时的可读性、形状语言、调色板、表面、UI 语调以及验收标准。 |
| `asset-audit` | 全项目的资产清单：命名漂移、重复项、孤立项、缺失引用，以及按优先级排列、可供审阅的清理计划。 |
| `content-audit` | 设计与岛屿之间的差距表：承诺的功能与已交付的功能对比，标注为缺失、部分完成、占位或无文档，并按对玩家的影响排序。 |
| `playtest-report` | 结构化的试玩证据：逐步结果、严重程度、所属系统、一项修复，以及下一次运行的一个证明步骤。 |
| `soak-test` | 用于检测内存泄漏、FPS 衰减、重复生成缺陷、晚加入的玩家以及循环疲劳的长时间会话协议。 |
| `security-audit` | 检查奖励、库存和隐藏状态的滥用路径：客户端信任、重复触发、权限与验证修复。 |
| `vertical-slice` | 最小的完整可玩岛屿：一个循环、一个区域、一次遭遇、一项奖励，以及明确的继续、修复或停止判定。 |
| `review-all-gdds` | 跨文档冲突矩阵：对立的规则、占主导地位的策略、依赖缺口以及支柱偏移，并附带所有者的决定。 |
| `prototype` | 以预先写好的信号和 PROCEED / PIVOT / KILL 判定，对一个设计假设进行最便宜的一次性测试。 |
| `uefn-editor-automation` | 对已安装的 Python 编辑器自动化包进行安全映射：批量编辑、关卡健康检查、竞技场、Verse 桥接和已知的怪癖，同时优先使用 Epic 官方的 MCP。 |

## 设计审查、测试、美术与动效

| 技能 | 它为您提供什么 |
|---|---|
| `art-bible` | 在资产制作之前，为 UEFN 或 Fortnite 岛屿定义视觉规则：轮廓、调色板、形状语言、表面处理、UI 语调以及验收标准。 |
| `asset-audit` | 审计 UEFN 项目的资产清单，查找命名漂移、重复或孤立的内容、缺失的引用、错误的文件夹和损坏的依赖。 |
| `asset-authoring` | 使用集成的基于 Blender 的创作引擎创建并交付 3D 资产：硬表面、雕刻、重拓扑、UV、PBR、绑定、动画、QA，并导出到 UEFN、UE、Unity、Godot、Roblox 或打印。 |
| `asset-optimization` | 在导入之前，对照 UEFN 预算检查道具或材质：三角面范围、一种材质、简单碰撞、纹理尺寸、厘米缩放、LOD 以及编辑器测试。 |
| `balance-check` | 在 UEFN 或 Fortnite 游戏中找出平衡失败的问题：过强或无用的选项、被破坏的成长路线、占主导地位的策略以及不公平的奖励，并返回一份简短的、按优先级排列的修复列表，附带可重复的检查。 |
| `blender` | 通过 MCP 驱动 Blender 进行 UEFN 资产工作：检查场景、运行 bpy 操作、导入和导出 FBX 或 glTF、设置材质、UV 和碰撞，并调度依赖于整洁 Blender 场景的众多艺术子技能。 |
| `content-audit` | 将游戏设计文档承诺的内容与 UEFN 项目实际包含的内容进行比较，找出已宣布但缺失或只部分完成的模式、关卡、角色、物品或机制。 |
| `game-design-review` | 对 UEFN 或 Fortnite 游戏的创意、原型或设计文档进行跨学科审查，并将平淡、迟缓或不公平等含糊的反馈转化为一份简短的、按优先级排列的修复列表。 |
| `islandsettings` | 设置 UEFN 岛屿的会话核心：MaxPlayers、起始职业、队伍与出生规则，并严格配对每个玩家槽位一个 Player Spawn Pad。 |
| `localization` | 本地化 UEFN 岛屿：项目设置、导出本地化 PO 文件、自动和手动翻译、L10N 资产文件夹，以及真正可以被翻译的 Verse 或 UMG 文本。 |
| `metahuman` | 为 UEFN 创建和组装 MetaHuman 角色：MetaHuman Creator、Mesh to MetaHuman、UEFN Export、NPC Spawner 连线、面部与身体动画以及毛发性能。 |
| `motion-audit-plan` | 审计 UEFN 项目中的所有 UI 动效，并在不修改源文件的情况下编写按优先级排列、自成一体的修复计划。 |
| `motion-performance` | 诊断 UEFN 中卡顿或掉帧的 UI 动效，并返回指名的原因、有限的修复方案以及证明它的测量方法。 |
| `motion-review` | 审查 UEFN 项目中现有的 UI 动效，并返回按优先级排列的发现、具体的修复方案和明确的结论。 |
| `motion-vocabulary` | 将对某种动效的模糊描述转化为精确的术语和相近的替代项，然后映射到 UEFN 的实现位置。 |
| `playtest-report` | 将原始试玩笔记、录像或观察转化为结构化的 UEFN 报告，包含逐步证据、严重程度、所涉原则、具体修复，以及下一次运行的证明步骤。 |
| `playtester` | 与一名或多名测试者进行真实、可观察的试玩：一份简短的步骤脚本，每秒左右一次操作，并记录来自 Fortnite、UEFN、UE 或 Godot 构建的反应。 |
| `prototype` | 用能回答一个设计问题的最便宜的一次性构建来测试游戏创意，然后返回明确的 PROCEED、PIVOT 或 KILL 判定。 |
| `review-all-gdds` | 交叉检查多个 UEFN 设计文档，查找矛盾、相互冲突的规则、占主导地位的策略、依赖缺口以及与岛屿核心支柱的偏离。 |
| `scenegraph` | 从 Verse 创建并连接 UEFN Scene Graph 实体、组件和 Entity Prefab，并进行回读和权限检查。 |
| `security-audit` | 审查 UEFN 岛屿中的作弊、客户端信任、漏洞利用路径、存档或分数篡改，以及玩家之间的信息泄露，并给出服务器权限的修复方案。 |
| `soak-test` | 运行更长时间的 UEFN 会话，以发现短暂冒烟测试会遗漏的故障：内存增长、FPS 衰减、重复生成缺陷、循环中的疲劳以及会话后期的边界情况。 |
| `tester` | 运行 UEFN 测试套件：设备图模拟、Verse 测试框架断言以及会话探测，无需手动试玩即可验证设备和逻辑。 |
| `uefn-editor-automation` | 将已安装的 UEFN Python 自动化包映射到安全的游戏制作任务上：关卡健康检查、程序化竞技场、资产整理、Verse 桥接以及有文档记录的编辑器怪癖，同时保持 Epic 官方 MCP 优先。 |
| `ui-motion-decisions` | 决定某个游戏内 UI 时刻是否应该产生动画，然后为 UEFN 屏幕确定其目的、频率、属性、曲线和时长。 |
| `ui-stress-test` | 用真实的最坏情况数据对 UEFN 界面屏幕进行压力测试，并在修复之前报告每一处故障。 |
| `unreal-export` | 将 Blender 资产导出到 Unreal 和 UEFN，并附带重要的兼容性细节：UCX 碰撞命名、LOD、插槽、骨骼网格体、材质槽以及导入后的检查。 |
| `vertical-slice` | 构建 UEFN 岛屿中最小的完整可玩切片：核心循环、一个区域、一次遭遇、最少的 UI 和一项奖励，使团队能够在扩充内容之前评判真实的游戏。 |
| `virtualpointer` | 借助 Verse Enhanced Input 为 UEFN 添加跨平台指针输入：TouchMapping、PointerSelect、PointerZoom、滑动和点按手势、屏幕反投影以及世界追踪。 |

## 它们存放在哪里

用户级技能安装在 `~/.claude/skills/<name>/` 中。套件不会删除您自己添加的技能。项目可以通过在其自己的 `.claude/agents/` 文件夹中放入同名代理来覆盖任何代理；项目中的版本只在该项目中生效。
