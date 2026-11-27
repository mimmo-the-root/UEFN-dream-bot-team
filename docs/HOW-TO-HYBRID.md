# How to use Free, Paid and Mixed mode

Plain words, for the owner. Everything here is checked against the code.
Anything marked (planned) is not shipped yet.

## The 3 modes

| Mode | Router name | What happens | Cost |
|---|---|---|---|
| Free | `free` | Only free models. Your Claude plan is never used. | 0 plan tokens. Free models are weaker. |
| Paid | `paid` | Work on your Claude plan; when the weekly budget passes the limit the router switches to free by itself. T3 work that needs the paid plan is parked while free. | Plan tokens, then free. |
| Mixed | `mixed` | Work goes to free models; the paid plan is used only for the safety check while login and budget allow, otherwise a local verdict. | A few plan tokens at most. |

Only these three names exist. Old saved values move once, with one log line: `plan` becomes `paid`; `auto`, `safe` and `hybrid` become `mixed` (the cheaper side); anything unknown becomes `mixed`. Remote Control does not work in Free (see docs/REMOTE-CONTROL.md).

`python tools/mode_cost.py` prints tokens per day, paid vs free, for 7 days. Use `--days N` or `--json`.

## Switch the mode

- Console: page Models, box "How Cod works". It applies to the next Cod session.
- Console: page Configurazione is shipped. It holds the settings (debug, routing, budget, agents, console, skills). Cards show where a value comes from and offer reset and undo. The owner still needs to see it in a browser.
- cod.cmd: `cod.cmd --paid`, `cod.cmd --mixed`, `cod.cmd --free`. No flag means the saved mode. See docs/START-COD.md.
- Local router address: `POST /router/mode` with `{"mode": "..."}`. `GET /router/mode` reads it.

## The budget

The budget governor (tools/budget_governor.py) answers paid or free:
- limit hit and reset not passed: free
- weekly use at 50% or more: free
- otherwise: paid

Mixed mode asks it before using the plan for the safety check. If the plan has no credit, a local check answers.
It can also flip `paid` and `free` in routing.json. It never changes `mixed`. Starting it by itself on a timer is (planned).

## A free model fails, or a provider answers 429

You do nothing. The router moves to the next provider by itself. A provider at its limit is paused, and the Models page says when it comes back.
If every free model is busy, the router retries every 3 minutes and Cod keeps waiting.
If it never recovers, switch to Paid or Mixed on the Models page.

## Keys

- Keys live only on your PC, in `%USERPROFILE%\.dream-router\keys.env`.
- Paste them on the Models page and press Save. Press Test keys to check them.
- Never paste a key in chat. Never put it in a file of the project.

## Providers

Order: gemini, zai, nvidia, openrouter, kilo, llm7, groq, ollama, cohere, airforce, orcarouter, cloudflare, deepseek, zenmux.
- airforce and orcarouter are shipped in the router. Add `AIRFORCE_API_KEY` and `ORCAROUTER_API_KEY`; only free models are picked.
- airforce: free models only (names ending `:free`). The rest of its catalogue is pay-as-you-go and is never picked.
- orcarouter: only `orcarouter/free`, which routes to zero-price models.
- deepseek and zenmux are not free. They are last, used when the free ones fail.
- Where to get each key: docs/manual/free-models.md.

## Settings that start off

These switches are shipped but default off. Turn one on only when you want the measurement it makes:
- `bandit` ranks models from past acceptance and cost (one line per package in `bandit.json`).
- `shadow_sampling` runs or judges about 10% of free packages on the paid model to measure the loss; the judge needs a real paid key, so leave it off. The loss % per package type is already exported in the router state under `shadow`, from the local `shadow.json`; simulated data can be checked with no judge and no paid key.
- `race_oracle` races 2+ free models on a small package and records winner/latency/acceptance vs a single run in `race_oracle.json`; the router exports the measured gain under `race`. Default off. It uses a conservative structural oracle unless a package supplies a real acceptance test.
- `router_v2` adds error classes, retry-after, backoff, chain skip and `X-Router-*` trace headers.

The wiring is in the kit. Shadow loss % per package type is in the router state now; until a paid judge is enabled, those figures come only from simulated data. Race-oracle gain is measured from local/simulated telemetry when enabled; real provider runs depend on configured free providers. Real measured results for the other switches are still planned.

## Planned (not shipped)

- Router v2 leftovers: the models.dev catalogue with cache and backup copy, keyless providers as data only, 11 probes with real model IDs, and per-provider counts in the router.
- Console leftovers: subagent moons, provider rating, dollar saving and the keyless documentation page.
- Safety-check leftovers: captured real samples and the full plan-based chain; the local verdict and the budget decision are in the kit.
- Phone digest, the 2x2 free-versus-paid benchmark and the real-use check in Mixed mode.
- The Configurazione page still needs a look in a real browser and its Lab copy is not updated yet.

## Logs and second brain

- `%USERPROFILE%\.dream-router\router.log` and `guardian.log`.
- `%USERPROFILE%\.dream-router\usage.json`: tokens per model.
- `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl`: one line per model per day.
- Second brain: a weekly page `wiki/kit/modelli-gratuiti.md`, written by the router on Monday.
- `python user-level-hooks/model_history.py summary` prints the best and the broken models.
