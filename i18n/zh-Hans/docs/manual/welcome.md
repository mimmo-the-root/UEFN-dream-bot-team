<!-- i18n: lang=zh-Hans source=docs/manual/welcome.md reviewed=no srcsha=ef272dc5da78 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 什么是这个工具包

一个由 35 个 AI agent 组成的团队，用于你的 UEFN 地图；一个用来观察它们工作的控制台；以及一个会从你构建的每一张地图中学习的工具包。

Dream Bot Team 是一套为 UEFN（Unreal Editor for Fortnite）打造的 [Claude Code](https://claude.com/claude-code) 配置。它不是由一个助手承担所有工作，而是让你得到一些每个只负责一项狭窄任务的专家：一个编写 Verse 代码，其他人检查它，一个保持你的计划和文档准确，发布前给出通过或不通过的结论。它由一位同时策划约 50 个岛屿的创作者打造，目的是防止这些岛屿混在一起。

## 它为你做什么

- **以安全的循环编写和修复 Verse 代码。** 编码 agent 遵循编译并修复的循环，两个独立审阅者在每项任务被视为完成前都会检查它。
- **保持计划。** 每项更改都来自 `Claude/docs/ROADMAP.md` 中的一项任务。编写代码的 agent 不会自行决定打开或关闭任务。
- **每次玩测试后自动发现回归，** 并更新你的文档。
- **从你的地图中学习。** 它会读取你的 Verse 代码、你的文档和你的设备，并为你的类型提出教训。你会批准它们。参见 [Skills and lessons](ch:skills-and-lessons)。
- **向你展示正在发生的事情。** 一个本地控制台会在 agent 工作时点亮它。参见 [The console](ch:the-console)。
- **帮助地图被找到，** 通过八项成长技能，处理标题、缩略图、宣传片、发布计划和补丁说明。

## 它不做什么

- 它不替换 UEFN 或 Claude Code。它在 Claude Code 内运行，位于你项目 `Content/` 文件夹中打开的终端里。
- 它不会自行向任何人发送任何东西。向社区分享教训默认启用，但在你按下按钮之前不会有任何内容离开，而且只有教训。参见 [Community](ch:community)。
- 每一个真正的更改仍然必须经过你。控制台明确说明：*every real change still waits on you*。

> **注意** 该工具包免费且开源，许可证为 MIT 许可证。它与 Epic Games 无关。

## 你需要什么

- 已安装 UEFN，并且有你希望工作的项目。
- 已登录的 Claude Code。
- Python 3，控制台服务器和学习脚本使用它。Windows 是主要平台；`.sh` 版本的钩子适用于 macOS 和 Linux。

准备好了吗？请前往 [quick start](ch:quick-start)。
