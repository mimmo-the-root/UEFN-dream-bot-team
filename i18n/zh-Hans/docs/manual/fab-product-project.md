<!-- i18n: lang=zh-Hans source=docs/manual/fab-product-project.md reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# A Fab product project

A **Fab product** is a small UEFN project whose components the customer adds to their own project. That changes what the kit may put in it.

## The rule: the kit installs nothing

The kit's own files (`Claude/`, `.claude/`, `CLAUDE.md`) must never be inside a Fab product. Epic's rules for an "UEFN Source" upload do not allow Python scripts (`.py`) in the archive, and the kit's hooks are Python. Even without that rule, the customer should receive your components, not our tooling.

So, in a new project, answer **Fab product** when the kit asks. It installs nothing and remembers your answer on your computer (outside the project), so it asks only once.

## What still works, and what does not

Works: the agents, skills and the connection to the open editor, because they live in your user profile, not in the project.

Also works: **learning**. A folder whose name has FAB as a word (for example `root_FAB_rainbow`) is a Fab product by itself, with no question. Press *Learn from this product* on the Knowledge page: the agent proposes lessons (mostly how things are done, not only errors) and prepares the recipes of your devices and mechanics, and you approve them in *To approve*. Fab recipes count as confirmed at once, because you check them in the editor. The kit installs nothing in the project, so it records your editor work in your profile instead (`~/.claude/fab-lab/<Product>/`): every MCP call, worked or failed, as in a map. `fab_lab.py status <project>` shows what was recorded, `fab_lab.py card <project>` writes a draft closing card for a finished material or mechanic (what changed, what failed, TODO for the final recipe and third-party assets), and `fab_lab.py console <project> --foreground` opens the Agent Console on that data (port 8766, so it does not clash with a map console; run it in your own PowerShell window and leave that window open, close it to stop the console). The console also shows the agents (for example `materials-expert`) working while they run. A card becomes a skill or recipe only with your yes. On the Knowledge page of the Fab console the section **FAB LAB** has a button "Learn from this product": it collects candidates from the failed calls and asks the agent (at the end of its next answer) for lessons; you edit, approve or reject them there, and approved ones are read by every Fab product at start. Recipes saved from a Fab product count as confirmed at once. Besides materials there is a **mechanics** recipe type for stand-alone devices, game mechanics and whole map templates: `fab_lab.py draft-recipe <project> "<name>"` drafts it from the product (Verse files with their code, the editor calls that worked), the agent fills in devices, settings, wiring, assets and how to verify, and saves it with `skills_lib.py recipe-add mechanics`. To rebuild one, ask for it by name or run `skills_lib.py recipes mechanics <keyword>`. The kit prepares these recipes by itself from the Verse code (for a Fab product when the console reads it, for a map at every session start). On the Knowledge page each learned recipe has **Share in the kit** or **Keep private**: only the ones you share are collected by `publish.ps1` (`tools/collect_recipes.py`, privacy checked) into the kit's official recipes, so every user gets them with the next update. A shared recipe is public, with its Verse code, under the kit's MIT license. Recipes also travel through the community like lessons: **Send to the community** opens a GitHub proposal you finish yourself; what others shared arrives with a kit update in an inbox on the Knowledge page, is checked again, and is used only after you approve it. Needs the profile update (`update-my-profile.cmd`) and a new session.

Does not work: the commands that come with the project scaffold (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) and the `Claude/docs/` memory between sessions. Those belong to a map.

## Names inside the assets

The editor remembers where a file was imported from, so a texture can carry a Windows user name or the name of another of your projects. Before every `check` and `zip` the kit replaces those names with asterisks of the same length (the file size does not change), keeps the original in your profile outside the project, and says what it cleaned; in its own reports the name is written `***anonymized***`. Nothing else in an asset is touched.

**Privacy rule (GDPR).** Regulation (EU) 2016/679 (the GDPR, in force in the European Union) asks to process only the personal data that is needed (data minimisation, Article 5(1)(c)); a Windows user name, an email address or a home folder path in a file that you share is personal data. In every text the kit writes (reports, listings, documents, logs, commit messages) a personal identifier is written `***anonymized***`. In your own binary assets, where the length of the text cannot change, the name is overwritten with asterisks of the same length (the file keeps its size). The rule applies ONLY to your own files: assets created by Epic (libraries, templates, Fortnite and Engine content) are never touched, to avoid problems with the editor and with Epic's validation. Anonymised data is outside the scope of the GDPR (Recital 26). This is not legal advice.

## What Epic asks of a Fab upload

From Epic's Fab documentation: no Python scripts in the archive; asset and folder names with letters, digits and underscore only; paths no longer than 140 characters, counting the project's top-level folder; no `Saved` or `Intermediate` folders; test the package in a clean project; third-party software and assets declared in the listing; a title of about 30 characters or fewer. Epic gives no image sizes for the listing, so check the current Fab pages before you make images.

## Folder layout the agent must follow

Inside `Content/<Product>/` every asset type has its own folder, and the kit checks it by itself (station 1, no tick by hand). Example from a finished product:

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **No asset lies loose** in the product folder, and **no folder mixes kinds** (a widget among materials). The kind is read from the Epic prefix: `M_`, `MI_`, `MF_` materials, `WBP_` widgets, `T_` textures, `SM_` meshes, `BP_` blueprints. Names with no known prefix are not judged.
- **Every move or rename leaves a redirector.** The agent runs *Fix Up Redirectors* on the product folder right after it. The kit finds leftovers in the files and fails "No redirectors left in the folders", naming each one.
- Both rules are also in the agent's session start text and in the `fab-product` skill (rules 12 and 13).

## Documents: map and Fab side by side

| | Map project | Fab product |
|---|---|---|
| Kit installed in the project | Yes | **No, never** |
| Project documents | `Claude/docs/` (spec, status, roadmap, bugs, map, handoff, dev log) | `Documentation/` and `FabListing/` (made by `fab_pack.py docs`) |
| Who the documents are for | You and the agents | The customer and the Fab listing |
| Verse headers | Summary, date, version; changes in the log | Same rule for the code you write |
| Python and kit files in the package | Harmless | **Forbidden** |

## The Status page of a Fab product (1.123)

In a Fab product the Docs page does not show the journey of a map. Its arrows are the eight stations of the checklist below, each with how many checks are green; the bar under them is the verdict (percentage, passes, fails, to do, your checks); a click on a station lists its checks with the state, who does it, the evidence and what to do. A failed check turns its station red. To tick a check of yours or paste the UEFN validation, use the Checklist page.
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
