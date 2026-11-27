# How the release runs

Who does what between a roadmap row and a released version, which file each role reads and which it writes.
Every role below is plain code, run by the pipeline guardian (one cycle every few minutes) or by a command; none of them is an agent or a skill, so the Architecture page shows them as nodes.

## The roles

| Role | Code | Reads | Writes |
|---|---|---|---|
| Director's Cut | `tools/dc_auto.py`, `tools/dc_rows.py`, rules in `docs/DIRECTORS-CUT-RULES.md` | `plan/analysis-rows.json`, `scratch/T-028-proposal.md`, `plan/intake/*`, the roadmap | up to five new roadmap rows (after a `.bak-DC-<stamp>` copy), `plan/DC-LOG.md`, `plan/QUEUE.json` through the PM |
| Auditor | `tools/auditor.py` | `plan.json`, the proposed `QUEUE.json` | a result file `{approved, reasons, rejects}`; exit 0 approves, 1 rejects; each reject has UNIT, VERDICT, REASON, EVIDENCE, SCOPE |
| Product Manager | `tools/pm_queue.py` (builds the queue), `tools/pm_routine.py` (one pass) | `plan.json`, `relay/inbox`, `relay/running`, `relay/done`, `relay/later`, `logs/orchestrator.log`, `logs/cod-activity.jsonl` | `QUEUE.json`; with `--apply` it only moves files from `relay/later` to `relay/inbox` |
| Orchestrator | `tools/orchestrate.py` | the roadmap, `relay/*` | moves finished packages to `relay/done`, refills `relay/inbox`, one line in `logs/orchestrator.log`, the ORCHESTRATOR block in `plan/STATUS.md` |
| Gate | `tools/gate.py` | `plan.json`, the package state | PASS, FAIL or BLOCKED per task (second identical failure = BLOCKED); a reject prints UNIT, VERDICT, REASON, EVIDENCE and SCOPE (fix this unit only), a batch check returns only the rejected units, three failed corrections go back to the planner as a plan problem |
| Integration | `tools/integrate.py` | local branches `r1/*` and `r2/*` | merges a branch into the release branch only when the suite passes; never pushes, tags or bumps |
| Guardian | `tools/pipeline_guardian.py` | `pipeline.*` in `Claude/config/kit-settings.json` | `logs/pipeline-guardian.log`, the heartbeat `logs/pipeline-guardian.json` |

## The order of one cycle

1. The guardian wakes and runs the components of `pipeline.components` in order: `orchestrate`, `watchdog`, `pm_routine`, `dc_auto`, `brain_hot_update`.
2. The Orchestrator moves what finished and asks Integration to merge the branches whose suite is green.
3. The PM (`pm_routine.py`) counts `relay/inbox` plus `relay/running` against the parallel cap (3), reports a package started three times as LOOP, and moves the next parked package from `relay/later` to `relay/inbox`.
4. The Director's Cut (`dc_auto.py`) turns new ideas into at most five roadmap rows. A row only enters if the Auditor approves the replan; owner-only items and duplicates are dropped.
5. A worker picks the package from `relay/inbox`, the Gate checks the acceptance, the planner marks the row Done.

A step that is not installed is skipped with one line in the guardian log; it never stops the cycle.

The cycle also has these rules (all in 1.124.60 except the batch merge, which was already there and was not described):

- **Several branches in one go.** Integration can merge up to N branches in one temporary worktree and run the suite once (`integrate.py --batch N`; the default 1 keeps one branch at a time). If the batch is red it is split in halves until the bad branch is found, so one broken branch does not block the others.
- **The queue refills itself.** When the inbox is empty the Orchestrator takes the next packages from the active roadmap releases, so it no longer stays empty overnight.
- **Free models by tier and health.** Each ready package is given a model from its tier and from the model health table; the same package keeps its model across restarts, parallel runs rotate over healthy providers, and the paid plan is used only for the hardest tier (a package waiting for the plan limit is parked, never marked failed).
- **The watchdog explains itself.** Every decision of the watchdog is one line in its log (what it saw and what it did). The OpenCode wake keeps a lease with its process, session and log, so a wake that died is replaced instead of left hanging, and a package is put back in the queue when its lease is lost.
- **MCP jobs in order.** MCP jobs from free models go through one queue, one at a time, in order; after a crash the running job goes back to the front.
- **Architecture end to end.** The Architecture page follows a package from the relay through the router and the worker to the gate, from the package events the tools now write.
- **Progress probe no longer requeues started packages (499).** The progress probe checks the health of running work and only reports; it does not requeue packages that have already started.
- **Model keeper fix (489).** The model keeper refuses paid/unknown-price models before any request is made; the allowed free-provider catalog lives in a file; parallel jobs spread over healthy providers.
- **Hot cache fix (496).** The hot cache is rebuilt on every pipeline cycle instead of once, so model health and package state are current when the PM picks the next package.
- **Guardian / watchdog repair (493, 500).** The guardian's heartbeat and the watchdog's lease are now consistent; a dead wake is replaced, not left hanging. The watchdog log line format is stable.
- **Single model decision point (472).** One place chooses the model for a package (tier + health + mode), instead of separate choices scattered in the PM, the router and the worker.

## Where the tools live

The tools of the PM, the Director's Cut and the Auditor are shipped to every project in `Claude/tools/` (`pm_routine.py`, `pm_queue.py`, `auditor.py`, `dc_auto.py`, `dc_rows.py`, `plan_json.py`). The guardian looks in the project first and in the kit second. The pipeline settings of a project hold step names, never an absolute path; a path outside the project and the kit is ignored with one line in the log and the kit tool is used instead.

The Orchestrator, Gate, Integration and Guardian stay in the kit (`tools/`): they work on the kit repository and its branches, not on one island.

## What the Architecture page shows

Three nodes with a live badge, read from `logs/pipeline-guardian.log` and the relay folders:

- Product Manager: result of the last pass and how many packages wait in `relay/later`.
- Director's Cut: result of the last pass, or "not installed".
- Auditor: installed or not, and the result of the last Director's Cut pass it took part in.

The badge turns active when the last pass is younger than the page's activity window.

## Check it

- `python tests/test_release_wiring.py` exits 0.
- `python tools/pm_routine.py <Claude folder>` prints the PM report without changing anything (no `--apply`).
