# Free models in parallel on the MCP without wasting tokens (T-187 plan)

Plan only. No code, no editor call. Implementation is T-188. Written 2026-11-26 from the files named in each section.

## 1. The rule in one line

The UEFN editor is ONE process, so every live call goes through ONE queue with ONE executor. Free models never touch the editor: they work offline and in parallel on disjoint toolsets, and hand back files.

## 2. Inputs that already exist (real names)

| Input | What it gives this plan |
|---|---|
| `tools/model_health.py` | table `data/model-health.json`, one record per `provider/model`; states `untested / working / failing`; error classes `quota_429, paid_402, gone_404, server_5xx, timeout, other`; `due(store, now)`, `summary(store)`; `PROVIDER_WINDOWS` (groq per_minute, openrouter and google daily, cohere monthly) |
| `tools/model_keeper.py` | slow free-only probe, one per run, `DEFAULT_SETTINGS` `spacing_min 2, daily_quota 1000, quota_share 0.10, busy_min 10`; refuses paid providers (`PAID_PROVIDERS`) before any call; `workers_busy()` backs off while workers run |
| `tools/router_select.py` (package 408, branch `r1/pkg-408`, not yet on the release) | `select(store, ready, assignments_path, busy, budget_mode)` returns per package `status = selected / kept / parked / unrouted`, one model per package, round robin over healthy providers, assignments kept in `logs/router-assignments.json` |
| `data/mcp-tool-class.json` | 807 tools in classes `read 358, scratch 75, write 336, dangerous 38`; `golden` list = read-only tools proven unattended; an unknown verb defaults to write |
| `tools/mcp_battery.py` | runs a manifest `{"tests":[{id, tool, args, recipe, writes}]}` and writes one result file per test plus ledger rows; write tools need `--scratch-level` |
| `project-template/Claude/hooks/mcp_slots.py` | cross-process slot limiter, `UEFN_MCP_SLOTS` (default 1 once enabled), `acquire_slot / release_slot`, log `Claude/logs/mcp-slots.jsonl` |
| `tools/free_tokens.py` | counts free tokens (T-167) into `Claude/community/free-tokens.json` with `today, week, total, by_provider` |
| `tools/parse_nofit.py` | reads `NOFIT: <reason> | SPLIT: <packages>` from a result file |
| `data/tiers.json` | tier T1/T2/T3 per skill and agent |

## 3. Lanes

A lane is a set of toolsets owned by exactly one package at a time (disjoint), with one model pinned for the whole package. Toolset names are the `Toolset` part of `Toolset/Tool` in `data/mcp-tool-class.json`.

| Lane | Toolsets (examples) | Offline work a free model does | Never does |
|---|---|---|---|
| L-assets | `EditorToolset` asset and table tools, `DataTableToolset`, `CurveTableToolset` | read schemas, write manifests, classify results | write or delete assets |
| L-level | actor, level, device tools | manifest of read checks, result classification | place, move, remove |
| L-material | material, material instance, Niagara | manifests, recipe fix proposals | recompile, edit graphs |
| L-verse-ui | Verse, widget, MVVM | manifests, result classification | build, push |
| L-seq-anim | Sequencer and animation tools | manifests | any keying |
| L-misc | everything else | manifests | live calls |

Rules: two packages in flight may not share a toolset; a package that needs two lanes is split (NOFIT with `SPLIT:`). Classes `write`, `scratch` and `dangerous` appear in a manifest only with `writes: true`, and run only at the executor with the scratch level on; `dangerous` always waits for the owner.

## 4. What a free model does and does not do

Does (offline, parallel): read the tool schemas, write test manifests (the `mcp_battery.py` format), classify finished results (ok / rejected / no_answer, and why), propose recipe fixes as a diff file for review.
Does not: call the editor, write a recipe as `proven`, edit protected files, decide a write or dangerous call.
A proposal is never applied by the model that wrote it; the executor replays it and the result decides.

## 5. The queue and the executor

One executor (Cod or a script) is the only process that calls the editor. It takes queue files in order, one at a time, wrapped in `acquire_slot` / `release_slot` with `UEFN_MCP_SLOTS=1`.

Queue folder: `Claude/relay/mcpq/` with `pending/`, `running/`, `done/`, `failed/` (one file per job, moved by rename, so a crash leaves it in `running/` and the executor puts it back on start).

Queue file format (fixed, JSON, name `<seq>-<lane>-<pkg>.json`, `seq` zero padded to 6 digits, the order of the queue):

```
{
  "format": 1,
  "id": "q-000123",
  "seq": 123,
  "lane": "L-assets",
  "package": "pkg-NNN",
  "model": "provider/model",
  "manifest": "path to a mcp_battery manifest",
  "writes": false,
  "scratch_level": false,
  "created": "ISO UTC",
  "state": "pending | running | done | failed | parked"
}
```

Result: `done/<name>.result.json` = the `mcp_battery.py` output directory plus `{"id", "state", "ok", "no_answer", "rejected", "started", "finished"}`. Any other field is ignored; a file without `format: 1` is refused and moved to `failed/` with a reason line.

Order: `seq` ascending; read-only jobs may be grouped but never run in parallel; a `writes: true` job runs alone, after the editor project name is verified. If the editor is down, the executor waits with `uefn_mcp.py wait --max 3600` and keeps the queue.

## 6. Pinning, routing and NOFIT

- One model per package, kept for the whole package and across restarts: `router_select.select()` stores it in `logs/router-assignments.json` (status `kept`).
- Parallel packages go to different providers (round robin over healthy ones), at most 5 at a time, so five runs do not hit one 429.
- A model whose health record is `failing` leaves the rotation until `next_test`; a `quota_429` model is skipped until the provider window resets.
- **PAID mode (Plan, then free):** paid plan used until block percentage reached, then free models; T3 packages wait (parked).
- **MIXED mode:** work on free models, paid plan only for safety check, else local verdict.
- **FREE mode:** free models only, no paid plan used.
- `paid_402` models are never used for lanes. In PAID mode, the paid plan is for T3 packages only and a T3 package at the limit is `parked`, never failed.
- NOFIT: a package that cannot fit (needs two lanes, needs a toolset held by another package, schema unreadable) answers `NOFIT: <reason> | SPLIT: <smaller packages>`, read by `tools/parse_nofit.py`. A NOFIT is not a failure and costs no retry.

## 7. Limits per provider

Real numbers come from the health table, not from this page. Defaults to use until a measured value exists:

| Provider | Window (`PROVIDER_WINDOWS`) | Rule |
|---|---|---|
| groq | per minute | at most 1 package in flight; space calls, on 429 wait the window |
| openrouter | daily | at most 2 in flight; stop the provider for the day on `quota_429` |
| google | daily | at most 2 in flight |
| cohere | monthly | 1 in flight; use only for T1 classification |
| other free | daily (default) | 1 in flight until measured |

The keeper keeps probing on its own schedule (`spacing_min`, `daily_quota`, `quota_share`: probes use at most 10 percent of a provider daily quota) and skips while workers are busy (`busy_min`).

## 8. Free token accounting (T-167)

Every lane job writes one ledger row (provider, model, tokens in, tokens out, package, lane, day). `tools/free_tokens.py` sums them into `free-tokens.json` (`today, week, total, by_provider`). The token meter must show every provider that ran. Probe tokens from the keeper count too, under the lane name `keeper`. A model that reports zero tokens is counted from the character length of prompt and answer, labelled `estimated`.

## 9. Package contract per lane

Every lane package command file has the seven fields of `docs/PACKAGE-TEMPLATE.md` plus:

```
lane: L-assets            one lane only
toolsets: A,B             the disjoint toolsets it owns (must not appear in another running package)
needs_mcp: no             free lane packages never need the live editor
model: provider/model     filled by router_select, then kept
output: path              manifest or proposal file, never a recipe write
ACCEPTANCE: manifest passes mcp_battery load_manifest; every tool exists in mcp-tool-class.json; write tools carry writes:true
report: max 3 lines: branch, sha, tests passed/total, what is still manual
```

Per lane, the output is: a manifest file, a results classification file (`classify-<lane>.json`), a recipe fix proposal (`proposal-<lane>.md`). The executor job that follows is a separate queue file with the same `lane` and `package`.

## 10. Acceptance of T-187, with evidence

| Acceptance (ROADMAP T-187) | Where |
|---|---|
| names the lanes | section 3 |
| names the queue | section 5 (folder, states, one executor, `mcp_slots.py`) |
| names the limits | sections 6 and 7 |
| each lane has a package contract | section 9 |
| the queue file format is fixed | section 5 (`format: 1`, field list) |

## 11. For T-188 (build order)

1. Queue module with the file format and the executor loop (test with a fake `call`).
2. Manifest generator per toolset from `mcp-tool-class.json`; two fake toolsets in two packages in parallel; the queue runs them in order.
3. Hook the router: lane packages take `router_select.select()`; add the lane and toolset disjoint check.
4. Token meter by provider through `free_tokens.py`.
