---
tags: [kit, manual]
created: kit-1.124.146
updated: kit-1.124.146
sources: [docs/manual/free-models.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Free models and 24/7

The Dream Router is a small program on your PC that lets Cod work on free AI models: all the time, or only when your Claude plan is at its limit. It starts and stops with Cod by itself, and a guardian starts it again if it ever stops.

## The four modes

Choose one on the console page **Models**. It applies to the next Cod session, however you start Cod.

| Mode | What happens | Your Claude plan |
|---|---|---|
| **Mixed (plan then free)** (default) | Cod works on your plan; at the limit it switches to free models in the same session. Tier 3 tasks wait (parked) | Used first; the router passes Claude Code's own request and login to Claude untouched |
| **Paid (plan)** | Your Claude plan only; no free models | Always used |
| **Safe** | Work on free models; only the safety check uses your plan, else a local verdict | Only for the safety check |
| **Free** | Only free models | Never used |

**The chosen mode sticks (1.124.97).** The router keeps the last good mode in `last-mode.json` next to `routing.json`. If `routing.json` is missing, empty, half written or busy for a moment, or the router restarts, the mode you chose stays; only a brand new install starts in the default. Every change of the mode and every fallback is written, one line each, to `mode-changes.jsonl` in the router's folder (time, old, new, reason, who asked; never a key or a prompt).

The router writes the chosen mode into the `env` of your Claude Code settings (`%USERPROFILE%\.claude\settings.json`): only the values it needs, a copy is kept as `settings.json.dream-router.bak`, and anything you set yourself is left alone.

Mixed (plan then free) sends your plan's login through a program on your PC. Claude's plan terms limit the use of its credentials outside Anthropic's apps: the choice is yours.

## What you need

1. Free accounts at a few providers. Each gives you one **API key**: a long password the router uses to call their free models. No subscription, no card.

| Provider | Where to get the key | Notes |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | key starts with `AIza`; a daily quota |
| Z.ai | https://z.ai/manage-apikey/apikey-list | only the free GLM Flash models are used |
| NVIDIA | https://build.nvidia.com/settings/api-keys | key starts with `nvapi-`; free use is for evaluation; slow on big requests |
| OpenRouter | https://openrouter.ai/keys | `:free` models, 50 requests a day |
| Kilo Gateway | no key needed | free models; prompts may be logged |
| LLM7.io | https://dash.llm7.io (free token, needed since 2026) | |
| DeepSeek (paid, cheap) | https://platform.deepseek.com/api_keys | not free: about 0.30 USD per million input tokens; not in the free chain, so the free modes never use it |
| Groq | https://console.groq.com/keys | only small requests fit its free limit |
| Ollama Cloud | https://ollama.com/settings/keys | last in the order: its free plan answered "add credits" for every model in our test |
| Cohere | https://dashboard.cohere.com/api-keys | trial key: about 20 requests a minute and 1,000 a month; Command models only |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | the token alone is enough (the account is found by itself); `ACCOUNT_ID:TOKEN` works too |
| api.airforce | https://api.airforce/ | only its `:free` models |
| OrcaRouter | https://www.orcarouter.ai/ | only `orcarouter/free` |
| ZenMux (paid) | https://zenmux.ai | pay-as-you-go per token; not in the free chain, like DeepSeek |

2. Run `update-my-profile.cmd` once (and after every kit update), so the router is in your profile.

## Start it

Nothing to start by hand: when Cod starts, the kit starts the router's **guardian**, which starts the router, starts it again if it stops, and replaces an older version after an update. When you close the last Cod session, the router stops too. `dream-router.cmd` (in `%USERPROFILE%\.claude\hooks`) restarts it by hand if you ever need it.

Open the console, page **Models**, paste each key in its box and press **Save** (keys are saved only on this PC, in `%USERPROFILE%\.dream-router\keys.env`, shown with the last 4 characters). The router tests every key when it starts, every 30 minutes and after you save one; **Test keys** tests them now. A provider is green when its key works, grey while it is being checked, red with the reason when it does not.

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

## How the router saves tokens and keeps Cod working

- **When every free model is busy at once** (all quotas used for a while), the router does not give up: it keeps the request and tries every provider again every 3 minutes (sooner when one's pause ends). If Claude Code gives up anyway after its own retries, a hook types a short "continue" into the session every 3 minutes until a model answers: Cod never stops to wait for you.
- **A pinned model is only the first choice.** A job pinned to one model (`--model dream:provider/model`) moves to the next free model when that one is paused or failing, and never to a paid one. To use the pinned model and nothing else, set `"pin_strict": true` in `routing.json`.
- **A job stopped by busy models is retried.** The pipeline waits 2, 4, 8 ... up to 30 minutes and starts the same job again; those tries are not counted against it.
- When a provider is at its limit, slow or refuses a request, the router moves to the next one by itself. A model that is not free for your account is set aside for 6 hours, even across restarts.
- **Mixed (plan then free)** sends your plan's login through a program on your PC. Claude's plan terms limit the use of its credentials outside Anthropic's apps: the choice is yours.
- Tool outputs going to a free model are shrunk the same way every time: colours and repeated lines out, very long outputs kept as their beginning and end with a note. Requests on your plan are passed through untouched, so Claude's prompt cache keeps working.
- **Clear old tool results** (on by default): in a long conversation the router replaces tool results older than the last 5 with a one-line note (the tool name and how much was cut), and keeps only the last copy of a long text that appears twice. What you wrote is never touched, and the recent work stays whole. The Models page shows how much was saved.
- The UEFN tools reach the free models: the router loads them the way Claude does, only when tool search asks for them, and shortens tool names longer than free providers accept (64 characters), then gives the real name back.
- **Spread the load** (on by default): the providers that answered in the last 30 minutes take turns, so no single free quota runs out first. With it off, the provider that answered last is tried first. A provider that hangs or has used its daily quota is left alone for 10 minutes (remembered across restarts); a model that hangs twice in a row is set aside for 30 minutes.
- Auto permission mode works on free models: its safety check is sent as an ordinary request through the router. That check re-sends the whole session for every action (about 45k tokens): with **Safety check on free models: Short** (the default) the router sends only your messages and the recent part of the session, a fraction of the tokens. Full sends everything, as Claude would.
- **Accept edits on free models** (off by default): with the Free mode, Cod starts in accept-edits permission mode, so that safety check never runs at all, but Cod asks before every command that is not already allowed. Off, Cod stays in auto mode and the safety check is sent short. Your own permission mode comes back when you leave the Free mode.

## When your Claude plan is used

You never type how much of the plan you have used. The router records what the plan's own answers say (`plan-state.json` in the router's folder): when the limit is reached it keeps the exact reset time, and after that time the next real request tries the plan again. No probe calls are made. A usage percentage is shown only when the plan's answers carry one, and it is forgotten at the window's reset or after a day. When nothing is known, the mode decides.

| Mode | When the plan is used |
|---|---|
| Free | Never |
| Safe | Only for the safety check |
| Mixed (plan then free) | While the plan is not stopped and its reported usage is under the block percentage in the settings (95% unless changed) |
| Paid (plan) | Always; the plan's own refusal is the stop |

The Models page shows the mode, the plan's state and usage, where they come from, how old they are and who served the last request. An old `weekly_used_pct` setting or a hand-written `budget.json` is ignored.

## Big tasks: small pieces

A long session re-reads its whole conversation on every request, and that is most of the tokens (and minutes on free models). For a big task use `/pieces <task>` (agent `piece-orchestrator`): the task is cut into 2-6 small pieces, each run in a fresh short session that gets only its brief and the notes of the pieces before it. When a piece fails it was too big: it is cut again into smaller pieces (up to 3 levels). A piece that still fails is tried on at least 10 other free models, one after the other, and only then skipped; the next pieces are told and work around it. The run never stops on a failure and completes as many pieces as it can (`python Claude/hooks/pieces.py status <task>` shows the tree). UEFN tools that only read the level run without asking for permission, so an unattended session does not stop there; tools that change the map still ask.

## What to expect

Free models are weaker than Claude at Verse and at the editor tools: expect more correction rounds. The kit's reviewers and the rule "the same failure twice: stop and ask" stay on. Free providers may use what you send to train their models. Free quotas end during the day: with only a few keys, Cod can find every provider paused for a while.

## Model history

The router keeps a daily history of every free model it uses, and a weekly summary page in the second brain.

### Daily JSONL files

- **Location**: `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (one file per month)
- **Written**: at the first request after midnight, and at router quit (`/router/quit`)
- **One line per model per day** — never duplicates. Each line has:
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (e.g. `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (total requests that day)
  - `failures` (failed requests that day)
  - `tokens_in`, `tokens_out` (totals that day)
  - `median_ms` (median answer time from `perf.json`)
- Files older than 12 months are left alone (no auto-delete).

### Weekly summary page in the second brain

- **When**: Monday, at the first router start of the week.
- **Where**: `<vault>/wiki/kit/modelli-gratuiti.md` (vault path from rule 11 of `~/.claude/CLAUDE.md`; skipped when it is the placeholder `C:\SecondBrainOssidian`).
- **What it contains**: Markdown with the vault's frontmatter, stating it is written by the router (not by second-brain-librarian). Replaces itself each week.
- **Index**: adds one row in `wiki/indice.md` if missing.
- **Log**: one line in `wiki/log.md`.

### CLI summary

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Prints Markdown with:
- Best models (answered / failed / average time)
- Providers that worked
- Models that stopped working (had requests but 0 in the last week)

### Models page history link

A small link **"history"** next to the **learned** chip on the Models page opens `GET /router/history` (same summary as HTML-safe text).

## When something goes wrong

| What you see | What to do |
|---|---|
| `cod.cmd --plan` still uses free models | Fixed in 1.124.21: update your profile (`update-my-profile.cmd`) |
| Cod: "Connection refused" | The router is not running: run `dream-router.cmd`; the guardian keeps it running from then on. Look at `%USERPROFILE%\.dream-router\guardian.log` and `router.log` |
| A provider is red | Read the reason next to it: a wrong key, a firewall, a model that is not free. Paste a new key or leave it |
| LLM7 shows "no key" | LLM7 now needs a free token from dash.llm7.io: paste it, or leave LLM7 out |
| Every provider paused | Free quotas are used up; they come back by themselves (the page says when) |
| In Mixed (plan then free), a red line says your plan login does not reach the router | Your plan cannot pass through the router on this PC: choose Paid (plan) or Free |

## Sources
- The kit manual, chapter "Free models and 24/7" (docs/manual/free-models.md), kit v1.124.146. Rebuilt on every kit release: do not edit this page, edit the manual.
