<!-- i18n: lang=zh-Hans source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/faq.md">docs/manual/faq.md</a>。</em></p>

# 常见问题

## 套件会修改我的地图吗？

只有当您请求 coder 进行更改时才会，而且只通过编辑器自身的工具进行。套件还会写入它自己的文件：`Claude/docs/` 中的文档、`Claude/logs/` 中的日志，以及它在 `Claude/hooks/` 中管理的文件。

## 它需要花钱吗？

套件是免费的（MIT 许可证）。您需要为 Claude 本身付费，与平时一样。套件会尽量降低这部分费用：检查和辅助任务使用更便宜的模型，控制任务规模，并修剪历史记录。[团队章节](ch:your-team)列出了每个代理使用的模型。

## 我需要 Obsidian、API 密钥或 Discord 账号吗？

这三项都不需要。第二大脑是可选的；社区策展代理的分类器需要一个可选的 API 密钥，而套件在没有它的情况下也能工作；Discord 只是回答问题的地方。

## 我可以在多张地图上使用它吗？

可以，这正是它的设计目的。第 1 阶段做一次，第 2 阶段对每个项目各做一次。套件所学到的关于类型的知识会在您的所有地图之间共享；每张地图的私人笔记则保留在该地图内部。

## 有什么内容会离开我的电脑？

什么都不会，除非您开启社区分享，并在看到确切文本后对某条经验按下“贡献”。地图名称、代码、蓝图和笔记从不会离开。参见[社区](ch:community)。

## 它能在 macOS 或 Linux 上使用吗？

本手册中的命令首先针对 Windows 给出，因为 UEFN 在那里运行。套件的脚本是 Python 和 shell，控制台服务器同时提供 Python 和 PowerShell 两种版本。

## Claude 说它无法在 UEFN 中看到我的项目。

MCP 服务器提供的是 UEFN 中当前打开的项目。请先打开正确的项目，然后查看 [Claude 失去与 UEFN 的连接](ch:troubleshooting#claude-loses-uefn)。

## 控制台是空的。

请通过 `http://127.0.0.1:8765/` 打开它，而不是作为文件打开。如果顶部的圆点是红色的，请参见[控制台显示红色状态](ch:troubleshooting#the-console-shows-a-red-status)。

## “最新动态”是空的。

请参见[“最新动态”页面为空](ch:troubleshooting#the-what-s-new-page-is-empty)。

## 我如何更新？

在会话中运行 `/kit-update --fetch`，然后打开一个新会话。参见[故障排除](ch:troubleshooting)。

## 我可以更改某个代理吗？

可以。在项目的 `.claude/agents/` 文件夹中放入一个同名的代理。它只会在该项目中覆盖用户级别的代理。

## 我在哪里报告错误或请求新功能？

在 [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) 上提交 Issue，或在 [Discord](https://discord.gg/WXF9UgzvRX) 上提问。

## 这是官方的吗？

不是。本套件与 Epic Games 无关联。Fortnite 和 UEFN 是 Epic Games 的商标。
