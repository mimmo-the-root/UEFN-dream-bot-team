<!-- i18n: lang=zh-Hans source=docs/manual/install.md reviewed=no srcsha=24467c8b2b86 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/install.md">docs/manual/install.md</a>。</em></p>

# 完整安装

[快速入门](ch:quick-start)是简短路径。本章补充了它遗漏的一切：Unreal Engine 技能插件、升级旧版安装、可选的扩展内容、第一次会话做了什么，以及如何在不丢失任何内容的前提下更新项目。

## 两个阶段，两个文件夹

混淆这两个阶段是最常见的困惑来源，请牢记下表。

| | 第 1 阶段：环境 | 第 2 阶段：项目 |
|---|---|---|
| 频率 | 每台电脑一次 | 每个 UEFN 项目一次 |
| 您从以下位置启动 `claude` | UEFN **安装**文件夹（在 Windows 上通常是 `C:\Program Files\Epic Games\Fortnite`） | 项目自己的 `Content/` 文件夹 |
| 作用 | 让 MCP 服务器运行，并将其注册到 Claude | 安装项目脚手架，并将其连接到该项目 |

## 第 1 阶段详解

[快速入门](ch:quick-start)中的步骤（`.mcp.json` 文件、*Auto Start Server*、复制代理和技能、注册服务器）都属于第 1 阶段。以下是它没有重复的部分。

### 检查服务器是否在监听

默认端口是 8000。在 Windows 上运行 `netstat -ano | findstr :8000`；在 macOS 或 Linux 上运行 `lsof -i :8000`。如果有一行显示该端口处于监听状态，说明成功了。完全没有输出则说明失败：请检查 `.mcp.json` 是否位于正确的文件夹中，UEFN 是否在创建该文件**之后**重新启动，以及 *Auto Start Server* 是否确实已开启。

### 从旧版套件升级：删除已退役的代理

将 `user-level-agents/` 复制到 `~/.claude/agents/` 只会新增或替换文件。套件后来重命名或退役的代理仍会留在磁盘上，并且仍可能因习惯而被调用。在控制台中，它会显示为不在名册中的代理。在复制新版本之前，请将文件列表与 `~/.claude/agents/` 中的内容进行比较，并删除所有不属于[您的团队](ch:your-team)中列出的 17 个代理的文件。

### 安装 Anthropic 的 Unreal Engine 技能插件

这是一个独立的插件，由 Anthropic 维护，它对本套件起补充作用。它需要您的电脑上安装 Git（在 Windows 上为 [Git for Windows](https://gitforwindows.org/)）。

> **警告** 如果您在安装 Git 时，PowerShell 中已经运行着 Claude Code，那么该窗口看不到新的 `git` 命令。请先关闭该窗口并打开一个新窗口再继续，否则插件安装会以“Git is missing”失败。

然后在 Claude Code 中运行：

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### 可选：Obsidian 中的第二大脑

这是一个独立的维基，位于任何项目之外，由 `second-brain-librarian` 代理维护。可复用的机制、经验以及套件自身的知识都会一次性写入其中，并在每个项目中被重新找到。在您为它提供文件夹之前，它是关闭的：跳过此步骤，套件仍然可以工作，但每张地图都会从零开始。[套件的思路](ch:how-the-kit-thinks)说明了它保存什么，以及助手如何使用它。

1. 在电脑上的任意位置（不要放在 UEFN 项目内）创建一个库，包含 `raw/`、`wiki/` 和 `output/` 文件夹，并将 `second-brain-template/CLAUDE.md` 复制到库的根目录。
2. 在终端中检查文件名（Windows 上用 `dir CLAUDE*`，其他系统用 `ls CLAUDE*`）。它必须恰好是 `CLAUDE.md`。
3. 将 `second-brain-template/wiki/kit/` 复制到库的 `wiki/` 文件夹中，并在 `wiki/index.md` 中为其添加一行。它将套件手册保存为维基页面，因此助手可以从第二大脑中回答“套件如何做到这一点？”。
4. 打开 `~/.claude/CLAUDE.md`，将库的完整路径设置为第 11 条规则中的“Second brain path”。从下一次会话开始，一个钩子会显示 `wiki/hot.md` 以及仍待摄取的原始来源数量，另一个钩子则会在库管理员写完每一页后运行免费检查（断开的链接、在 `raw/` 中找不到的引文）。

> **警告** 文件资源管理器会隐藏已知的扩展名，因此文件可能被保存为 `CLAUDE.MD.md`，而看起来与正确的名称完全相同。只有终端能告诉您真相。

### 可选：更简短的回复

第三方 `caveman` 插件能让 Claude 的回复大幅缩短，从而节省输出令牌。它不是套件的一部分，也不是必需的。套件自身的成本规则（廉价模型、小/中/大任务规模划分、历史记录修剪）已经完成了大部分节省工作。

## 第 2 阶段详解

在第一次会话之前，请在 UEFN 中打开该项目的 **Project Settings**，并启用 *Python Editor Scripting* 和 *UEFN MCP Toolsets*。这一设置针对每个项目，且不可跳过。

将 `project-template/` 的**内容**复制到项目的 `Content/` 文件夹中，在其中打开终端，启动 `claude`，并说：*Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* 随后，代理会：

1. 从 `Content/` 上一级文件夹中读取真实的项目名称，并将其写入 `CLAUDE.md`；
2. 检查 MCP 连接是否确实能从此文件夹得到响应；
3. 询问您项目是什么、它的类型以及任何约定；
4. 列出可用的 MCP 工具，并设置试玩后的钩子；
5. 检查 UEFN 中打开的项目是否正确；
6. 只有在此之后，才会运行 `project-bootstrap` 进行首次分析。

之后您可以保留 `SETUP-INSTRUCTIONS.md`；它不会造成任何损害。

> **注意** MCP 服务器始终提供**在 UEFN 中打开**的项目，而不是您启动 Claude 时所在的文件夹。请先在 UEFN 中打开项目，然后再开始会话。每个使用该服务器的代理在接触任何内容之前都会检查这一点。

## 更新项目

> **注意** 如果您在 **v1.108.3 之前**安装了套件，请手动更新一次：在会话中运行 `/kit-update --fetch`（或在仓库文件夹中运行 `update-my-profile.cmd`），然后打开新会话。较旧的套件从不查看 GitHub，因此它们无法自行找到新版本。从 v1.108.3 开始，会话开始时的后台检查（最多每 6 小时一次）会自行下载新版本，每个项目都会在下一次会话时跟进。要关闭它，请创建一个空文件 `~/.claude/kit-auto-update.off`。

简便的方法在[故障排除](ch:troubleshooting)中有说明：只要 `~/.claude/kit-template/` 存在，每次会话都会更新您打开的项目的套件文件。如果您希望手动操作，以下是规则。

**任何时候都可以安全覆盖：** `Claude/hooks/`（控制台、其服务器以及每个钩子）、`Claude/reference/`、`Claude/community/`、`Claude/SETUP-INSTRUCTIONS.md`，以及 `.claude/settings.json`（如果您编辑过钩子匹配器，请先比较差异）。

**绝不要覆盖：** `Claude/docs/`（SPEC、STATUS、ROADMAP、BUGS：项目的全部历史）、您的 `CLAUDE.md`，以及 `Claude/logs/`。它们是项目自身的数据。代理的每项目记忆完全位于该文件夹之外，无论如何都不会被触及。

更新之后，请对控制台标签页进行强制刷新。浏览器中可能仍保留旧页面。

## 在第二台电脑上使用项目

MCP 服务器的注册信息保存在每台电脑上，因此您在电脑 A 上设置的项目，第一次在电脑 B 上打开时不会显示任何 MCP 工具。这并不意味着它需要重新设置。在电脑 B 上做一次第 1 阶段即可；代理在发现服务器缺失时会自行注册它。

## Two files called settings.json

您的电脑上有两个名为 `.claude` 的文件夹，每个都有自己的 `settings.json`，它们绝不会被手动合并。

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| 位置 | 在您的用户文件夹中，每台电脑一个 | 在每个项目中，每个项目一个 |
| 由谁创建 | Claude Code 本身 | 套件，从 `project-template/` 复制而来 |
| 包含 | 您个人的偏好（主题、更新渠道） | 该项目的试玩后钩子和权限 |
| 怎么做 | 不要改动它 | 随 `project-template/` 的其余部分一起复制 |

Claude Code 会同时读取两者，并将项目的设置叠加在您的设置之上。
