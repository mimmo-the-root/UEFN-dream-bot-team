# Free models pass — 2026-11-26

Only catalog-free ids were called, one tiny prompt each. Paid calls: 0.

| Model | State | Error class | Latency (ms) |
|---|---|---|---|
| airforce/grok-4.1-mini:free | failing | other | 59.8 |
| cloudflare/@cf/openai/gpt-oss-120b | untested | unresolved_base_url | — |
| cohere/command-a-03-2025 | failing | quota_429 | 186.6 |
| groq/openai/gpt-oss-120b | failing | other | 46.7 |
| kilo/qwen/qwen3-coder:free | failing | quota_429 | 143.0 |
| llm7/deepseek-v3.1 | failing | other | 1561.4 |
| nvidia/qwen/qwen3-coder-480b-a35b-instruct | failing | other | 147.0 |
| openrouter/qwen/qwen3-coder:free | failing | gone_404 | 61.9 |
| orcarouter/orcarouter/free | failing | paid_402 | 227.8 |
| zai/glm-4.7-flash | failing | quota_429 | 286.8 |

Counts: working 0, failing 9, untested 1 (total 10).

Provider stops: cohere after command-a-03-2025 (quota_429); kilo after qwen/qwen3-coder:free (quota_429); orcarouter after orcarouter/free (paid_402); zai after glm-4.7-flash (quota_429)

Blocked (not tested): cloudflare/@cf/openai/gpt-oss-120b (unresolved_base_url)

## Keeper

Not enabled; nothing was written or enabled for it. It would probe one due free model per run (1 due now: cloudflare/@cf/openai/gpt-oss-120b), spacing providers by 2 minutes and capping at 100 calls a day; it would skip paid, permanent and non-free ids.
