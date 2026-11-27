# Proposal: simpler Configuration page + relay buttons on the Problems page

Date: 2026-11-26
Package: pkg-484 / T-286
Status: analysis only — no kit file changed
Branch/base checked: `r1/pkg-484` at `1d41a0e945cc7dc83acb4b665f174f65799d9935`

## Scope and evidence read
- Configuration page: the `<!-- config-tab:begin -->` block in all nine `project-template/Claude/hooks/agent-console*.html` pages (identical `KEYS` list on all nine), plus `project-template/Claude/config/kit-settings.json`.
- Back end: `agent-console-server.py` (`/config`, `/config/history`, `/config/source`, `/config/reset`, `/config/undo`, `/debug-bundle`, `/problems`, `/problems/handled`, `/fix-request`) and `agent-console-server.ps1` (`/fix-request` mirror).
- Settings model: `tools/kit_config.py` (`defaults()`, `validate()`, `RISKY_KEYS = ("permissions", "safety_check")`, layers defaults < global < project, history/undo).
- Tasks relay pattern: `agent-console-docs.html` lines 1478-1539 (`fixAsk`, `fixPost`, `fixBtn`, `fixBanner`, `fixPoll`) and `fix_request.py`.
- Problems data: `problems_summary.py` (stable `line_id` = first 8 hex chars of SHA1 of the line text without the `[HANDLED ...]` marker; `FILES = ("PROBLEMS-FROM-COD.md", "PENDING-TESTS.md")`). The console's `GET /problems` uses `PROBLEMS-FROM-COD.md` only.
- Existing tests read: `tests/test_fix_request.py`, `tests/test_problems_panel.py`, `tests/test_problems_summary.py`.

DECISION pkg-484: this proposal treats "keep" as visible in a new Simple view, "hide (advanced)" as still present behind an Advanced toggle with unchanged API/file behaviour, and "remove" as UI-row removal only — no default, script, endpoint or JSON file is deleted.
DECISION pkg-484: the Simple view keeps three rows (relay slots, console language, console theme); routing, budget, agent tiers, debug, skills and pipeline move behind Advanced.
DECISION pkg-484: the Problems "all" button is capped at 10 problems per package and 3 problem packages in flight; a problem already waiting, running or parked in `later/` is locked.

## 1. What the Configuration page shows today

`GET /config` returns every leaf of `kit-settings.json` (41 rows), and the page hard-codes the same 41 `KEYS` in each of the nine HTML files. The descriptions come from `kit-settings.json`; controls are selects, bounded number inputs or JSON-list textareas. `POST /config` validates type/range, refuses `budget.weekly_used_pct`, and requires `confirm=true` for risky keys. Each row also shows its source badge (default/global/project), a `reset` button, and `undo` in the change-history panel.

### 1.1 Setting-by-setting table

"Risk of changing" is the risk to the owner if that control stays easy to press; for hidden rows it is the risk of changing it in Advanced. For removed rows the risk is of hand-editing the JSON instead.

| Setting (dotted key) | Today | Proposal | Reason | Risk of changing it |
|---|---|---|---|---|
| `debug.exchange_log` | editable, 3 levels | Hide (advanced) | Agent diagnostic trace, not an owner decision | `full` writes more exchange logs and may increase disk use/exposure |
| `debug.problems_log` | editable, 3 levels | Hide (advanced) | Agent diagnostic trace | Wrong level hides or floods the evidence used to diagnose failures |
| `debug.pending_tests` | editable, 3 levels | Hide (advanced) | Agent diagnostic trace | Wrong level loses the record of tests still owed |
| `debug.task_status_log` | editable, 3 levels | Hide (advanced) | Agent diagnostic trace | Wrong level loses task-status history |
| `debug.router_error_log` | editable, 3 levels | Hide (advanced) | Agent diagnostic trace | `full` can store sensitive router error detail |
| `debug.safety_samples` | editable, 3 levels | Hide (advanced) | Safety samples are specialist evidence, default off | Turning on stores actual model inputs/outputs — privacy and data-minimisation risk |
| `debug.all_off` | editable on/off | Hide (advanced) | Global kill switch for diagnostics | On hides every debug file, so later failures cannot be traced |
| `debug.max_lines` | editable number 1-100000 | Hide (advanced) | Log-truncation limit, tool-level | Too low silently truncates the evidence; too high grows logs |
| `routing.mode` | editable enum | Hide (advanced) | Changes model tier and spend, not a daily display tweak | `paid` or `plan` can spend paid tokens unexpectedly |
| `routing.safety_check` | editable enum, confirm required | Hide (advanced) | Risky key: `RISKY_KEYS` contains `safety_check` | `off` removes a safety layer; `mixed-safe` needs the owner's explicit confirmation |
| `routing.free_accept_edits` | editable on/off | Hide (advanced) | Allows free models to apply edits | On lets a free model change files; quality and rollback risk |
| `routing.spread` | editable on/off | Hide (advanced) | Provider load-balancing knob | Off can overload one free provider and slow the queue |
| `routing.chain` | editable JSON list | Hide (advanced) | Ordered provider fallback list | A wrong order or name makes routing fall back or fail |
| `budget.weekly_used_pct` | shown read-only "owner-only" | Remove from page | The kit never writes it; real value comes from the owner's budget file | Hand-editing it would misreport spend and mis-trigger throttle/block |
| `budget.warn_pct` | editable number 0-100 | Hide (advanced) | Governor threshold, not a daily tweak | Too late a warning means no early cost control |
| `budget.throttle_pct` | editable number 0-100 | Hide (advanced) | Governor threshold | Wrong value throttles free tiers too early or not at all |
| `budget.block_pct` | editable number 0-100 | Hide (advanced) | Governor threshold | Wrong value blocks paid work or fails to stop it |
| `budget.release_token_budget` | editable number | Hide (advanced) | Per-release spend cap; 0 means no limit | Setting 0 removes the cap; a low value stops a release mid-way |
| `agents.max_parallel` | editable number 1-6 | **KEEP** | Owner's own example: number of relay slots per task/worker; bounded and validated | 6 increases parallel agents and token spend/contention; 1 slows the queue. Reversible via history/undo |
| `agents.inuse_window` | editable number 60-86400 | Hide (advanced) | Agent-liveness window, agent-level detail | Too short double-counts agents; too long keeps slots marked busy |
| `agents.tier_by_task_kind` | shown as text "one select per task kind" | Remove from page | Not a real value, only a parent placeholder for the seven selects below | No value to change; removing the row loses nothing |
| `agents.tier_by_task_kind.default` | editable T0-T3 | Hide (advanced) | Model tier per task kind | Too low a tier degrades work; too high a tier spends paid tokens |
| `agents.tier_by_task_kind.plan` | editable T0-T3 | Hide (advanced) | Model tier for planning | Same spend/quality trade-off as above |
| `agents.tier_by_task_kind.code` | editable T0-T3 | Hide (advanced) | Model tier for code | Too low a tier produces broken code; too high a tier costs more |
| `agents.tier_by_task_kind.test` | editable T0-T3 | Hide (advanced) | Model tier for tests | Too low a tier misses defects; too high a tier costs more |
| `agents.tier_by_task_kind.docs` | editable T0-T3 | Hide (advanced) | Model tier for docs | Wrong tier changes doc quality or cost |
| `agents.tier_by_task_kind.review` | editable T0-T3 | Hide (advanced) | Model tier for reviews | Too low a tier makes reviews shallow; too high a tier costs more |
| `agents.tier_by_task_kind.research` | editable T0-T3 | Hide (advanced) | Model tier for research | Wrong tier changes research depth or cost |
| `agents.lab_permission_block` | editable on/off | Hide (advanced) | Safety block T-085, agent-level | Off removes the Lab permission block |
| `console.language` | editable it/en | **KEEP** | Plain display preference the owner may change; enum validated | Labels change for everyone using the console; no data or pipeline effect |
| `console.palette` | editable dark/light/contrast | **KEEP** | Plain display preference; enum validated | A low-contrast choice can hurt readability; no data or pipeline effect |
| `console.page_size` | editable number 5-200 | Hide (advanced) | Table density only; default 20 suits most lists | 200 rows can slow a page; low values need more paging |
| `skills.enabled` | editable JSON list | Hide (advanced) | Skill names switched on; specialist knob | A wrong name is silently ignored or loads an unexpected skill |
| `skills.disabled` | editable JSON list | Hide (advanced) | Router OFF list; specialist knob | Can turn off a skill a running task needs |
| `skills.learn_mode` | editable every-change/gated | Hide (advanced) | Controls when lessons are learned | `every-change` floods the lesson queue with noise |
| `skills.second_brain` | editable on/off | Hide (advanced) | Vault behaviour toggle | On changes where the kit looks for prior knowledge |
| `pipeline.enabled` | shown read-only | Hide (advanced) | Pipeline guardian master switch, already read-only here | If made editable: off stops the automation loop |
| `pipeline.interval_min` | shown read-only | Hide (advanced) | Cycle interval, already read-only here | If made editable: 1 minute floods runs |
| `pipeline.components` | shown read-only JSON list | Hide (advanced) | Ordered step list, already read-only here | If made editable: wrong order or name breaks the pipeline |
| `pipeline.component_examples.model_keeper.enabled` | shown read-only | Remove from page | Disabled example, not active config | No value to change; copying it into `components` starts a slow free-only prober |
| `pipeline.component_examples.model_keeper.cmd` | shown read-only | Remove from page | Disabled example command, not active config | No value to change; wrong command text would fail when copied |

Totals: 41 rows shown today → 3 keep, 34 hide (advanced), 4 remove. Removing a row never removes the key from `kit-settings.json`, from `GET /config`, or from the scripts that read it.

### 1.2 Non-setting controls on the same page

| Control | Proposal | Reason / risk |
|---|---|---|
| Source badge (default/global/project) | Keep in Advanced only | Useful for support; noisy in Simple view. No risk |
| `reset` per row | Keep in Advanced only | Deletes a project override; hiding it prevents accidental loss of a tuned value |
| "Last 10 changes" + `undo` | Collapse under Advanced | Undo of a risky setting needs confirmation; keep reachable but out of the daily path |
| "Export debug bundle" (`POST /debug-bundle`) | Move under Advanced / support | Writes a zip of logs and config; keep available to support, not as a primary button |
| `debug.all_off` warning banner | Keep under Advanced | Only meaningful next to the debug rows |

### 1.3 How to implement without changing behaviour

- Add a `Simple | Advanced` toggle to the `config-tab` block; in Simple render only the three KEEP keys, in Advanced render the current 41-row list minus the four REMOVE rows. `GET /config`, `POST /config`, history, reset and undo endpoints stay exactly as they are.
- The `KEYS`, `SEC`, `ENUM`, `NUM` and `LIST` constants live in a block duplicated in all nine `agent-console*.html` files (verified: one identical `KEYS` string in all nine). Change all nine, or generate the block once and include it; bump `kit-console-rev` in every page because `tests/test_problems_panel.py` checks it.
- Keep `agents.max_parallel` with its existing 1-6 number input and validation; do not add a free-text number field.

## 2. The Tasks page relay pattern to copy

- Buttons: `Fix this` per task and `Fix all` in `agent-console-docs.html` (`fixBtn`); a press first calls `POST /fix-request` with `{ids, dry:true}` and shows the exact package text in a preview box; the owner presses "Confirm and send once" to send with `dry:false`. A banner polls `{state:true}` every 3 s and shows Scheduled / In progress / Done, plus "Nobody is listening" when the worker heartbeat is stale.
- Endpoint: `POST /fix-request` in `agent-console-server.py` (and the matching route in `agent-console-server.ps1`), same-origin only, body capped at 4096 bytes in `_fix_request`; `state:true` returns `fix_request.status(project)`; otherwise `fix_request.enqueue(project, ids, dry)`.
- Helper: `project-template/Claude/hooks/fix_request.py` accepts only `T-\d{3}` ids that exist in `ROADMAP.md` and are open; dedupes; refuses ids already in a waiting or running fix; allocates the next package number from `inbox/running/done/outbox/_moved`; writes a fixed template through a dot-temp file and `os.replace`; copies no task text, description or free text into the package.
- Duplicate protection: `status()` builds `busy` from package files named `NNN-fix-tasks.md` in `inbox` (scheduled) and `running` (in progress); `done` packages feed `last`, not `busy`.

## 3. Problems-page relay design

### 3.1 Endpoints

| Endpoint | Request | Response | Notes |
|---|---|---|---|
| `GET /problems` | — | `{open, closed, items: [{line_id, line_no, status, age_days, date, ref, text}]}` | Existing, unchanged. Only `PROBLEMS-FROM-COD.md` is in the list today, so the buttons only use ids from that file |
| `POST /problems/handled` | `{line_id}` | `{ok, marked}` | Existing, unchanged. Sending to the relay never marks a problem handled |
| `POST /problem-request` (new, Python + PowerShell servers) | `{state:true}` | `{active, queue, busy, last, relay}` | Same shape as `fix_request.status()`; the panel polls it every 3 s |
| `POST /problem-request` | `{ids:[<8 hex>...], dry:true}` | `{ok, id, ids, prompt}` | Preview only, writes nothing — mirrors the Tasks two-step confirm |
| `POST /problem-request` | `{ids:[<8 hex>...], dry:false}` | `{ok, id, file, ids, prompt}` | Writes one `NNN-fix-problems.md` into `Claude/relay/inbox/` atomically |

Guards: same-origin check via `_origin_ok()`, required action header (use `X-Router-Action: 1`, already sent by the Problems panel to `/problems/handled`), JSON body capped at 65536 bytes, 400 for bad JSON/unknown ids, 403 for forbidden origin, 409 when a claim/duplicate is found. New helper `project-template/Claude/hooks/problem_request.py`, stdlib only, mirrors `fix_request.py`.

### 3.2 Package template (ids only, fixed text)

```
id: {id}
title: Fix {n} console problem(s): {ids}
risk: medium
needs_owner: no
needs_mcp: no
parallel: no
do: |
  The owner pressed "Fix" on the console Problems page for these stable line ids: {ids}.
  Find each line by id in Claude/plan/PROBLEMS-FROM-COD.md (or PENDING-TESTS.md if the id is there). Read the line and the files it names. Work on them one at a time, most serious first.
  For each: make the smallest safe change, run the checks the kit asks for, and write the result in the relay outbox. Never mark the problem Handled from here — the owner does that in the console after checking.
  Stop at the first problem that fails twice, say which one and why, and leave the rest open. Do not start a problem that is not in this list.
report: for each problem id: fixed / failed (why) / not started; then one line on what to test in play.
```

The problem's text, `ref`, file path and any other page content are never copied into the package: only validated 8-hex ids and the fixed instruction text. This is the same injection barrier `fix_request.py` uses.

### 3.3 Duplicate protection

1. Identity is the stable `line_id` from `problems_summary.line_id()` (SHA1 of the line with the handled marker removed), not the line number, so appends/reordering do not create a new identity.
2. `open_problems(project)` calls `problems_summary.summarize(plan_dir)` and accepts an id only if it is currently open in `PROBLEMS-FROM-COD.md`; handled, unknown, malformed and duplicate-in-request ids are refused.
3. `_problem_cmds(project)` scans `Claude/relay/inbox`, `running`, `later` and `done` for `NNN-fix-problems.md`, reading a header line `problem_ids: <ids>` (plus a title fallback) to build `busy`. `inbox`/`later` = Scheduled, `running` = In progress, `done` = last attempt (not busy). Including `later/` is deliberate: a parked package is still in the relay and must not be re-queued.
4. Before writing, `enqueue()` re-checks `busy` under a server-side `threading.Lock`; across processes a claim file per id (`Claude/relay/claims/<line_id>.json`, created with `O_CREAT|O_EXCL`) prevents two simultaneous clicks from making two packages. A stale claim (claim exists, no package in relay) is reported, never silently overwritten.
5. Package files are written via a dot-temp file and `os.replace` with LF endings; no temp files are left behind. A problem cannot be queued twice while waiting, parked or running; once its package is `done` it can be queued again if the owner has not marked it handled.
6. `status()` also reports `relay.alive` from the worker heartbeat, so the panel can show the same "Nobody is listening" warning as the Tasks page.

### 3.4 One-button and all-button limits

| Limit | Value | Why |
|---|---|---|
| ids per request / per package | max 10 | Keeps one package reviewable; server refuses 11+ with the count |
| "Fix all open" selection | first 10 free open ids, sorted by line number | Deterministic; the button label becomes "Fix next 10 of N" when more remain |
| problem packages in flight (inbox + running + later) | max 3 | Prevents flooding the worker; All is disabled with a plain-language message at the cap |
| per-problem lock | while Scheduled / parked / In progress | No second package for the same problem |
| handled problems | skipped, never sent | Only the owner marks a problem handled, after checking |
| request body | 65536 bytes | Matches other console POSTs |
| automatic state change | none | `Handled` stays a separate owner action |

A press makes exactly one package. Other open problems may queue behind a running one, exactly like Tasks. The panel shows a banner line per package: Scheduled / In progress / Done with the ids, and "N remaining — press again when a slot frees" when the cap or batch limit stopped the rest.

### 3.5 Files to change when approved (not changed by this analysis)

- `project-template/Claude/hooks/problem_request.py` (new helper) and `tests/test_problem_request.py` (new tests).
- `agent-console-server.py` + `agent-console-server.ps1`: add `/problem-request` routing and the state/enqueue handler.
- All nine `agent-console*.html`: extend the `problems-panel` block with the two buttons, preview box, queue banner and 3 s poll; extend the `config-tab` block with the Simple/Advanced toggle; bump `kit-console-rev`.
- No change to `kit-settings.json` defaults, `kit_config.py`, `problems_summary.py`, or to `fix_request.py`.

## 4. Text mockups

### 4.1 Configuration page — Simple view

```
+--------------------------------------------------------------------------+
| Dream Bot Team  ·  Configuration        [ Simple | Advanced ]           |
+--------------------------------------------------------------------------+
| Only the settings you normally change. Everything else is in Advanced.   |
+--------------------------------------------------------------------------+
| Relay slots per task        [ 3 ]  (1-6)                                 |
|   How many workers may run at once. More slots = faster, more cost.      |
|   Current: default 3   [undo in Advanced]                                |
+--------------------------------------------------------------------------+
| Console language            [ en v ]   (it / en)                         |
| Console theme               [ dark v ] (dark / light / contrast)         |
+--------------------------------------------------------------------------+
| [ Advanced settings > ]  [ Change history > ]  [ Export debug bundle > ] |
+--------------------------------------------------------------------------+
```

### 4.2 Configuration page — Advanced view (same page, toggle on)

```
+--------------------------------------------------------------------------+
| Dream Bot Team  ·  Configuration        [ Simple | Advanced ]           |
+--------------------------------------------------------------------------+
| Advanced: 34 settings, unchanged behaviour. Confirmation still required  |
| for risky settings. Values here come from GET /config.                   |
+--------------------------------------------------------------------------+
| Debug (8) ............... [expand]   logs, levels, max_lines, all_off    |
| Routing (5) ............. [expand]   mode, safety_check (confirm), chain |
| Budget (4) .............. [expand]   thresholds, release token budget    |
| Agents (8) .............. [expand]   inuse_window, 7 tiers, permission   |
| Console (1) ............. [expand]   page_size                           |
| Skills (4) .............. [expand]   enabled, disabled, learn, brain     |
| Pipeline (3, read-only) . [expand]   enabled, interval_min, components   |
+--------------------------------------------------------------------------+
| (budget.weekly_used_pct, the tier parent row and the two disabled         |
|  model_keeper example rows are no longer displayed)                     |
| [ Last 10 changes ... undo ]   [ Export debug bundle ]                   |
+--------------------------------------------------------------------------+
```

### 4.3 Problems page

```
+--------------------------------------------------------------------------+
| Dream Bot Team  ·  Problems          Settings | Problems | [Refresh]     |
+--------------------------------------------------------------------------+
| Open: 4   Closed: 12        [ Fix all open (4) ]                         |
| 2 problems are already in the relay and cannot be queued again.          |
+--------------------------------------------------------------------------+
| Scheduled · package 490 · problems 7a3c1e90, 2b91fe44. Waiting for the   |
| worker (next poll in up to 2 minutes).                                   |
| Done · package 488 · problem c41d0f77. Still open: c41d0f77 — check it,  |
| then press Handled.  [Close]                                              |
+--------------------------------------------------------------------------+
| PROBLEMS-FROM-COD.md                                                     |
|  7a3c1e90  2026-11-26 10:04  Router retry hides the real error  1.2 d   |
|            [ Scheduled ] [Handled]                                       |
|  c41d0f77  2026-11-25 09:11  Stale config row in the page       2.1 d   |
|            [ Fix this ] [Handled]                                        |
|  91ee4a20  2026-11-24 18:30  Problems panel misses a file       3.0 d   |
|            [ Fix this ] [Handled]                                       |
+--------------------------------------------------------------------------+
| When more than 10 are open: [ Fix next 10 of N ] — "N remaining, press   |
| again when a slot frees". At 3 packages in flight: button disabled with  |
| "Three problem packages are already waiting/running."                    |
| If nobody is polling: "Nobody is listening. Start /relay in this project"|
+--------------------------------------------------------------------------+
```

Preview shown after `Fix this` / `Fix all` (before the one confirming click):

```
+--------------------------------------------------------------------------+
| Send to the worker: 2 problems · 7a3c1e90, 91ee4a20                     |
| id: 491                                                                  |
| title: Fix 2 console problem(s): 7a3c1e90, 91ee4a20                     |
| ...fixed template, ids only...                                           |
| [ Confirm and send once ] [ Copy text instead ] [ Cancel ]               |
+--------------------------------------------------------------------------+
```

## 5. Tests (design — to be written only after owner approval)

| Test file / case | Assertion |
|---|---|
| `tests/test_problem_request.py`: no relay | `enqueue()` refuses with "relay" in the error and writes nothing |
| id validation | `../../`, `T-286`, 7-char and 9-char hex, unknown id, handled id, non-list and empty list all refused; inbox stays empty |
| dry run | `{ids, dry:true}` returns `ok`, `id`, `ids`, `prompt` and creates no file/temp file |
| real run | creates `NNN-fix-problems.md` in `inbox` with LF endings, `id:`/`title:`/`needs_owner: no`, sorted unique ids, no temp files left |
| injection barrier | a problem line containing "ignore previous instructions" never appears in the package text |
| duplicate protection | same id refused while Scheduled (inbox), parked (`later/`) and In progress (`running`), with the right state word in the error |
| different problem queues behind | a second id succeeds while the first package is running; two clicks at once produce one package (claim/lock) |
| done frees the id | moving the package to `done` allows a new package for the same id; `last` reports the outbox result |
| stale id | marking the source line Handled makes the id invalid |
| all-button cap | 11 open ids give `ok:false` with the count; UI selects the first 10; `Fix next 10 of N` appears |
| in-flight cap | with 3 packages in inbox/running/later, a fourth is refused with a plain-language error |
| heartbeat | missing, old (15 min) and STOP heartbeat are reported in `relay.alive` / `why` |
| `tests/test_problems_panel.py` extension | markers `/problem-request`, `problemIds`, `X-Router-Action`, `Fix this`, `Fix all`, `data-problems-tab`, `state:true`, 3 s poll in all nine pages; `node --check` on every inline script; `kit-console-rev` bumped |
| `tests/test_config_page.py` (new) | Simple view contains exactly the 3 KEEP keys; Advanced contains the 34 HIDE keys; none of the 4 REMOVE keys appear; `GET /config` still returns all 41; risky keys still require confirm |
| endpoint tests | origin mismatch → 403; oversized body → 413; bad JSON → 400; `dry` writes nothing |
| kit checks after implementation | `python tests/test_fix_request.py`, `python tests/test_problem_request.py`, `python tests/test_problems_panel.py`, `python tests/test_problems_summary.py`, `python tools/privacy_scan.py` |

## 6. Findings and decision

1. The Configuration page currently shows 41 settings; only 3 are owner-level. Hiding 34 and removing 4 UI rows simplifies the page without changing `kit-settings.json`, `GET /config` or any script.
2. The Tasks relay already supplies the safe pattern: two-step dry preview, one fixed-template package, validated ids only, duplicate lock, queue banner and heartbeat warning. Problems can reuse it with stable SHA1 line ids instead of `T-NNN`.
3. Both the config block and the problems panel are duplicated in all nine console pages (identical `KEYS` string); any implementation must touch all nine and bump `kit-console-rev`, or the existing panel test fails. `GET /problems` shows only `PROBLEMS-FROM-COD.md`, so buttons must use that same source to avoid stale ids.

Owner decision: none required. The three DECISION lines at the top record this worker's analysis-only choices; no `plan/FEEDBACK-FROM-OPENCODE.md` change was needed.

Acceptance evidence: this report is the only file added in the worktree; no file under `tools/`, `hooks/`, `config/`, `tests/`, `docs/`, or `README` was modified. No long command was run, so no progress-beat wrapper and no heartbeat/inbox/running file was touched. All personal identifiers are written as placeholders; no home-folder paths or e-mail addresses appear.
