# Analysis: solidity score of the whole kit (2026-11-26)

`pkg-480` / `T-282`. Read-only analysis at worktree tip `1d41a0e945cc7dc83acb4b665f174f65799d9935` on `r1/pkg-480`. No kit source, test, config or hook file was changed. Paths below are inside the kit worktree unless stated.

Earlier reports in the lab were read as context, not copied: `ANALYSIS-SOLIDITY-2026-11-26.md`, `END-PLAN-2026-11-26.md`, `SINGLE-ROUTE-2026-11-26.md`, `ANALYSIS-DATA-2026-11-20.md` and `docs/manual/how-the-kit-thinks.md`. The prior result's symbol names (`model_route.choose_model()`, `relay_plan._pick_next_package()`, `watchdog.py:decide_restart()`, `pipeline_guardian.py:should_continue()`) were not found at this tip; conclusions below come from the current source.

## 1. Scores

| Area | Score | Why |
|---|---:|---|
| Relay / mailbox | 81 | Clear `inbox → running → done` plus `later`, `outbox`, `abandoned`, per-worker lanes, STOP files and result handover. Deduction: four components move packages (`relay_plan.py`, `orchestrate.py`, `watchdog.py`, `pipeline_guardian.py`), and there is no queue-depth/dead-letter budget beyond `abandoned/`. |
| Integration (`integrate.py`) | 78 | Temporary detached worktree, merge, full `tests/run_all.py`, fast-forward or `update-ref`, lock, problem log and status writes. Deduction: failure leaves a task "In progress" by design and `set_status()` has a second direct ROADMAP writer. |
| Watchdog / orchestration | 76 | Cycle lock via `relay_lease.enter_cycle()`, wake/restart, route readback, stale heartbeat note, orchestrator refill and guardian heartbeat. Deduction: requeue/stall ownership is split; `watchdog.py` is a 935-line god object; `pipeline_guardian.py:requeue_stalled()` ignores leases. |
| Model routing / budget | 86 | `model_route.py:current_route()` is now the single worker-route owner and writes `logs/current-route.json`; watchdog, model keeper and golden nightly consume it. Deduction: budget verdict has two state sources and one dead duplicate; `mode_from_lab()` reads four possible mode files; the router server still owns its own decision domain. |
| Console | 73 | Many live pages/endpoints, token ledger, config endpoints and cache-label tests. Deduction: `agent-console-server.py` is 1845 lines with embedded HTML and duplicates most of `agent-console-data.py`; token totals come from three sources (router counters, ledger, transcripts). |
| Hooks / safety | 79 | 144 project hooks, 17 user-level hooks, privacy scan in `run_all.py`, lease/claim/repeat/read guards, MCP allow/heavy/preflight/slot gates. Deduction: overlapping MCP policy gates are spread across several scripts; the split between user-level and project-template hooks is hard to audit in one place. |
| Tests | 88 | 309 `test_*.py` files plus privacy/skills/token-budget repo checks; `run_all.py` isolates router calls, kills hung child trees and prints only failures. Deduction: no coverage report, no live UEFN/MCP in the default suite, no explicit FPS/memory budget gate. |
| Docs / install | 76 | Two-phase install, update safety, manual chapters, ADR folder, package template and release rules are present. Deduction: several draft/parallel release docs compete (`CHANGELOG-DRAFT-*`, `next-release.md`, `HOW-THE-RELEASE-RUNS.md`) and the generated manual can drift from source hooks. |
| **Overall** | **80** | Weighted mean rounded from the eight scores. Strong mechanics, but ownership of package movement, budget state and console data is still split across multiple modules. |

## 2. Hand-over points

| # | From → to | Contract / evidence |
|---:|---|---|
| 1 | `docs/ROADMAP.md` → `tools/orchestrate.py:plan_run()` | Parses rows, picks the active release, closes done packages, moves `later → inbox`, creates packages from roadmap rows. |
| 2 | `tools/orchestrate.py:refill_from_roadmap()` → `relay/inbox` | Creates new package files only when the package id is unknown in inbox/running/later/done/outbox. |
| 3 | `relay/inbox` → `project-template/Claude/hooks/relay_plan.py:plan()` | Returns one JSON line: `close`, `start`, `run_now`, `waiting`, `active`. Enforces `after:`, approval, lab permission, lanes and `max_parallel`. |
| 4 | `relay_plan.py:plan()` → worker session → `relay/running` | `start` for parallel packages; `run_now` for the serial package; worker moves the file into `running`. |
| 5 | `relay/outbox/*.result.md` → `relay_plan.py:plan()` → `relay/done` | A result file for a running package produces a `close` command. |
| 6 | Worker tools → `project-template/Claude/hooks/cod_activity.py:159-160` → `relay_lease.py:renew_running()` | Every PostToolUse / PostToolUseFailure renews all live packages of that Cod session, adopting packages with no lease. |
| 7 | `relay_lease` lease files → watchdog / orchestrate / guardian | `is_alive()`, `read_lease()` and `enter_cycle()` are the shared liveness and cycle-lock contracts. |
| 8 | `tools/watchdog.py:wake_failed()` → `relay/outbox/WORKERS.md` → `relay_plan.py:worker_down()` | Two wake failures mark `opencode: down`; the plan then lets Cod take OpenCode's parallel packages. |
| 9 | `tools/watchdog.py:wake_opencode()` → `model_route.py:current_route()` → CLI command | Route supplies `cli`, `cli_model`, `provider`, `model`, `source` and `reason`; watchdog logs all of them into `opencode-run.log`. |
| 10 | `model_route.py:current_route()` → `router_select.py:select()` → `logs/router-assignments.json` → `logs/current-route.json` | One model per ready package; busy providers rotate; result written atomically by `write_route()`. |
| 11 | `budget_read.py` / `kit_config.py` → `budget_governor.py:decision()` → route mode | Full verdict includes `mode`, `action`, `reason`, thresholds and budget percentages. |
| 12 | `user-level-hooks/dream_router.py:record_usage()` → `usage.json` / `current-route.json` → console | Router counters and route are separate files; console consumes both. |
| 13 | `agent-console-server.py:1230-1233` → `agent_cost.py:summary()` → Console tokens table | Counts sub-agent transcripts once per request; "available: false" is explicit when no transcripts exist. |
| 14 | `agent-console-server.py:ledger_poll_once()` → `ledger.json` → Console consumption cards | Positive deltas of `input+output` and cache fields are folded into active task and active release. |
| 15 | Console config POST → `kit_config.py` → project settings files | Risky keys require `confirm=true`; `budget.weekly_used_pct` is owner-only. |
| 16 | `relay/done` + `FEEDBACK-FROM-COD.md` → `tools/integrate.py:integrate_one()` | Finds `COMMITTED` branches, merges them in a temp worktree, runs tests, fast-forwards the target. |
| 17 | `integrate.py:run_tests()` → `tests/run_all.py` → pass/fail | Timeout, named failing steps, redacted stderr tail. |
| 18 | `integrate.py:set_status()` → `hooks/task_status.py --batch` or direct ROADMAP edit → `docs/ROADMAP.md` | Sets "In progress" before tests, "Done" after green tests. |
| 19 | `integrate.py` → `plan/FEEDBACK-FROM-COD.md` → `pipeline_guardian.py:progress_fingerprint()` | `last_committed_line()` detects real progress; unchanged fingerprints count as a stall. |
| 20 | `pipeline_guardian.py:supervise()` → `orchestrate.py` + `watchdog.py` + other components | Components run in configured order under one cycle lock, then `check_stall()` runs. |
| 21 | `pipeline_guardian.py:check_stall()` → `requeue_stalled()` → `relay/inbox` | Stale or flat cycles move running packages back to inbox with a stall note. |
| 22 | `orchestrate.py:update_status()` → `plan/STATUS.md`; `consumption_step()` → telemetry | Status section and hourly consumption snapshots are written outside the relay contract. |
| 23 | PreToolUse hooks (`read_guard.py`, `mcp_heavy_guard.py`, `mcp_preflight.py`, `mcp_slots.py`, `mcp_readonly_allow.py`) → tool call | Each can refuse or reshape a call before it reaches the editor. |
| 24 | PostToolUseFailure hooks (`repeat_guard.py`, `cod_activity.py`) → logs / lease cursor | Failures are recorded; repeated identical calls are stopped. |
| 25 | Stop hook `claim_guard.py` → report | Claims of file writes without actual writes are caught. |
| 26 | `tools/privacy_scan.py` → `tests/run_all.py` / release gate | Findings block the suite; report writing must run it before commit. |
| 27 | `hooks/docs_lint.py` → ROADMAP/BUGS edits → docs validation | Hooks and integration call it after edits and merges. |
| 28 | `tools/model_keeper.py:run_once()` → `model_route.py:current_route()` → `model-health.json` | Keeper probes only the route the worker will actually use. |
| 29 | `tools/golden_nightly.py` → `model_route.py:current_route(..., require_cli=False)` | Nightly golden tests read the same route, without requiring a local CLI. |
| 30 | `tools/free_tokens.py` → `current-route.json` + telemetry → token totals | Free-token accounting uses the route as the source of truth. |
| 31 | `relay_lease.py:enter_cycle()` → `UEFN_CYCLE_LOCK_PID` → integrate/tests children | Child processes inherit the same lock owner, so cleanup cannot break a running cycle. |
| 32 | `pipeline_guardian.py` version check → hot-update exit → `ensure-pipeline` | Guardian restarts itself when the on-disk kit version is newer. |

## 3. Duplicated functions and decisions

| Duplication | Files / functions | Verdict |
|---|---|---|
| Worker model route | `tools/model_route.py:current_route()` vs `user-level-hooks/dream_router.py:pick_model()` / `current_route_view()` | Not the same decision domain: `model_route` owns kit workers; `dream_router` owns router-server forwarding. Keep both, but name the boundary in both docstrings. |
| Budget verdict | `tools/budget_governor.py:decision()` / `governor()` / `flip()` vs `tools/budget_decide.py:decide()` vs `user-level-hooks/dream_router.py:budget_allows_plan()` | **MULTI-OWNER.** `budget_decide.py:decide()` has no production caller; the router reads a different `budget_state.json`. Canonical owner must be `budget_governor`. |
| Route mode source | `budget_governor.py:flip()` writes `routing.json` vs `model_route.py:mode_from_lab()` reads `routing.json`, `router-mode.json`, `router-state.json`, `router-mode.txt` | **MULTI-OWNER.** One mode file should be canonical; `mode_from_lab()` should not silently pick the first file that has text. |
| Next package / worker claim | `relay_plan.py:plan()` vs `orchestrate.py:plan_run()` / `next_package()` vs `watchdog.py:run()` / `claimable()` | **MULTI-OWNER.** `relay_plan.py:plan()` should be the only worker-facing answer; orchestrator may prepare queues, watchdog may wake workers. |
| Requeue on stall | `relay_lease.py:expire_leases()` / `requeue_orphans()` vs `watchdog.py:requeue_abandoned()` / `requeue_oc_running()` vs `pipeline_guardian.py:requeue_stalled()` / `check_stall()` | **MULTI-OWNER.** Three independent rules can move the same running file; only `relay_lease` should own the move. |
| Heartbeat freshness | `relay_lease.py:is_alive()` vs `watchdog.py:requeue_abandoned()` heartbeat fallbacks vs `orchestrate.py:check_stale_heartbeat()` vs `pipeline_guardian.py:check_stall()` mtime age | **MULTI-OWNER.** Four different ages decide "alive". One liveness function should be used everywhere. |
| ROADMAP status writes | `task_status.py:_apply_update()` vs `integrate.py:set_status()` direct fallback | **MULTI-OWNER.** Two code paths edit the same table; keep the batch helper only. |
| STATUS.md writes | `orchestrate.py:update_status()` vs `watchdog.py:run()` resume/status output | Separate sections, but one status writer would avoid format drift. |
| Console config API | `agent-console-server.py:_config_leaves()` / `_config_get()` / `_config_source()` / `_config_set()` vs `agent-console-data.py:config_leaves()` / `config_get()` / `config_source()` / `config_set()` | **MULTI-OWNER.** The data module is not imported by the server; two implementations can diverge. Server should import the data module. |
| Console console-data module | `agent-console-data.py:dispatch()` exists but no caller outside its own `main()` | Dead/legacy CLI layer; either wire it in or delete it. |
| Token totals | `dream_router.py:record_usage()` → `usage.json`; `agent-console-server.py:ledger_apply()` → `ledger.json`; `agent_cost.py:summary()` → transcripts | Different sources by design, but the console must label them separately; no single "total tokens" owner. |
| Package validation CLIs | `tools/validate_package.py:parse_fields()` + `missing_fields()` vs `tools/pkg_validate.py:validate()` | Layered, not conflicting: `pkg_validate` imports the shared parser and adds the small-package contract. Keep one entry point in docs. |
| MCP policy gates | `mcp_readonly_allow.py`, `mcp_heavy_guard.py`, `mcp_preflight.py`, `mcp_slots.py`, `mcp_queue.py` | **MULTI-OWNER.** "May this MCP call run?" is checked by several hooks. One ordered preflight chain should own the verdict. |
| Route helpers with no production caller | `tools/budget_decide.py:decide()`, `tools/router_select.py:select_lanes()` | Dead or test-only decisions; delete or mark explicitly as library API. |
| Cost reporting bug candidate | `tools/mode_cost.py:_read_json()` calls `time.time()` but the module imports only `json`, `os`, `datetime`, `collections` | Real fault point if the freshness branch runs; add `import time` or use the imported clock. |

## 4. One owner and one fault point per decision

| Decision | One responsible module | Fault point |
|---|---|---|
| Which model/CLI a kit worker uses | `tools/model_route.py:current_route()` | `tools/model_route.py:mode_from_lab()` can override the governor verdict from four legacy mode files. |
| Whether plan credit is available | `tools/budget_governor.py:decision()` | `user-level-hooks/dream_router.py:budget_allows_plan()` reads a different state file; `tools/budget_decide.py:decide()` is a second verdict. |
| Which package a worker starts | `project-template/Claude/hooks/relay_plan.py:plan()` | `tools/watchdog.py:run()` / `claimable()` applies its own slot rule. |
| What is promoted from `later/` to `inbox/` | `tools/orchestrate.py:plan_run()` | `tools/orchestrate.py:carry_over_stale()` and refill are in the same god function; hard to test separately. |
| Is a package alive | `project-template/Claude/hooks/relay_lease.py:is_alive()` | `tools/pipeline_guardian.py:check_stall()` uses raw mtime instead. |
| Should a stalled package be requeued | `project-template/Claude/hooks/relay_lease.py:expire_leases()` / `requeue_orphans()` | `tools/pipeline_guardian.py:requeue_stalled()` moves files without consulting leases. |
| Worker down/up | `tools/watchdog.py:wake_failed()` (sole writer of `WORKERS.md`) | `relay_plan.py:worker_down()` trusts up to the first 40 lines and has no timestamp. |
| Cycle lock | `project-template/Claude/hooks/relay_lease.py:enter_cycle()` | No fault found; three components call it and release it correctly. |
| ROADMAP task status | `project-template/Claude/hooks/task_status.py:_apply_update()` | `tools/integrate.py:set_status()` writes the same cells directly when batch mode is unavailable. |
| STATUS.md current state | `tools/orchestrate.py:update_status()` | `watchdog.py` writes resume notes that can disagree with it. |
| Package validity | `tools/pkg_validate.py:validate()` with `validate_package.py:parse_fields()` | Two CLIs expose it; docs should name `pkg_validate.py` as the entry point. |
| MCP call allowed | one ordered preflight chain (to be created) | Policy is split across five guards with no single `allow()` result. |
| Console config read/write | `project-template/Claude/hooks/agent-console-data.py:dispatch()` | `agent-console-server.py` reimplements the same functions and is the live path. |
| Token counters produced | `user-level-hooks/dream_router.py:record_usage()` | Console and `agent_cost.py` read different stores; comparisons need explicit labels. |
| Integration merge and test | `tools/integrate.py:integrate_one()` | `set_status()` is a side-effect boundary that can fail independently of the merge. |
| Stall exit / guardian stop | `tools/pipeline_guardian.py:check_stall()` | `watchdog.py:run()` also declares SLOW/parallel decisions; both can act on the same stale package. |

## 5. Ranked proposals (value / effort)

1. **High / M — One package mover.** Make `relay_lease` the only module allowed to move `running → inbox/later/abandoned`. Turn `watchdog.py:requeue_abandoned()` and `pipeline_guardian.py:requeue_stalled()` into callers of one function; `orchestrate.py` keeps only `later → inbox` and roadmap cleanup. Add a test that no other file calls `os.replace` with `relay/running` as source.
2. **High / M — One budget state.** Make `budget_governor.decision()`/`flip()` canonical. Give `dream_router.budget_allows_plan()` the same `budget_read.read_budget_and_limit()` view. Delete `budget_decide.py:decide()` or make it a thin alias. Reduce `model_route.mode_from_lab()` to one mode file with migration fallback instead of four-way first-match.
3. **Medium-high / M — One console data layer.** Delete the duplicate `_*config*` functions from `agent-console-server.py` and import `agent-console-data.py:dispatch()` (or move the shared functions into one module both import). Add a test that the server and CLI return the same config payload.
4. **Medium / S — One ROADMAP writer.** Remove the direct fallback in `integrate.py:set_status()` and require `task_status.py --batch`. Keep `orchestrate.py:update_status()` for `STATUS.md` only. Add a test that integration status failure is visible and does not silently rewrite rows.
5. **Medium / S — Remove dead deciders.** Delete or document `budget_decide.py:decide()` and `router_select.py:select_lanes()`; name `pkg_validate.py` as the single package-validation entry point; fix the missing `time` import in `mode_cost.py:_read_json()`.
6. **Medium / M — Split the watchdog.** Extract `wake.py`, `requeue.py` and `route_use.py` from the 935-line `watchdog.py` without behavior change, then apply proposal 1. This lowers the risk that a wake edit silently breaks requeue.
7. **Low-medium / S — Docs canonicalization.** Mark one canonical release-roadmap document and move older `CHANGELOG-DRAFT-*` / `next-release.md` files into a clearly labelled history folder; regenerate `docs/manual/` after hook changes.

No owner decision is required for this analysis. All proposals are internal implementation choices and fit the package's `needs_owner: no` / `gate: pending` status.

## 6. Acceptance evidence

- Read-only inspection of the whole kit at `1d41a0e945cc7dc83acb4b665f174f65799d9935`; worktree was clean before writing this report.
- Counts used for scoring: `tools` 135 files, `project-template/Claude/hooks` 144 Python hooks, `user-level-hooks` 17, `tests` 310 Python files (`309` named `test_*.py`), `docs` 40 entries, `plan` 35 entries.
- All eight required areas scored; overall rounded mean reported.
- All major hand-over points listed in section 2; duplicated decisions and exact `file:function` names in section 3 and 4; every clearly multi-owner decision is marked.
- Ranked value/effort proposals in section 5.
- No personal path, email, token or island code is written in this report.
- No source, hook, config, test, doc or README file in the kit was modified by this analysis.
