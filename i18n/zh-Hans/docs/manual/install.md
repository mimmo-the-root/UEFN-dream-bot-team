<!-- i18n: lang=zh-Hans source=docs/manual/install.md reviewed=no srcsha=cf5932ad5bb4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 完整安装

[快速入门](ch:quick-start) 是快捷路径。本章补充了它省略的内容：Unreal Engine 技能插件、升级旧安装、可选的额外内容、首次会话的操作，以及如何在不丢失任何内容的情况下更新项目。

## 两个阶段，两个文件夹

阶段混淆是最常见的困惑来源，请牢记此表。

| | 阶段 1：环境 | 阶段 2：项目 |
|---|---|---|
| 频率 | 每台计算机一次 | 每个 UEFN 项目一次 |
| 您从以下位置启动 `claude` | UEFN **安装**文件夹（Windows 通常为 `C:\Program Files\Epic Games\Fortnite`） | 项目自己的 `Content/` 文件夹 |
| 它的作用 | 启动 MCP 服务器并在 Claude 中注册 | 安装项目脚手架并将其连接到该项目 |

## 阶段 1 详解

[快速入门](ch:quick-start) 的步骤（`.mcp.json` 文件、*Auto Start Server*、复制代理和技能、注册服务器）即为阶段 1。以下内容为它未重复的部分。

### 检查服务器是否在监听

默认端口为 8000。Windows 上运行 `netstat -ano | findstr :8000`；macOS 或 Linux 上运行 `lsof -i :8000`。出现标明端口正在监听的行表示成功。没有任何输出表示未成功：检查 `.mcp.json` 是否在正确的文件夹中，UEFN 是否在创建文件后 **重新启动**，以及 *Auto Start Server* 是否真的开启。

### 从旧套件升级：删除已退役的代理

将 `user-level-agents/` 复制到 `~/.claude/agents/` 只会添加或替换文件。请不要复制 `mcp-build.md`、`mcp-level.md` 和 `mcp-material-vfx.md`：它们仅用于探索实验室。套件已重命名或退役的代理仍会留在磁盘上，并可能因习惯被调用。控制台中它会显示为不在名册中的代理。在复制新版本之前，将文件列表与 `~/.claude/agents/` 中的内容进行比较，删除所有不在 [Your team](ch:your-team) 中列出的 35 个代理之一的文件。

### 安装 Anthropic 的 Unreal Engine 技能插件

这是 Anthropic 维护的独立插件，补充本套件。它需要您电脑上安装 Git（Windows 上使用 [Git for Windows](https://gitforwindows.org/)）。

> **Warning** 如果在安装 Git 时 Claude Code 已经在 PowerShell 中运行，该窗口看不到新的 `git` 命令。请关闭该窗口并打开新窗口后再继续，否则插件安装会因 “Git is missing” 而失败。

然后在 Claude Code 中运行：

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### 可选：在 Obsidian 中建立第二大脑

这是一个独立的 wiki，位于任何项目之外，由 `second-brain-librarian` 代理维护。可复用的机制、课程以及套件自己的知识写入一次后，可在每个项目中再次使用。它默认关闭，直至您指定文件夹：跳过此步骤套件仍能工作，但每张地图都会从零开始。[套件的思考方式](ch:how-the-kit-thinks) 解释了其存储内容以及助手如何使用。

1. 在电脑任意位置（不要在 UEFN 项目内）创建一个包含 `raw/`、`wiki/` 和 `output/` 文件夹的金库，并将 `second-brain-template/CLAUDE.md` 复制到金库根目录。  
2. 在终端中检查文件名（Windows 上 `dir CLAUDE*`，其他系统上 `ls CLAUDE*`），必须严格为 `CLAUDE.md`。  
3. 将 `second-brain-template/wiki/kit/` 复制到金库的 `wiki/` 文件夹，并在 `wiki/index.md` 中为其添加一行。它以 wiki 页面形式保存套件手册，以便助手能够从第二大脑回答 “套件是如何做到的？”  
4. 打开 `~/.claude/CLAUDE.md`，在规则 11 中将金库的完整路径设为 “Second brain path”。从下一个会话起，一个钩子会打印 `wiki/hot.md` 以及仍待摄取的原始来源数量，另一个会在每页图书管理员写完后运行免费检查（断链、在 `raw/` 中未找到的引用）。

> **Warning** 文件资源管理器会隐藏已知扩展名，因此文件可能被保存为 `CLAUDE.MD.md` 而看起来与正确名称相同。只有终端能告诉您真实情况。

### 可选：更短的回复

第三方 `caveman` 插件可让 Claude 的回复大幅缩短并节省输出令牌。它不是套件的一部分，也不是必需的。套件自身的费用规则（廉价模型、小/中/大任务尺寸、历史裁剪）已经实现了大部分节省。

## 阶段 2 详解

在首次会话之前，于 UEFN 中打开本项目的 **Project Settings**，并启用 *Python Editor Scripting* 和 *UEFN MCP Toolsets*。此设置为项目专属，不能跳过。

将 `project-template/` 的 **内容** 复制到项目的 `Content/` 文件夹中，在该文件夹打开终端，启动 `claude` 并说：*Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* 代理随后：

1. 从 `Content/` 上层文件夹读取真实项目名称并写入 `CLAUDE.md`；  
2. 检查 从该文件夹发起的 MCP 连接是否真的有响应；  
3. 询问项目是什么、其类型以及任何约定；  
4. 列出可用的 MCP 工具并设置 post‑playtest 钩子；  
5. 检查 UEFN 中打开的项目是否为正确的项目；  
6. 仅在上述全部完成后运行 `project-bootstrap` 进行首次分析。

会后您可以保留 `SETUP-INSTRUCTIONS.md`，它不会产生任何影响。

> **Note** MCP 服务器始终服务于 **在 UEFN 中打开的项目**，而不是您启动 Claude 时所在的文件夹。请先在 UEFN 中打开项目，再启动会话。每个使用服务器的代理都会在操作前检查此点。

## 更新项目

> **Note** 如果您在 **v1.108.3 之前** 安装了套件，请手动更新一次：在会话中运行 `/kit-update --fetch`（或在仓库文件夹中运行 `update-my-profile.cmd`），随后打开新会话。旧套件从不检查 GitHub，因而无法自行获取新版本。从 v1.108.3 起，后台检查会在会话启动时（最多每 6 小时）自行下载新发布，所有项目在下次会话时自动跟随。若要关闭此功能，创建空文件 `~/.claude/kit-auto-update.off`。

简便方法已在 [故障排查](ch:troubleshooting) 中说明：只要保留 `~/.claude/kit-template/`，每次会话都会更新您打开的项目的套件文件。若您偏好手动操作，请遵循以下规则。

**随时安全覆盖：** `Claude/hooks/`（控制台、其服务器及所有钩子）、`Claude/reference/`、`Claude/community/`、`Claude/SETUP-INSTRUCTIONS.md`，以及 `.claude/settings.json`（如果您编辑过钩子匹配器，请先对比差异）。

**绝不复制覆盖：** `Claude/docs/`（SPEC、STATUS、ROADMAP、BUGS：项目的完整历史）、您的 `CLAUDE.md`，以及 `Claude/logs/`。它们属于项目的自身数据。代理的每项目记忆位于文件夹之外，亦不会受到影响。

更新后，请在控制台标签页中强制刷新。旧页面可能仍保留在浏览器中。

### 更新会添加保护规则

自 v1.124.157 起，套件更新还会向项目的 `.claude/settings.json` 中的 `permissions.deny` 添加保护规则。deny 规则指不允许 Claude 做的事。该列表位于模板的套件文件 `Claude/config/protection-rules.json` 中，目前只有一条规则：`Edit(tests/acceptance/**)`，因此 Claude 不能编辑 `tests/acceptance/` 中的文件（即判定工作是否完成的检查）。新安装会获得同样的规则。

- 只添加 deny 规则。更新绝不添加 allow 或 ask 规则，也绝不删除或重新排序您的规则。
- 原文件会先保存到 `Claude/logs/kit-backup/` 下。
- 会话开始时的消息会列出每一条新增规则的名称。
- 如果您删除了某条规则，它不会被再次添加。项目将此记录在 `Claude/config/kit-protection-state.json` 中；请保留该文件。

## 在第二台电脑上使用同一项目

MCP 服务器的注册信息按电脑存储，因此您在电脑 A 上设置的项目在电脑 B 上首次打开时不会显示 MCP 工具。这并不意味着需要重新设置。请在电脑 B 上执行一次阶段 1；当代理发现缺失时会自行注册服务器。

## 两个名为 settings.json 的文件

您的电脑有两个 `.claude` 文件夹，各自拥有独立的 `settings.json`，且永不手动合并。

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| 所在位置 | 您的用户文件夹中，每台电脑一个 | 每个项目中，每个项目一个 |
| 生成者 | Claude Code 本身 | 套件，从 `project-template/` 复制 |
| 内容 | 您的个人偏好（主题、更新渠道） | 该项目的 post‑playtest 钩子和权限 |
| 处理方式 | 请勿触碰 | 请随 `project-template/` 一并复制 |

Claude Code 会读取两者，并将项目的设置层叠在您的个人设置之上。
