# Analysis: cost modes (paid / hybrid / free / safe)

`pkg-481 / T-283` · OpenCode · 2026-11-26

## Scope and method

- Analysis only: no `tools/`, `hooks/`, `config/`, `tests/`, `docs/`, `README`, or other kit file changed.
- Code read: mode definitions, kit settings, router settings sync, watchdog route call, budget governor/read/decide, model route/select, router HTTP dispatch, console pages, CLI helpers, docs.
- Route dry runs: isolated copy of the route modules outside the worktree; no lab file or kit file used for the test was modified. `require_cli=False` so local executable availability cannot mask mode semantics.
- Dry-run inputs: healthy `groq/g-fast` (free) and `plan/claude-plan` (paid); no budget thresholds configured, so the governor's legacy fallback is `warn_pct = throttle_pct = block_pct = 50`.
- Truth-table states: `low` = `weekly_used_pct 10`; `high` = `98` (block threshold hit); `hit` = `LIMIT.json` state `hit` with a future reset. `T2`/`T3` are declared package tiers.

## Code map — every place a cost mode is read or written

| Where | Read / write | Modes understood | Role |
|---|---|---|---|
| `tools/kit_config.py:28,45,53,166-215` | Writes/validates `Claude/config/kit-settings.json` | `auto`, `plan`, `free`, `safe`, `paid` | `routing.mode` default `auto`; `budget.weekly_used_pct` is owner-only and never written by the kit. |
| `project-template/Claude/hooks/agent-console-server.py:862-921` | Reads/writes kit settings via `/config` | Leaves validation to `kit_config.py` | Rejects writes to `budget.weekly_used_pct`; no mode logic of its own. |
| `tools/router_settings_sync.py:18-42` | Reads kit settings, builds `POST /router/settings` payload | Same five; `safety_check` mapped `off→full`, `short→short`, `mixed-safe→full` | Invalid values fall back to defaults; no file writes. |
| `user-level-hooks/dream_router.py:157-161,326-338` | Reads router home `routing.json` | `auto`, `plan`, `free`, `safe`, `paid` | `settings()`; unknown mode falls back to `auto`; legacy `default: free` still recognized. |
| `user-level-hooks/dream_router.py:1943-2010` | Writes Claude Code settings/env | Same five | `free` uses placeholder token; `auto`/`safe`/`paid` keep the plan login; `plan` blanks router env (direct path). |
| `user-level-hooks/dream_router.py:2343-2380` | Writes router home `routing.json` | Same five | `POST /router/settings` and `POST /router/mode`; unknown mode rejected; `GET /router/mode` reads. |
| `user-level-hooks/dream_router.py:2444-2470` | Reads current mode per request | Same five | `safe` = free work + plan safety check while login/budget allow, else local verdict; `paid` = plan only, 401 without login; `auto`/`plan` = plan first, free at limit; `free` = free only. |
| `user-level-hooks/dream_router.py:2057-2069` | Reads router home `budget_state.json` | Budget only (`plan`/`free`) | `budget_allows_plan()`; missing file or error means plan allowed. |
| `user-level-hooks/dream_router.py:310-323` | Reads `lab/logs/current-route.json` | Display only | Console "route" line; falls back to router settings when no route decision exists. |
| `tools/model_route.py:26-44,133-214` | Reads `lab/logs/routing.json`, `router-mode.json`, `router-state.json`, `router-mode.txt`; writes `lab/logs/current-route.json` | `auto`, `safe`, `hybrid`, `free`, `plan`, `paid`, unknown | Single watchdog decision point. Maps `auto|safe|hybrid|unknown → hybrid`, `plan|paid → paid`, `free → free`; governor `free` overrides everything except explicit `free`. |
| `tools/budget_governor.py:55-73,110-159,167-222` | Reads kit settings + `LIMIT.json`/`budget.json`; writes `plan`/`free` into a `routing.json` only when already `plan`/`free` | `plan`, `free` only | Decision order: limit hit, release budget, `block_pct`, `throttle_pct`, `warn_pct`. Remembers `governor.prev_mode` on flip; leaves `auto`/`safe`/`hybrid` alone. |
| `tools/budget_read.py:5,34-47` | Reads `Claude/relay/outbox/budget.json` and `LIMIT.json` | Budget state | `weekly_used_pct` is read only; owner-written by hand. |
| `tools/budget_decide.py:5,32-34` | Computes legacy decision | Budget only | `free` on limit hit or `weekly_used_pct >= 50`; not called by `model_route.py` (test enforces one decision point). |
| `tools/router_select.py` | Receives `budget_mode` from `model_route.py` | No mode names | Picks free/paid provider by tier, health, assignments and `budget_mode`; emits `plan/claude-plan` for paid tier. |
| `tools/watchdog.py` | Calls `model_route.current_route()` for `cod` and `opencode`; writes `LIMIT.json` | Passes worker name only | Worker does not select the model; route output is logged and used as the CLI command. |
| `tools/remote_control_check.py:5,17-27` | Checks a mode name or env | `free`, `paid`, `auto`, `safe`, `plan` | Reports whether the plan login survives; `free` does not. |
| `tools/mode_cost.py:2,96-140` | Reads usage ledgers | No mode names | Reports paid/free token totals, not mode behavior. |
| `project-template/Claude/hooks/agent-console-models.html:533-547`; `agent-console-docs.html:2618-2645` | Reads router state, writes `POST /router/settings` | UI: `free`, `paid`, `mixed`, `safe` | `mixed→auto`, `paid→paid`, `safe→safe`, `free→free`; router `auto` shown as Mixed, `plan` also shown as Paid. |
| `user-level-hooks/cod.cmd:7-18` | Session-only flags | `--auto`, `--plan`, `--free`, `--safe` | Writes a temporary `claude --settings` file; does not change the saved mode. |
| `docs/HOW-TO-HYBRID.md:8-34`; `docs/manual/free-models.md`; `docs/MCP-OPEN-TESTS.md:42` | Documentation | Free, Paid, Mixed (safe), auto, plan | Owner-facing description; `docs/HOW-TO-HYBRID.md` already calls `safe` "Mixed (safe)". |

`hybrid` appears only in `tools/model_route.py:147,148,152`. It is not accepted by `kit_config.py`, not in `dream_router.MODES`, not in the console, not in `cod.cmd`, and not documented as a choosable mode.

## What the four requested modes really do

| Mode | In `model_route.py` (watchdog CLI decision) | In `dream_router.py` (real HTTP path) | Inputs changing the outcome | Another mode gives the same outcome in every case? |
|---|---|---|---|---|
| `paid` | Output label `paid`, `budget_mode=plan`. With budget plan: T2 → free model, T3 → `plan/claude-plan`. With governor free: output `free`, T3 parked. | Router stays in path and forwards only to the paid plan; 401 without session login; never free models. | Session login, plan availability, governor (`budget_state.json`), package tier. | Same as `plan` and as `auto/safe/hybrid` in `model_route.py`; not same in the router (`plan` bypasses it, `auto/safe` allow free work). |
| `hybrid` | Same as `auto`, `safe`, and unknown: output label `hybrid`, `budget_mode=plan`; route identical to `paid` for the same tier/budget. | Not a mode. Invalid value falls back to `auto`; `POST /router/mode` rejects it; console never sends it. | Same as `auto` after fallback. | Yes — in `model_route.py` it is identical to `auto`, `safe` and unknown in every tested case; as an input it is redundant everywhere. |
| `free` | Output `free`, `budget_mode=free`; governor ignored. T2 → free model at every budget state; T3 → parked at every budget state. | Free models only; placeholder token; Remote Control unavailable. | Health/assignments of free providers; tier. | Same *route* as other modes when the governor says free, but not the same *policy*: explicit `free` can never return to plan after reset. |
| `safe` | Output label `hybrid`, `budget_mode=plan`; route identical to `auto`, `hybrid`, `paid` for the same tier/budget. | Work goes to free models; only the safety check may use the plan while login and budget allow; otherwise a local verdict. | Session login, governor budget, whether the request is a safety check, free-provider health. | Same as `auto`/`hybrid` in `model_route.py`; not same in the router — `auto` sends the *work* to plan first, `safe` does not. |

## Truth table — read-only `model_route` dry runs

Notation: `mode → route_tier provider/model`; `parked` means no provider/model and no CLI. Both worker rows are shown; they are identical apart from the `worker` label.

| Mode | Budget state | Worker | T2 route | T3 route |
|---|---|---|---|---|
| paid | low | cod | paid → free `groq/g-fast` | paid → paid `plan/claude-plan` |
| paid | low | opencode | paid → free `groq/g-fast` | paid → paid `plan/claude-plan` |
| paid | high | cod | free → free `groq/g-fast` | free → parked |
| paid | high | opencode | free → free `groq/g-fast` | free → parked |
| paid | limit hit | cod | free → free `groq/g-fast` | free → parked |
| paid | limit hit | opencode | free → free `groq/g-fast` | free → parked |
| hybrid | low | cod | hybrid → free `groq/g-fast` | hybrid → paid `plan/claude-plan` |
| hybrid | low | opencode | hybrid → free `groq/g-fast` | hybrid → paid `plan/claude-plan` |
| hybrid | high | cod | free → free `groq/g-fast` | free → parked |
| hybrid | high | opencode | free → free `groq/g-fast` | free → parked |
| hybrid | limit hit | cod | free → free `groq/g-fast` | free → parked |
| hybrid | limit hit | opencode | free → free `groq/g-fast` | free → parked |
| free | low | cod | free → free `groq/g-fast` | free → parked |
| free | low | opencode | free → free `groq/g-fast` | free → parked |
| free | high | cod | free → free `groq/g-fast` | free → parked |
| free | high | opencode | free → free `groq/g-fast` | free → parked |
| free | limit hit | cod | free → free `groq/g-fast` | free → parked |
| free | limit hit | opencode | free → free `groq/g-fast` | free → parked |
| safe | low | cod | hybrid → free `groq/g-fast` | hybrid → paid `plan/claude-plan` |
| safe | low | opencode | hybrid → free `groq/g-fast` | hybrid → paid `plan/claude-plan` |
| safe | high | cod | free → free `groq/g-fast` | free → parked |
| safe | high | opencode | free → free `groq/g-fast` | free → parked |
| safe | limit hit | cod | free → free `groq/g-fast` | free → parked |
| safe | limit hit | opencode | free → free `groq/g-fast` | free → parked |

Extra verified equivalences from the same run:

- `auto` is byte-for-byte the same route as `hybrid` and `safe` in all 24 cells.
- `plan` and a missing mode file are the same route as `paid` in all 24 cells (missing → `mode_from_lab()` default `plan`).
- `high` and `limit hit` collapse every mode to the same `free` route.
- Worker `cod` vs `opencode` changes only the `worker` field (and the synthetic package name used in the temp run); real watchdog calls pass the same inbox package file for both, so the worker never affects provider, model, tier or CLI choice.

## Overlap verdict

- `hybrid`: remove as an input/name. It is an internal label, not a mode; every place that accepts a mode already treats it as `auto` (or rejects it).
- `safe`: overlaps with `auto` only in `model_route.py`. It is not redundant overall: the router's safety-check-only path is a distinct behavior. Keep it if that behavior matters; the consent form says it does ("free work, plan checks").
- `paid`: not redundant overall. It is the only saved mode that keeps the router in the path while forcing plan-only; `plan` is plan-only by bypassing the router. The two are identical only at the `model_route.py` label/model level.
- `free`: not redundant. It is the only mode that ignores the governor and cannot be moved back to plan after a reset.
- `auto` and `plan`: distinct in the router (plan-first-then-free vs direct plan); identical to `hybrid`/`safe` and `paid` respectively in `model_route.py`.

## Minimal set proposal

Recommended minimal set with zero behavior loss, exact saved names:

1. `free` — unchanged.
2. `auto` — unchanged in config and code; already displayed to the owner as "Mixed".
3. `safe` — unchanged; keep the safety-check-only path.
4. `plan` — unchanged; direct plan path, `cod.cmd --plan`.
5. `paid` — unchanged; router plan-only path with the session login.

Removal/merge:

- Remove `hybrid` from any config/UI/docs vocabulary. Keep the string `hybrid` internally only as the `model_route.py` output label, or rename that label to `mixed` for clarity; it is not a selectable mode.
- Do not merge `safe` into `auto` unless the owner accepts losing "free work, plan safety checks" and sending the work itself to plan first.
- Do not merge `plan` into `paid` unless the owner accepts losing the router-bypass path.
- Console should stop showing both `plan` and `paid` as one "Paid" state if the distinction is kept: display `plan` as "Direct plan" and `paid` as "Paid via router".

Migration of existing values:

| Existing value | New value | Where |
|---|---|---|
| `hybrid` | `auto` | `Claude/config/kit-settings.json` `routing.mode`, lab `logs/routing.json` / `router-mode.json` / `router-state.json` / `router-mode.txt`, router home `routing.json`, docs/UI strings. |
| `auto` | `auto` | No change; UI keeps "Mixed". |
| `safe` | `safe` | No change. |
| `free` | `free` | No change. |
| `plan` | `plan` | No change; keep as CLI/session mode and saved mode. |
| `paid` | `paid` | No change. |

Optional smaller set (behavior change, not recommended): `free`, `mixed`, `safe`, `paid`, mapping `auto|hybrid → mixed` and `plan → paid`. This drops the direct-plan path and makes `plan` users go through the router; it should only be chosen together with an explicit decision to remove router bypass.

## Acceptance evidence

- Report: `plan/ANALYSIS-COST-MODES-2026-11-26.md` (this file).
- Code map: 20 rows above, covering budget.json, router-mode files, governor, model route, router select, watchdog, both console pages, docs and kit settings.
- Truth table: 24 rows for `paid|hybrid|free|safe` × `low|high|limit hit` × `cod|opencode`, plus four equivalence notes, from read-only dry runs in a temp copy.
- Overlap verdict: one verdict per requested mode.
- Minimal set: exact names, removals, non-merges and migration table.
- Verification: no kit file changed; privacy scan clean; commit SHA recorded in the relay result, not in this report.
