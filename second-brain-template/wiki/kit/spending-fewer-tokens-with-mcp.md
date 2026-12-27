---
tags: [kit, manual]
created: kit-1.127.13
updated: kit-1.127.13
sources: [docs/manual/spending-fewer-tokens-with-mcp.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Spending fewer tokens with MCP

UEFN's MCP answers can be huge. One unfiltered tag list is 2.87 million characters, about 718,000 tokens, in a single reply. This chapter says how the kit keeps the answers small and what that saved when it was measured on a live editor (release R16).

## What the kit does

| Change | What it does for you |
|---|---|
| **Safe set** | 30 read-only calls proven live on UEFN 43.00 are frozen in `data/mcp-golden.json`; `tools/mcp_golden.py` replays them, so a change can always be compared with the same yardstick. |
| **Recipe search** | `tools/mcp_recipe.py find`, `show` and `schema` give names first (10 lines at most) so an agent never loads the whole recipe file. |
| **Script library** | `Claude/mcp-scripts/` holds 5 scripts (actor summary, Verse file list, device inventory, widget class info, assets exist). One call replaces many and returns compact JSON. `tools/mcp_script.py NAME --arg ...` prints one ready for `execute_tool_script`. These files are in the kit's repository. |
| **Filter rule** | Agents never print a list longer than 20 rows: they filter in the script, or ask with a filter such as a parent tag, and return counts. Three or more identical calls in a row become one script. |
| **Pre-flight and retry brake** | Before an MCP call the hook checks the required arguments and refuses locally with one short correction line, and blocks the same call after a rejection. |

## What was measured (live editor, project root_example_lab, 2026-11-25 and 26)

| Measure | Before | After | Change |
|---|---|---|---|
| Golden set, answer characters | 3,070,008 | 33,574 | -98.9% |
| Golden set, calls | 30 | 27 | 3 fewer |
| Five scripts against the same questions: calls | 52 | 5 | 47 fewer |
| Five scripts, characters (answers plus script text sent) | 185,086 | 9,658 | -94.8% |
| Summarise 15 actors (real task), calls | 46 | 1 | 45 fewer |
| Summarise 15 actors, characters | 96,062 | 4,095 | -95.7% |
| One tag list, filtered by parent tag | 2,871,529 | 8,056 | -99.7% |

Tokens are characters divided by 4, an estimate: the token console counts every session of the PC, so its delta (934,210 for the baseline run) is shared and is not used for the per-set figure. The pre-flight hook and the agent rules were not measured: they were merged after the live run, so their own saving is **not measured**.

## Keep or drop

The rule was: keep a change only if tokens fall by at least 30% and every answered call still passes. Scripts and the filter rule pass (-94.8% and -98.9%, 0 rejected in the comparison). Recipe search and the safe set are kept, they cost no calls. Pre-flight and the retry brake are kept for now, their number is **not measured**; the 10 calls of the golden set that the server still rejects need fixture assets in the lab.

The full report with every number and its source is `docs/R16-MCP-TOKENS-REPORT.md`.

## Sources
- The kit manual, chapter "Spending fewer tokens with MCP" (docs/manual/spending-fewer-tokens-with-mcp.md), kit v1.127.13. Rebuilt on every kit release: do not edit this page, edit the manual.
