<!-- i18n: lang=zh-Hans source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# UEFN 地图项目

工具包会放入一个**地图**（你将要游玩和发布的岛屿）项目的内容，以及它生成的文档。

## 配置

从项目的 `Content` 文件夹打开一个会话。如果项目还没有工具包，工具包会询问这是地图还是 Fab 产品。回答 **map**，它会显示将要复制的文件数量，询问你的确认，然后将 `project-template/` 的内容复制到 `Content/`（永远不会覆盖已存在的文件），并运行设置步骤。钩子从下一次会话开始生效。手动方法在 *Quick start*（快速开始）中。

## 从地图学习

工具包会在每次会话开始时读取 Verse 代码、文档和设备。要立即执行，请在知识页面点击 **Learn from this map**（从此地图学习）：工具包会自行准备你的设备和机制的配方，而代理会在下一次回答结束时完成学习（蓝图和操作指南教程）。你可以在 *To approve*（待批准）选项卡中批准结果。

## 项目中有什么

| 位置 | 内容 |
|---|---|
| `CLAUDE.md` | 项目的身份以及代理遵循的规则。 |
| `.claude/` | 命令（`/verse-check`、`/handoff`、`/devlog`、`/jam-check`、`/concept-card` 等）和预批准的安全命令。 |
| `Claude/hooks/` | 脚本和控制台页面。由工具包自身更新。 |
| `Claude/docs/` | 项目自己的文档，列在下方。这是你的数据：工具包永远不会覆盖它。 |
| `Claude/logs/` | 日志：Verse 更改、构建错误、控制台事件。 |

## 工具包生成的文档

- **`SPEC.md`**: 什么是地图以及它如何工作。
- **`ROADMAP.md`** 和 **`STATUS.md`**: 计划以及你在其中的位置。
- **`BUGS.md`**: 已知问题，已解决的问题已合并精简。
- **`RETENTION-NOTES.md`、`RELEASE-READINESS.md`、`TEST-PLAN.md`、`DESIGN-SYSTEM.md`、`DEPENDENCY-MAP.md`**: 在工作需要时填写。
- **`map/`**: 你的 Verse 代码和设备的映射，代理会读取它而不是整个项目。
- **`HANDOFF.md`**: 由 `/handoff` 为下一次会话编写。
- **`concept-card.md` 和 `devlog.md`**: 由 `/concept-card` 和 `/devlog` 编写，主要对马拉松活动（jam）有用。
- **`archive/`**: 已移出代理读取的文件的旧状态条目和旧标题历史。

## Verse 文件

每个 Verse 文件都以其名称开头，一个总是最新的英文摘要，以及真实的日期和版本。文件中不保存变更历史：每次变更都是 `Claude/logs/verse-changes.jsonl` 中的一行。

## 为什么工具包位于项目内部

`Content` 是 UEFN 同步的文件夹，因此当你更改电脑时，文档和日志会随着项目一起移动。地图可以由你发布，所以在其中包含工具包的文件是无害的。对于 Fab 产品，情况恰恰不是这样：请参阅下一章。
