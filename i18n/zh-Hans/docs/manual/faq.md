<!-- i18n: lang=zh-Hans source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 常见问题解答

## 我的地图会被这个工具包修改吗？

只有当你要求程序员（coder）进行修改，并且只通过编辑器自带的工具时才会发生。这个工具包也会写入自己的文件：`Claude/docs/` 中的文档、`Claude/logs/` 中的日志，以及它管理的 `Claude/hooks/` 中的文件。

## 它需要付费吗？

这个工具包是免费的（MIT 许可证）。你正常支付 Claude 本身的费用。这个工具包会努力把费用保持在较低水平：为检查和辅助任务使用更便宜的模型、按任务大小分级，以及历史记录裁剪。[团队章节](ch:your-team)列出了每个代理运行哪些模型。

## 我需要 Obsidian、API 密钥或 Discord 账号吗？

三者都不需要。第二个大脑是可选的，社区管理者的分类器需要一个可选的 API 密钥，而工具包可以在没有它的情况下运行，Discord 只是获得问题答案的地方。

## 我可以在多个地图上使用它吗？

可以，这正是它的设计目的。只做一次第 1 阶段，为每个项目做第 2 阶段。这个工具包关于类型的一切学习会在你的地图之间共享；每个地图的私密笔记只保存在该地图内部。

## 什么会离开我的计算机？

什么都不会，除非你开启社区共享并在看到确切文本后在某条经验上点击 Contribute。地图名称、代码、蓝图和笔记永远不会离开。参见 [社区](ch:community)。

## 它在 macOS 或 Linux 上能用吗？

本手册中的命令首先按 Windows 给出，因为 UEFN 就运行在那里。工具包的脚本是 Python 和 shell，控制台服务器既有 Python 也有 PowerShell。

## Claude 说它看不到 UEFN 中的我的项目。

MCP 服务器服务于 UEFN 中打开的项目。先打开正确的项目，然后查看 [Claude 丢失 UEFN](ch:troubleshooting#claude-loses-uefn)。

## 控制台是空的。

以 `http://127.0.0.1:8765/` 打开它，而不是作为文件。如果顶部的点是红色的，请参见 [控制台显示红色状态](ch:troubleshooting#the-console-shows-a-red-status)。

## “What's new”是空的。

参见 [“What's new”页面是空的](ch:troubleshooting#the-what-s-new-page-is-empty)。

## 我该如何更新？

在会话中运行 `/kit-update --fetch`，然后打开一个新会话。参见 [Troubleshooting](ch:troubleshooting)。

## 我可以更改代理吗？

可以。将同名的代理放入项目的 `.claude/agents/` 文件夹中。它只在该项目中覆盖用户级别的那个。

## 我应该在哪里报告错误或请求功能？

在 [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) 上提交问题，或在 [Discord](https://discord.gg/WXF9UgzvRX) 上询问。

## 这是官方的吗？

不是。这个工具包与 Epic Games 没有关联。Fortnite 和 UEFN 是 Epic Games 的商标。
