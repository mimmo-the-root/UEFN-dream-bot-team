<!-- i18n: lang=zh-Hans source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/uefn-map-project.md">docs/manual/uefn-map-project.md</a>。</em></p>

# UEFN 地图项目

对于一个**地图**（您将游玩并发布的岛屿），套件会在项目中放入什么，以及它会生成哪些文档。

## 设置

从项目的 `Content` 文件夹打开一个会话。如果项目还没有套件，套件会询问它是地图还是 Fab 产品。回答**地图**后，它会显示将要复制的文件数量，请求您的同意，将 `project-template/` 的内容复制到 `Content/` 中（绝不覆盖已存在的文件），然后运行设置步骤。钩子会从下一次会话开始工作。手动方式见*快速入门*。

## 从地图中学习

套件会在每次会话开始时读取 Verse 代码、文档和设备。要立即进行，请在“知识”页面上按下 **Learn from this map**：套件会自行为您的设备和机制准备配方，代理会在其下一次回答结束时完成学习（蓝图和操作指南类经验）。您在 *To approve* 标签中批准结果。

## 项目中有什么

| 位置 | 内容 |
|---|---|
| `CLAUDE.md` | 项目的身份以及代理所遵循的规则。 |
| `.claude/` | 命令（`/verse-check`、`/handoff`、`/devlog`、`/jam-check`、`/concept-card` 等）以及预先批准的安全命令。 |
| `Claude/hooks/` | 脚本和控制台页面。由套件自身更新。 |
| `Claude/docs/` | 项目自己的文档，列于下方。这是您的数据：套件从不覆盖它。 |
| `Claude/logs/` | 日志：Verse 更改、构建错误、控制台事件。 |

## 套件生成的文档

- **`SPEC.md`**：地图是什么，以及它如何运作。
- **`ROADMAP.md`** 和 **`STATUS.md`**：计划以及您目前所处的位置。
- **`BUGS.md`**：已知问题，已解决的问题会被压缩保存。
- **`RETENTION-NOTES.md`**、**`RELEASE-READINESS.md`**、**`TEST-PLAN.md`**、**`DESIGN-SYSTEM.md`**、**`DEPENDENCY-MAP.md`**：在工作需要时填写。
- **`map/`**：您的 Verse 代码和设备的地图，代理会读取它，而不是读取整个项目。
- **`HANDOFF.md`**：由 `/handoff` 为下一次会话写入。
- **`concept-card.md`** 和 **`devlog.md`**：由 `/concept-card` 和 `/devlog` 写入，主要对比赛有用。
- **`archive/`**：旧的状态条目和旧的文件头历史，已被移出代理所读取的文件。

## Verse 文件

每个 Verse 文件都以其名称、一段始终保持最新的英文摘要，以及真实的日期和版本开头。文件中不保存更改历史：每项更改都是 `Claude/logs/verse-changes.jsonl` 中的一行。

## 为什么套件位于项目内部

`Content` 是 UEFN 同步的文件夹，因此当您更换电脑时，文档和日志会随项目一起迁移。地图是您自己要发布的，因此套件的文件放在其中并无害。这恰恰是 Fab 产品不成立的原因：见下一章。
