# 简体中文版（zh-Hans）需要确认的地方

<p><em>机器翻译的确认说明。源版本 1.124.135。欢迎修正译文。</em></p>

## 已运行的检查

- `python tools/i18n_check.py --all`：174 个文件，0 个错误（PROVEN，本次运行）。
- `python tests/test_kit_config.py`：通过（PROVEN，本次运行）。
- 逆向翻译（由另一个模型译回英文，再比较事实、数字、否定和警告）：**未完成**。脚本共处理 28 个文件（不含生成的 mcp-tool-reference.md）。17 个已处理（其中 5 个翻译失败，NOFIT，见下文），11 个在后台处理被中止之前没有运行。
- 控制台在 3 种宽度下的布局检查（Playwright）：**未运行**。本环境未安装 Playwright。

## 逆向翻译的结果（机械比较，只是初步信号）

比较脚本 `local-evidence/compare_zhhans.py` 只检查数字、代码片段、否定词和警告词的数量，不能代替人工阅读。以下标为 DIFF 的文件需要人工复核：

- `README.md`：逆向翻译被截断（长度比 0.08），**无效**，需要重新运行。
- `console.review.json`、`messages.json`：数字一致；否定词和警告词数量略有差异。
- `docs/manual/commands.md`、`community.md`、`faq.md`、`from-idea-to-game.md`、`glossary.md`、`how-the-kit-thinks.md`、`install.md`、`fab-product-project.md`、`free-models.md`：否定词或警告词数量有差异，需要人工复核。
- `docs/manual/glossary.md`：英文原文中的数字 `100` 在逆向翻译中找不到，请确认译文中的百分比或数量。
- 脚本对 `fab-product-project.md`、`free-models.md`、`install.md` 的代码片段检查有误报（它把跨段落的反引号配对了）。这些段落的代码本身是逐字保留的。

以下文件**未比较**（逆向翻译失败，NOFIT）：`console.json`、`docs/manual/about.md`、`daily-work.md`、`epic-ai-megajam.md`、`quick-start.md`。另外 `the-console.md`、`troubleshooting.md`、`the-second-brain.md`、`uefn-map-project.md`、`welcome.md`、`your-team.md`、`mcp-engine.md`、`mcp-toolsets.md`、`skill-catalog.md`、`skills-and-lessons.md`、`spending-fewer-tokens-with-mcp.md` 没有可用的逆向翻译，因为后台处理在它们之前被中止。这些文件只通过了 `i18n_check`，没有经过语义比较。

## 关于钥匙（API key）、隐私、删除和付费的句子

确认优先。这些句子的意思一旦错了，就会影响用户的决定。

- `docs/manual/free-models.md`：API 密钥的说明（“长密码”的比喻）；密钥只保存在本机，只显示末尾 4 个字符；DeepSeek 和 ZenMux 是付费的，以及它们的计费方式；模型保活器只调用免费模型，绝不调用付费模型；“免费”是否属实的判断。
- `docs/manual/free-models.md`：`keys.env`、`mode-changes.jsonl` 的说明，其中“绝不包含密钥或提示词”。
- `docs/manual/faq.md`：“需要花钱吗？”，以及“是否需要 API 密钥”。
- `docs/manual/the-console.md`：文件不会被删除，被替换的文件会放进 `_to_delete`；“Delete everything”和“Delete this one”需要第二次点击确认；归档保留 30 天；`logs.keep_days` 为 7 天。
- `docs/manual/daily-work.md`：无法删除的文件会被暂存，而不是强行删除；只读的 Git 命令预先批准，所有写入、删除或发布的操作仍需询问。
- `docs/manual/how-the-kit-thinks.md`：“绝不删除任何东西”；撤销代价表（无法撤销的操作，如发布、删除、发送、金钱，只能由所有者决定）。
- `docs/manual/install.md`：删除已退役代理的步骤，和“35 个代理”的数字。
- `docs/manual/skill-catalog.md`：套件不会删除你自己添加的技能。
- `docs/manual/skills-and-lessons.md`：私人层 `local/`，以及只有经过泛化的模式才可以在隐私检查后分享。
- `docs/manual/community.md`：隐私检查；“不会删除任何内容”；公开前的审核。
- `docs/manual/fab-product-project.md`：GDPR 隐私规则；`***anonymized***` 的写法；Epic 创建的资产不会被修改。这是法律上的表述，请由懂法律的人确认，本译文不是法律建议。
- `docs/manual/the-second-brain.md`：请将私人文件、岛屿代码和密钥排除在 `raw/` 之外。
- `docs/manual/troubleshooting.md`：“`_to_delete`”的说明；在真实项目中删除内容总是需要同意。
- `docs/manual/mcp-engine.md`：实验室中的删除行为；`LAB_AGGRESSIVE=1`；证据只保存在本机。
- `docs/manual/spending-fewer-tokens-with-mcp.md`：节省令牌的数字（-94.8% 和 -98.9%）以及“未测量”的说明。
- `console.json`：`console.settings.pipeline.subagents.help`（付费工作者才会启动辅助代理）、`console.settings.pipeline.archive_retention_days.help`（归档在几天后被删除，从不删除你的文件）、`console.settings.budget.block_pct.help`（每周用量达到此值时暂停付费工作）。
- 译文中没有写入任何密钥的值，只描述了密钥的种类。

## 需要确认的决定（DECISION）

- **术语表没有中文列。** `i18n/glossary.json` 的 zh-Hans 列是空的，因此常用词按通用的中文译法处理。Verse、UEFN、MCP、Claude Code、工具名、技能名、命令名和文件名保持英文。
- **`mcp-tool-reference.md`（807 行）由脚本生成。** 脚本只替换固定的标签（标题行、两段引言、列名，以及 "no recipe" 和 "see mcp_map.py --find"）。工具名和参数名全部保持原样。它不是逐行人工翻译的。

## 其他观察（未修改）

- `i18n/ja/docs/manual/*.md` 的页眉链接写的是 `../../../docs/manual/...`，从 `i18n/ja/docs/manual/` 出发解析后指向 `i18n/docs/`，很可能是一个失效链接。本次没有修改 ja 版，请单独确认。
- 控制台布局检查未运行（见上文）。

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, daily-work, install, troubleshooting, the-console; console.review.json and about 160 keys of console.json (messages.json not read).

Translated in pkg-982, written by the reviewer and read by nobody else: the English passages left in free-models, fab-product-project, how-the-kit-thinks and the your-team table.

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), a native speaker. Fonts: checked on 2026-12-24 on one Windows PC, headless Edge, with sample strings of console.review.json in the Review page's font stack: every character shows. The manual pages and other systems were not looked at. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## 与当前英文同步（2026-12-29）

- 修改处：README.md（配方徽章、工具状态、配方表格行、v1.128.17 条目）、install.md（新增“更新会添加保护规则”一节）、epic-ai-megajam.md、fab-product-project.md、how-the-kit-thinks.md（配方证明的措辞）、messages.json（原为英文的提示信息）。
- 其余过期文件只对照英文改动部分做了抽查，内容已一致，只更新了 srcsha。
- 复核方式：由同一模型把新写的段落逐段回译成英文，比较事实、数字、否定和警告；不是独立审校，也没有母语者阅读。修正了两处：collect_mcp_evidence 消息中插入的英文动词使句子不通顺；epic-ai-megajam.md 中措辞重复。
- messages.json 中纯键值形式的指标行和仅为 [标签] 前缀的字符串有意保留英文。套件代码插入到 %s 的英文词仍会以英文显示。
