# 2x2 benchmark — fixed 4-task package (T-042, P0-R4)

Local, offline tool. Simulated data only: no keys, no paid calls, no network, no editor/MCP.
It reports numbers; it makes no real benchmark claims and does not make the keep/kill decision.

## Design

- Fixed package: `task_1`, `task_2`, `task_3`, `task_4` (never changed after registration).
- Two factors: model tier (`free` / `paid`) x phase (`before_r1` / `after_r1`) = 4 cells, 16 runs per package.
- Metrics: `pass` (task completed, 0/1) and `score` (normalized quality, 0-1).
- Loss per metric per phase: `loss% = 1 - free score / paid score`, where the score is the mean over pure runs in that cell.
- Raw counts are shown next to every score as `sum/n`, so each loss% is traceable to its numerator and denominator.

## Pre-registered keep/kill rule — fixed in writing BEFORE any data is collected

Registered 2026-11-22, before any data is collected. Do not rewrite it after seeing results.

```
KEEP only if loss% <= 5.0 on every metric in both phases; otherwise KILL. Mixed or unpinned rows are dropped before scoring. The owner records the decision after the table is produced.
```

The same string is hard-coded as `KEEP_KILL_RULE` in `tools/bench_2x2.py` and printed at the top of every table.
The tool never applies the threshold to produce a verdict: no real paid runs exist here, and the final decision remains the owner's.

## Pure runs only

A run is pure only when all of the following hold:

- `pinned` is `true` (pinning enforced),
- `model_start` and `model_end` are present, non-empty and identical — one model from start to end,
- task, tier, phase and both metrics have valid values for the fixed package.

Rows with different start/end models are **mixed** and rejected; unpinned rows are rejected too.
Rejected rows are excluded from every cell and every score, and are reported as a raw count under the table
(`Rejected rows: mixed=N unpinned=N invalid=N`). `append_history` validates the whole batch before writing,
so a single mixed row leaves the history file untouched.

## History

History is append-only JSONL at a **caller-supplied path outside the repo** (and outside every branch/worktree),
so it survives branch switches and is never overwritten. The tool refuses any path inside its own repo.
Tests use a temporary file only; no Lab file and no real history file is ever touched.

## Usage (simulated data)

1. Prepare a JSON file with a list of simulated run records (`task`, `tier`, `phase`, `pinned`,
   `model_start`, `model_end`, `metrics: {"pass": 0|1, "score": 0..1}`).
2. Run `python tools/bench_2x2.py --runs <simulated-runs.json>`.
3. Optional: add `--history <path-outside-repo>` to append the pure runs first; the table is then built
   from the accumulated history.
4. Read the raw counts and loss% table, then let the owner record the keep/kill decision against the
   pre-registered rule.

`simulated_runs()` in the tool provides a deterministic 16-run fixture used by the tests and examples.
Its numbers are illustrative only and are not a measurement of any real model.

## Limitation

No real paid runs were made (no keys, no network, no paid calls). The table is verified against simulated
data only, and the keep/kill decision remains the owner's.
