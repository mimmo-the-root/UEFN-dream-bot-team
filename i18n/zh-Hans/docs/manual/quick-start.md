<!-- i18n: lang=zh-Hans source=docs/manual/quick-start.md reviewed=no srcsha=82b66ac950d3 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/quick-start.md">docs/manual/quick-start.md</a>。</em></p>

# 快速入门

从零开始，直到第一次可以正常工作的会话。A 部分每台电脑做一次，B 部分每个项目做一次。

本页是简短路径。[完整安装](ch:install)包含详细版本，列出了每个可选步骤。

## A 部分：每台电脑一次

1. **下载套件**，从 [GitHub 仓库](https://github.com/mimmo-the-root/UEFN-dream-bot-team)下载（点击绿色的 Code 按钮，然后选择 Download ZIP），解压到您容易记住的位置。
2. **让 UEFN 与 Claude 通信。** 在 UEFN 安装文件夹中（在 Windows 上通常是 `C:\Program Files\Epic Games\Fortnite`），创建一个名为 `.mcp.json` 的文件，内容如下，然后启动 UEFN。

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **在 UEFN 中开启服务器。** 依次选择 Edit、Editor Preferences、Model Context Protocol，然后打开 *Auto Start Server*。
4. **安装代理和技能。** 将套件的 `user-level-agents/` 文件夹中的全部内容复制到 `~/.claude/agents/`（在 Windows 上是 `%USERPROFILE%\.claude\agents\`）。将 `user-level-skills/` 中的每个文件夹复制到 `~/.claude/skills/`。将 `user-level-memory/CLAUDE.md` 复制到 `~/.claude/CLAUDE.md`；如果您已经有该文件，请将其内容粘贴到您现有文件的末尾。
5. **保留一份副本用于自动更新。** 将整个 `project-template/` 文件夹复制到 `~/.claude/kit-template/`。此后，每个新会话都会更新您当前所在项目的套件文件。
6. **在终端中运行以下命令，只需一次，即可注册 UEFN 服务器**：

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **检查点** `claude mcp list` 显示 `unreal-mcp`，作用域为 user。

## B 部分：每个项目一次

> **快捷方式** 如果项目还没有套件，请从其 `Content/` 文件夹打开一个会话：套件会询问它是地图还是 Fab 产品，如果是地图，会提议替您完成第 2 到第 4 步（参见*UEFN 地图项目*和*Fab 产品项目*两节）。以下步骤是手动方式。

1. 在 UEFN 中，打开**项目设置**，并为此项目启用 *Python Editor Scripting* 和 *UEFN MCP Toolsets*。
2. 将套件的 `project-template/` 文件夹中的**内容**复制到项目的 `Content/` 文件夹中。
3. 在**该 `Content/` 文件夹内**打开终端，并启动 `claude`。
4. 告诉它：*Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* 它会检查连接，询问项目是什么，并完成其余设置。
5. 在第一次会话中，请求 **project-bootstrap**。如果已有代码，它会梳理项目，并写出初步的规格和缺陷列表。如果项目是空的，它会向您提问，而不会凭空编造任何内容。

> **检查点** 在浏览器中打开 `http://127.0.0.1:8765/`。控制台正在运行，并显示 35 个代理，全部处于空闲状态。

> **提示** 请通过该网络地址打开控制台，而不是从磁盘上打开文件，否则它无法与本地服务器通信。

## 您的第一个创意

新游戏从一个创意开始。告诉 Claude 您想做什么，或请它给出创意（例如“给我 5 个几天内就能完成的游戏创意”），然后用 `/concept-card` 为它们评分，并请求 **project-bootstrap** 将最好的一个转化为计划。相关步骤见[日常工作](ch:daily-work)一章中的“开始新游戏：从创意出发”一节；关于比赛，请参见[比赛章节](ch:epic-ai-megajam)。

## 然后

照常工作。请编码代理实现某个功能，让检查运行，并在关闭前请规划代理更新 `STATUS.md`。下一章 [您的团队](ch:your-team) 说明了每个成员负责什么。
