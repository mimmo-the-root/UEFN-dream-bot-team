<!-- i18n: lang=zh-Hans source=docs/manual/welcome.md reviewed=no srcsha=1dab45037533 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/welcome.md">docs/manual/welcome.md</a>。</em></p>

# 本套件是什么

一支由 35 个 AI 代理组成的团队，服务于您的 UEFN 地图；一个用于观察它们工作的控制台；以及一个能从您构建的每张地图中学习的套件。

Dream Bot Team 是为 UEFN（Unreal Editor for Fortnite）准备的 [Claude Code](https://claude.com/claude-code) 配置方案。您得到的不是一个包揽一切的助手，而是各司其职的专家：一个编写 Verse 代码，其他人检查它；一个维护您的计划和文档的诚实性；一个在发布之前给出“通过”或“不通过”的判定。它由一位同时管理约 50 座岛屿的创作者开发，以避免它们混淆。

## 它为您做什么

- **在安全的循环中编写和修复 Verse 代码。** coder 代理遵循编译-修复的循环，并且两名相互独立的审查员会在每项任务被视为完成之前进行检查。
- **维护计划。** 每项更改都始于 `Claude/docs/ROADMAP.md` 中的一项任务。编写代码的代理从不会仅凭自己的判断开立或关闭任务。
- **在每次试玩之后自动发现回归问题，**并更新您的文档。
- **从您的地图中学习。** 它读取您的 Verse 代码、文档和设备，并为您的类型提出经验。由您批准。参见[技能与经验](ch:skills-and-lessons)。
- **向您展示正在发生的事情。** 一个本地控制台会在每个代理工作时将其点亮。参见[控制台](ch:the-console)。
- **帮助地图被发现，** 提供八项增长技能，涵盖标题、缩略图、预告片、发布计划和补丁说明。

## 它不做什么

- 它不会取代 UEFN 或 Claude Code。它在 Claude Code 中运行，即在您项目的 `Content/` 文件夹中打开的终端里。
- 它不会自行向任何人发送任何内容。与社区分享经验默认是开启的，但在您按下按钮之前不会发出任何内容，且只限经验，并且只有在您按下按钮之后。参见[社区](ch:community)。
- 每项真正的更改都仍然需要您来确认。控制台会明确说明：*every real change still waits on you*。

> **注意** 本套件是免费的开源软件，依据 MIT 许可证发布。它与 Epic Games 没有关联。

## 您需要什么

- 已安装 UEFN，并且有您想要处理的项目。
- 已登录的 Claude Code。
- Python 3，供控制台服务器和学习脚本使用。Windows 是主要平台；钩子也提供 macOS 和 Linux 上的 `.sh` 版本。

准备好了吗？请前往[快速入门](ch:quick-start)。
