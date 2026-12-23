<!-- i18n: lang=zh-Hans source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 免费模型与 24/7 服务

Dream Router 是一款运行于你 PC 上的小程序，可让 Cod 使用免费的 AI 模型：全天候使用，或只在你的 Claude 计划用尽时使用。它会随 Cod 自动启动和停止；如果停止，守护进程会重新启动它。

## 四种模式

在控制台页面的 **Models** 中选择一种。它适用于下一个 Cod 启动方式无论如何启动 Cod 时。

| 模式 | 发生了什么 | 你的 Claude 计划 |
|---|---|---|
| **Mixed (plan then free)**（默认） | Cod 使用你的计划；达到上限后，在同一会话中切换到免费模型。Tier 3 任务会等待（被暂停） | 优先使用；路由器会原样传递 Claude Code 自己的请求和登录信息给 Claude |
| **Paid (plan)** | 仅使用你的 Claude 计划；不使用免费模型 | 始终使用 |
| **Safe** | 在免费模型上工作；仅安全检查使用你的计划，否则使用本地判定 | 仅用于安全检查 |
| **Free** | 仅使用免费模型 | 永不使用 |

**所选模式会保持不变（1.124.97）。** 路由器会将最后一个有效模式保存在 `routing.json` 旁边的 `last-mode.json` 中。如果 `routing.json` 缺失、为空、写入一半或短暂忙碌，或者路由器重启，你的选择模式会保持不变；只有全新安装才以默认值开始。每次模式更改和每次回退都会各占一行写入路由器文件夹中的 `mode-changes.jsonl`（时间、旧值、新值、原因、请求者；从不会包含密钥或提示）。

路由器会将所选模式写入你 Claude Code 设置的 `env` 中（`%USERPROFILE%\.claude\settings.json`）：只包含它所需的值，副本保存在 `settings.json.dream-router.bak` 中，而你自行设置的内容保持不动。

Mixed (plan then free) 会通过你 PC 上的一个程序传递你计划的登录信息。Claude 的计划条款限制其凭证在 Anthropic 应用之外的使用：这个选择由你自行决定。

## 你需要什么

1. 在几个提供商处免费注册账户。每个账户都会给你一个 **API key**：路由器用它来调用其免费模型的长密码。无需订阅，无需银行卡。

| 提供商 | 获取密钥的位置 | 注意事项 |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | 密钥以 `AIza` 开头；每日配额 |
| Z.ai | https://z.ai/manage-apikey/apikey-list | 仅使用免费的 GLM Flash 模型 |
| NVIDIA | https://build.nvidia.com/settings/api-keys | 密钥以 `nvapi-` 开头；免费用途仅供评估；大请求较慢 |
| OpenRouter | https://openrouter.ai/keys | `:free` 模型，每天 50 次请求 |
| Kilo Gateway | 无需密钥 | 免费模型；提示词可能被记录 |
| LLM7.io | https://dash.llm7.io（免费 token，2026 年起需要） | |
| DeepSeek（付费，便宜） | https://platform.deepseek.com/api_keys | 不是免费的：每百万输入 token 约 0.30 USD；不在免费链中，因此免费模式永远不会使用它 |
| Groq | https://console.groq.com/keys | 仅小请求适合其免费限额 |
| Ollama Cloud | https://ollama.com/settings/keys | 顺序排在最后：我们的测试中，其免费计划对每个模型都回复“添加信用” |
| Cohere | https://dashboard.cohere.com/api-keys | 试用密钥：每分钟约 20 次请求、每月 1,000 次；仅 Command 模型 |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | 仅需 token（账户会自动找到）；`ACCOUNT_ID:TOKEN` 也可使用 |
| api.airforce | https://api.airforce/ | 仅其 `:free` 模型 |
| OrcaRouter | https://www.orcarouter.ai/ | 仅 `orcarouter/free` |
| ZenMux（付费） | https://zenmux.ai | 按 token 计费；不在免费链中，与 DeepSeek 类似 |

2. 运行 `update-my-profile.cmd` 一次（以及每次套件更新后），这样路由器就会进入你的配置文件。

## 开始使用

无需手动启动：Cod 启动时，套件会启动路由器的 **guardian**，它会启动路由器、在停止时重新启动，并在更新后替换旧版本。当你关闭最后一个 Cod 会话时，路由器也会停止。`dream-router.cmd`（位于 `%USERPROFILE%\.claude\hooks`）会在你需要时通过手动重新启动它。

打开控制台，进入 **Models** 页面，将每个密钥粘贴到相应框中并按下 **Save**（密钥仅保存在这台 PC 上，位置为 `%USERPROFILE%\.dream-router\keys.env`，显示最后 4 个字符）。路由器在启动时、每 30 分钟以及你保存密钥后都会测试每个密钥；**Test keys** 会立即测试它们。提供商的状态为绿色表示密钥有效，灰色表示正在检查中，红色并附上原因表示无效。
## The Models page

- **Free models**: switches the router on or off. **How Cod works**: the four modes above.
- **Providers and keys**: which providers are ready, paused (and when they come back) or not working, the model each one uses, and the key boxes. **Kilo Gateway is always the first card** (the model counts of every card are over the models the provider lists now: working, not working and untested add up to the number listed; a model that left the list is not counted), with a cyan border and the label "No key needed - start here": it works without a key and its free models are found automatically; while no other provider has a key, the card also says "Add a provider key to unlock more models."
- **Models used in the last 72 hours** (8 per page): each model appears as it works, with a bar of its tokens, the most used first. Your plan shows as `claude-plan`. If the list stays empty although Cod ran, the router's `usage-72h.json` may be damaged (after a power cut): from 1.124.85 the router keeps it aside as `usage-72h.json.bad-<time>` and starts a new one by itself (restart the router once to load this).
- **Where the tokens go**: for every Claude Code request, how much is instructions, tools and conversation, and for the last request how many UEFN tools were sent and which ones tool search loaded.
- **Last errors**: which provider and model failed, the provider's own message and how big the request was.
- **Model health** (1.124.60): a table with one row per free model: working, failing or not tested yet, why it failed (limit reached, not free, gone, server trouble, too slow), when it is tested next and how often it answered well. **Test keys** records its results here too. A model that turned out to be paid is marked permanent and is never tried again.
- **The totals** (1.124.120): the chips above the table add up to the number of models offered in the top line: working + failing + paid + needs key + untested. Only what the shown providers list today is counted (old records stay on disk); a listed model never tested counts as untested. **Tests overdue** says how many wait for the keeper, which makes a limited number of calls a day.

A small helper, the **model keeper**, checks the free models slowly in the background, one at a time, with spacing between providers. It refuses a paid or unknown-price model before any request is made, so the check never costs money. The list of allowed free providers (addresses and prices) lives in a catalog file. When the team sends work to a free model, it picks one that is healthy and spreads parallel jobs over different providers so they do not all hit the same limit.

### The keeper runs by itself (1.124.77)

The **Keeper** switch at the top of *Providers and keys* turns the model keeper on or off. It is **on by default**, in every router mode (free, mixed and paid), and it uses free models only. When it is on, a small separate process (`python tools/model_keeper.py loop --lab <Claude folder>`) checks one free model every 10 minutes, with nothing else: no package, no pipeline, no work, so it keeps running when the pipeline is stopped. The line next to the switch says if it is running, when it last ran, when it runs next and how many calls it made today out of 100.

What it will never do: call a paid provider or a model that is not free (`is_free` and the paid-provider list decide before any request), make more than 100 calls a day (the number is in the code; the command can only lower it), call the same provider twice within 2 minutes, or keep calling a provider that has stopped answering. It does not wait for your agents to be idle. It runs in every router mode (paid, mixed, free), because it only ever calls free models, and it ignores `Claude/STOP`, which belongs to the pipeline: only `Claude/KEEPER-STOP` stops it (the switch creates and removes that file). On start it also clears the entries of `lockout.json` and `pauses.json` whose time has already passed. One keeper at a time runs for a project (a lock file in `Claude/logs`).

**To turn it off:** press the Keeper switch on the Models page, or create the file `Claude/KEEPER-STOP` (it stops the loop within seconds; delete the file and it starts again at the next session start). **What it costs:** nothing; it makes free probes only, one round every 10 minutes and at most 100 calls a day. The keeper is **on by default** (1.124.79): a project without the setting counts as on, and only an explicit `false` (the switch off) or `Claude/KEEPER-STOP` stops it. The switch is saved as `model_keeper.enabled` in `Claude/config/kit-settings.json`. At every session start `ensure-keeper.ps1` starts the loop. It finds the script in `~/.claude/kit-template/tools`, where `update-my-profile.cmd` puts `model_keeper.py` and the modules it needs; `model_keeper.script` is only for a custom location.

**It finds free models by itself** (1.124.81): once a day, and at start when nothing works, the keeper reads each usable provider's model list (Kilo needs no key; the others once their key is in `keys.env`, and a key you add is picked up on the next round). It reads the list only, never calls a model for this, and keeps the cap of 100 calls a day. A model is added as "never tested" only if it is free (price zero, a `:free` name, or a free rule in the catalog) and the list says it answers in text only. If a list does not say what a model produces, the model is left out. A model whose list contradicts itself (price zero but marked not free, or the reverse) is left out too, unless its name ends in `:free` or the catalog has a free rule for it. The Models page shows "Discovering free models: X of Y checked, Z working", and "Add a provider key to find more" when you have no key yet.

**Which model it tries next** (1.124.79): first the ones never tested, then working ones to refresh (oldest first), then failed ones. A model found by the sweep is called at its provider's address like any catalog model. A failed model waits 1 hour, doubled at each failure in a row, up to 24 hours. A model that answers "not found" (404 or 410) three times in a row is set aside until the sweep lists it again. **Free or paid** is worked out each time from the catalog and the provider's own listing, never from a saved flag; a model with no price information is unknown and is not called.

**The free chain** (1.124.77): DeepSeek and ZenMux (pay per token) are no longer in the router's chain of free providers and the free modes never use them; they stay defined for the paid mode. The chain is now the twelve free providers.
## 路由器如何节省 token 并让 Cod 保持运行

- **当每个免费模型同时忙碌时**（所有配额已使用一段时间），路由器不会放弃：它会保留请求，并每 3 分钟重新尝试每个提供商（当某个提供商的暂停结束时得更早）。如果 Claude Code 在自身重试后仍然放弃，一个钩子会每 3 分钟向会话输入一条短的“继续”，直到有模型响应：Cod 不会停下来等你。
- **固定模型仅是第一选择。** 固定到某个模型的任务（`--model dream:provider/model`）在该模型暂停或失败时会转移到下一个免费模型，且永远不会转移到付费模型。要只使用固定模型而不使用其他模型，请在 `routing.json` 中设置 `"pin_strict": true`。
- **因模型忙碌而停止的任务会重试。** 管道会等待 2、4、8 … 最多 30 分钟，然后再次启动同一任务；这些尝试不计入该任务的次数。
- 当提供商达到限额、变慢或拒绝请求时，路由器会自动转到下一个提供商。对你的账户不可用的模型会被暂停 6 小时，即使跨重启也是如此。
- **混合（先计划后免费）** 会通过你 PC 上的程序发送你计划的登录凭证。Claude 的计划条款限制其凭证在 Anthropic 应用外的使用：这个选择由你决定。
- 发往免费模型的工具输出以相同的方式每次都被缩减：颜色和重复行被移除，非常长的输出保留开头和结尾，并附上一条说明。你的计划上的请求会原样通过，因此 Claude 的提示缓存仍能工作。
- **清理旧工具结果**（默认开启）：在长对话中，路由器会用一条一行说明（工具名称和被截断的量）替换早于最后 5 条的工具结果，并只保留出现两次的长文本的最后一份副本。你写的内容永远不会被触碰，最近的工作保持完整。模型页面会显示节省了多少。
- UEFN 工具可用于免费模型：路由器按 Claude 的方式加载它们，仅当工具搜索请求它们时才加载，并缩短免费提供商无法接受的工具名称（64 个字符），然后返回真实名称。
- **分散负载**（默认开启）：最近 30 分钟内响应过的提供商轮流处理，因此没有单个免费配额会先用尽。关闭后，最后响应的提供商会优先尝试。挂起或已用完每日配额的提供商会被独留 10 分钟（跨重启记住）；连续两次挂起的模型会被暂停 30 分钟。
- 自动权限模式可在免费模型上工作：其安全检查会作为普通请求通过路由器发送。该检查会为每个操作重新发送整个会话（约 45k token）：通过 **免费模型上的安全检查：Short**（默认值）时，路由器只发送你的消息和会话的最近部分，只是很小一部分 token。Full 会发送一切，就像 Claude 那样。
- **免费模型上的接受编辑**（默认关闭）：使用 Free 模式时，Cod 以接受编辑的权限模式启动，因此安全检查根本不会运行，但 Cod 在每个尚未允许的命令之前会询问。关闭后，Cod 保持自动模式，安全检查以短形式发送。你离开 Free 模式时，自己的权限模式会恢复。

## 何时使用你的 Claude 计划

你无需输入自己已使用多少计划。路由器会记录计划自身回答所说的内容（`plan-state.json` 位于路由器文件夹中）：当达到限制时，它会保留确切的重置时间，之后时间到了，下一个真实请求会再次尝试该计划。不会发出探测调用。只有当计划的回答包含使用百分比时才会显示，并且在窗口重置时或一天后会忘记。什么都不知道时，由模式决定。

| 模式 | 计划使用时 |
|---|---|
| Free | 永不 |
| Safe | 仅用于安全检查 |
| Mixed (plan then free) | 当计划未被停止且其报告的使用量低于设置中的阻塞百分比（默认 95%，除非更改）时 |
| Paid (plan) | 总是；计划自身的拒绝即为停止 |

模型页面会显示模式、计划的状态和使用量、它们的来源、它们的年龄以及谁服务了最后一次请求。旧的 `weekly_used_pct` 设置或手写的 `budget.json` 会被忽略。

## 大任务：小块

长对话会在每次请求时重新读取整个对话，而这大部分是 token（在免费模型上还包括分钟数）。对于大任务，请使用 `/pieces <task>`（agent `piece-orchestrator`）：任务会被切成 2-6 个小块，每个块在一个新的短会话中运行，该会话只获得其说明和之前块的笔记。当一个块失败时，说明它太大：它会再次被切成更小的块（最多 3 层）。仍然失败的块会依次在至少 10 个其他免费模型上尝试，只有之后才会跳过；下一步会告知并围绕它工作。运行不会因失败而停止，并会尽可能完成多个块（`python Claude/hooks/pieces.py status <task>` 会显示树）。只读取关卡的 UEFN 工具会在不询问权限的情况下运行，因此无人值守的会话不会在那里停止；更改地图的工具仍会询问。

## 期待什么

免费模型在 Verse 和编辑器工具方面不如 Claude 强：期待更多修正轮次。套件的审查员和规则“同样失败两次：停止并询问”保持开启。免费提供商可能使用你发送的内容来训练其模型。免费配额会在一天中用完：当只有少数密钥时，Cod 可能发现每个提供商都有一段时间暂停。

## 模型历史

路由器会记录它使用的每个免费模型的每日历史，并在第二大脑中生成每周摘要页面。

### 每日 JSONL 文件

- **位置**：`%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl`（每个月一个文件）
- **写入**：午夜后的第一次请求时，以及路由器退出时（`/router/quit`）
- **每模型每天一行** —— 绝不重复。每行包含：
  - `date`（YYYY-MM-DD）
  - `provider`（gemini、openrouter、nvidia 等）
  - `model`（例如 `gemini-flash-latest`、`qwen/qwen3-coder:free`）
  - `requests`（当天的请求总数）
  - `failures`（当天失败的请求数）
  - `tokens_in`、`tokens_out`（当天的总数）
  - `median_ms`（来自 `perf.json` 的中位回答时间）
- 超过 12 个月的文件会被保持不变（不自动删除）。

### 第二大脑中的每周摘要页面

- **何时**：周一、该周的第一次路由器启动时。
- **在哪里**：`<vault>/wiki/kit/modelli-gratuiti.md`（vault 路径来自 `~/.claude/CLAUDE.md` 的规则 11；当它是占位符 `C:\SecondBrainOssidian` 时跳过）。
- **包含什么**：带有 vault frontmatter 的 Markdown，声明它由路由器编写（不是由 second-brain-librarian 编写）。每周替换自己。
- **索引**：如果缺失，在 `wiki/indice.md` 中添加一行。
- **日志**：在 `wiki/log.md` 中写一行。

### CLI 摘要

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
打印 Markdown：
- 最佳模型（已回答 / 失败 / 平均时间）
- 曾成功工作的提供商
- 已停止工作的模型（有请求，但过去一周为 0）

### 模型页面历史链接

模型页面上 **learned** 标签旁的一个小链接 **“history”** 会打开 `GET /router/history`（与 HTML 安全文本相同的摘要）。

## 当出错时

| 你看到什么 | 该怎么做 |
|---|---|
| `cod.cmd --plan` 仍使用免费模型 | 已在 1.124.21 中修复：更新你的配置文件（`update-my-profile.cmd`） |
| Cod: “Connection refused” | 路由器未运行：运行 `dream-router.cmd`；此后守护程序会保持其运行。查看 `%USERPROFILE%\.dream-router\guardian.log` 和 `router.log` |
| 某个提供商是红色 | 阅读它旁边的原因：密钥错误、防火墙、或某个模型不是免费的。粘贴新密钥或保留它 |
| LLM7 显示“no key” | LLM7 现在需要 dash.llm7.io 上的免费令牌：粘贴它，或不使用 LLM7 |
| 所有提供商都暂停 | 免费配额已用尽；它们会自己恢复（页面会说明时间） |
| 在 Mixed (plan then free) 中，一条红线表示你的计划登录无法到达路由器 | 你的计划无法通过这台 PC 上的路由器：选择 Paid (plan) 或 Free |
