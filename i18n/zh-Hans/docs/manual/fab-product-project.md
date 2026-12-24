<!-- i18n: lang=zh-Hans source=docs/manual/fab-product-project.md reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# Fab 产品项目

**Fab product** 是一个小型 UEFN 项目，客户会把其中的组件添加到自己的项目中。这改变了工具包可以往里面放什么。

## 规则：工具包什么都不安装

工具包自身的文件（`Claude/`、`.claude/`、`CLAUDE.md`）绝不能出现在 Fab product 中。Epic 对 "UEFN Source" 上传的规则不允许归档中包含 Python 脚本（`.py`），而工具包的钩子是 Python。即使没有这条规则，客户应该收到的也是你的组件，而不是我们的工具。

因此，在新项目中，当工具包询问时请回答 **Fab product**。它什么都不安装，并把你的回答记在你的电脑上（项目之外），所以只问一次。

## 哪些仍然可用，哪些不可用

可用：agent、技能以及与打开的编辑器的连接，因为它们位于你的用户配置文件中，而不在项目里。

同样可用：**学习**。名称中含有单独单词 FAB 的文件夹（例如 `root_FAB_rainbow`）本身就是 Fab product，不会询问。在 Knowledge 页面按下 *Learn from this product*：agent 提出经验教训（主要是做事的方法，而不仅是错误），并准备你的装置和机制的配方，由你在 *To approve* 中批准。Fab 配方立即算作已确认，因为你在编辑器中检查它们。工具包不在项目中安装任何东西，因此它把你的编辑器工作记录在你的配置文件中（`~/.claude/fab-lab/<Product>/`）：每一次 MCP 调用，无论成功或失败，就像地图一样。`fab_lab.py status <project>` 显示已记录的内容，`fab_lab.py card <project>` 为完成的材质或机制写一张收尾卡草稿（改了什么、什么失败了、最终配方和第三方资源的 TODO），`fab_lab.py console <project> --foreground` 在这些数据上打开 Agent Console（端口 8766，避免与地图控制台冲突；在你自己的 PowerShell 窗口中运行并保持该窗口打开，关闭它即停止控制台）。控制台还会显示正在运行的 agent（例如 `materials-expert`）。只有得到你的同意，卡片才会变成技能或配方。在 Fab 控制台的 Knowledge 页面上，**FAB LAB** 部分有一个 "Learn from this product" 按钮：它从失败的调用中收集候选项，并请 agent（在其下一次回答的末尾）给出经验教训；你在那里编辑、批准或拒绝它们，已批准的内容会在每个 Fab product 启动时被读取。从 Fab product 保存的配方立即算作已确认。除材质外，还有一种 **mechanics** 配方类型，用于独立装置、游戏机制和整个地图模板：`fab_lab.py draft-recipe <project> "<name>"` 从产品中起草它（Verse 文件及其代码、成功的编辑器调用），agent 填写装置、设置、连线、资源以及验证方法，并用 `skills_lib.py recipe-add mechanics` 保存。要重建某个配方，按名称请求它，或运行 `skills_lib.py recipes mechanics <keyword>`。工具包会自行从 Verse 代码准备这些配方（对 Fab product 是在控制台读取它时，对地图是在每次会话开始时）。在 Knowledge 页面上，每个学到的配方都有 **Share in the kit** 或 **Keep private**：只有你分享的那些会被 `publish.ps1`（`tools/collect_recipes.py`，经过隐私检查）收集到工具包的官方配方中，这样每位用户都会在下次更新时得到它们。分享的配方及其 Verse 代码是公开的，采用工具包的 MIT 许可证。配方也像经验教训一样通过社区传播：**Send to the community** 打开一个由你自己完成提交的 GitHub 提议；他人分享的内容随工具包更新到达 Knowledge 页面的收件箱，会再次检查，并且只有在你批准后才使用。需要更新配置文件（`update-my-profile.cmd`）并开启新会话。

不可用：项目脚手架附带的命令（`/verse-check`、`/handoff`、`/devlog`、`/jam-check`、`/concept-card`）以及跨会话的 `Claude/docs/` 记忆。这些属于地图项目。

## 资源内部的名称

编辑器会记住文件是从哪里导入的，因此一个纹理可能带有 Windows 用户名或你另一个项目的名称。在每次 `check` 和 `zip` 之前，工具包用等长的星号替换这些名称（文件大小不变），把原件保存在项目之外的你的配置文件中，并说明清理了什么；在它自己的报告中，该名称写作 `***anonymized***`。资源中的其他内容不会改动。

**隐私规则（GDPR）。**条例 (EU) 2016/679（即 GDPR，在欧盟有效）要求只处理所需的个人数据（数据最小化，第 5(1)(c) 条）；你分享的文件中的 Windows 用户名、电子邮件地址或主文件夹路径属于个人数据。工具包写的每一段文本（报告、listing、文档、日志、提交信息）中，个人标识符都写作 `***anonymized***`。在你自己的二进制资源中，由于文本长度不能改变，名称会用等长的星号覆盖（文件大小保持不变）。该规则仅适用于你自己的文件：Epic 创建的资源（库、模板、Fortnite 和 Engine 内容）绝不改动，以避免编辑器和 Epic 验证出现问题。匿名化的数据不在 GDPR 范围内（序言第 26 条）。这不是法律建议。

## Epic 对 Fab 上传的要求

来自 Epic 的 Fab 文档：归档中没有 Python 脚本；资源和文件夹名称只含字母、数字和下划线；路径长度不超过 140 个字符（含项目顶层文件夹）；没有 `Saved` 或 `Intermediate` 文件夹；在一个干净的项目中测试包；在 listing 中声明第三方软件和资源；标题约 30 个字符或更少。Epic 没有给出 listing 图片的尺寸，因此制作图片前请查看当前的 Fab 页面。

## agent 必须遵循的文件夹布局

在 `Content/<Product>/` 内部，每种资源类型都有自己的文件夹，工具包会自行检查（站点 1，无需手动勾选）。一个成品示例：

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- 产品文件夹中**没有散落的资源**，**没有混合类型的文件夹**（材质中混入控件）。类型从 Epic 前缀读取：`M_`、`MI_`、`MF_` 材质，`WBP_` 控件，`T_` 纹理，`SM_` 网格，`BP_` 蓝图。没有已知前缀的名称不做判断。
- **每次移动或重命名都会留下重定向器。**agent 随后立即对产品文件夹运行 *Fix Up Redirectors*。工具包会在文件中找出残留项，使 "No redirectors left in the folders" 不通过，并逐一列出名称。
- 这两条规则也写在 agent 的会话开始文本和 `fab-product` 技能中（规则 12 和 13）。

## 文档：地图与 Fab 并列对比

| | 地图项目 | Fab product |
|---|---|---|
| 项目中安装工具包 | 是 | **否，绝不** |
| 项目文档 | `Claude/docs/`（spec、状态、路线图、缺陷、地图、交接、开发日志） | `Documentation/` 和 `FabListing/`（由 `fab_pack.py docs` 生成） |
| 文档面向谁 | 你和 agent | 客户和 Fab listing |
| Verse 文件头 | 摘要、日期、版本；改动记录在日志中 | 你写的代码适用同样规则 |
| 包中的 Python 和工具包文件 | 无害 | **禁止** |

## Fab product 的状态页面（1.123）

在 Fab product 中，Docs 页面不显示地图的历程。它的箭头是下面检查清单的八个站点，每个显示有多少检查为绿色；下方的进度条是结论（百分比、通过、失败、待办、你的检查）；点击某个站点会列出其检查项，包括状态、由谁完成、证据以及该做什么。检查失败会让其站点变红。要勾选你的检查项或粘贴 UEFN 验证结果，请使用 Checklist 页面。
## 检查清单页面

在 Fab 产品的控制台中，会出现一个名为 **Checklist** 的选项卡（其他项目没有此选项）。它将所有检查分组为八个站点：Project、Content、Build（Verse 构建、UEFN 验证，以及在玩法会话中用 `/performance` 测量的性能）、Listing、Docs（README、AUTHOR、SETTINGS、listing 和第三方声明，每个都带有 TODO 计数）、Extra（内存计算和私有发布，再额外一轮验证）、Zip 和 Submit。纹理由工具包从打开的编辑器中读取；不适用的检查（没有声音的 audio、没有 Verse 代码的 devices 和 play loop）会自动跳过。每行说明工具包查看了什么以及需要做什么；标签说明由谁检查：工具包、编辑器（来自 UEFN 的记录）、你，或 "extra"（被拒绝后新增的检查）。在有东西阻止上传时，结论显示 NOT READY，并有一个通过检查比例的进度条和百分比。

只有你才能判断的行有一个框：当你完成检查时勾选它。对于 UEFN 验证，在 UEFN 中运行它，选择 **Skip Fix-up**，复制输出并粘贴到站点 3 的框中；工具包会计算错误和警告并保留记录。以 `fab_lab.py console <project>` 开始页面，就像课程中的做法。不会在项目中写入任何内容。

![Checklist](images/shot-fab.png)

## Fab 辅助工具（版本 1.109）

在聊天中请求 **fab-product** 技能，或直接运行该辅助工具。它位于你的配置文件中（`~/.claude/hooks/fab_pack.py`），从不位于项目中，且不需要项目中的工具包。

| 命令 | 它做什么 |
|---|---|
| `python fab_pack.py check "<project>"` | 根据 Epic 的规则检查包，并列出阻止上传的内容、警告和注释。路径按 `<ProjectName>/Content/<path>` 统计。 |
| `python fab_pack.py docs "<project>"` | 显示它将创建哪些文档。添加 `--apply` 来写入它们。 |
| `python fab_pack.py grid "<images folder>" [out.png]` | 将文件夹中的图像（listing 的捕获）排列在纯背景上的全景网格中。选项 `--cols`、`--size`、`--bg`。需要 Pillow。 |
| `python fab_pack.py zip "<project>"` | 在项目旁边写入 `<ProjectName>.zip`，只有一个顶层文件夹，且不包含 `.py`、`Saved`、`Intermediate` 或工具包文件。如果名称或路径有错误，它会拒绝执行。 |

### Verse 文件样式

在 Fab 产品中，每个 Verse 文件都以手动头部开始（它做什么、为什么有用、快速设置、值得知道、版本和日期），并以你的签名块结束该头部：作者、ASCII 艺术和链接。请从一个已完成的文件保存该块，命令为 `python fab_pack.py signature save <file>`（它保存在你的配置文件中，从不保存在项目中）；`python fab_pack.py header <Name>` 会使用它打印一个新头部，而 `check` 在头部缺少某部分或签名时发出警告。这只适用于 Fab 产品，不适用于 maps。

### 文件的存放位置

Fab 希望**整个项目打包为 zip**，因此每个生成的文件都位于 `Content` 中，位于存放产品资源的文件夹内（`Content/<Product>/`）。工具包会选择文件最多的 Content 文件夹（永远不会是 `Collections`、`Developers` 或像 `VerseUIKit` 这样的第三方库）；使用 `--product NAME` 来选择其他文件夹。如果较旧的版本在 `Content` 旁边留下了 `Documentation/` 或 `FabListing/`，`docs --apply` 会将它们移入（不会覆盖任何内容），并将 `third-party.md` 重命名为 `third_party.md`，因为归档内的名称不能包含连字符。

### 两个文件夹

- **`Documentation/`**（位于 `Content/<Product>/` 内部，与产品一起移动）：`README.md`（设置和使用，并为你提供 TODO 字段）、`SETTINGS.md`（从 `@editable` 设置生成，包括它们的默认值和每个设置上方的 `#` 注释，以及每个 Verse 文件的 Summary；只要它仍携带生成标记就会重新生成，因此你的手工编辑会被保留）。
- **`FabListing/`**（也位于 `Content/<Product>/` 内部：Fab 取整个项目，因此 listing 文本随归档一起旅行；将其复制到门户）：`listing.md`（标题、描述、标签、技术细节）、`third_party.md`（要声明的资源和库，例如 Epic 的 Verse UI Kit）。listing 图像是手动制作的。

现有文档不会被覆盖。没有 `--apply` 就不会写入任何内容。

### listing 的图像

在编辑器中捕获图像（该技能使用配方——已在较早的 UEFN 上验证过——和实验室守卫），将它们保持为 `FabListing/images/` 中的 PNG，然后运行 `grid` 生成全景图像。Epic 不提供图像尺寸：在选择 `--size` 之前，请查看当前的 Fab 页面。

### 不属于工具包的部分

缩短过长的路径和检查第三方许可证由人工完成：`check` 列出超过限制的路径和第三方内容，你决定重命名或声明什么。
