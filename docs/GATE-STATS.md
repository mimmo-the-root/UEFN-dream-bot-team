# Gate statistics (T-031)

`tools/gate_stats.py` turns gate results into the numbers the plan asks for: first-pass approval rate, rework, PASS/FAIL/BLOCKED counts, the configured gate-check model, and the console/plan/queue parity line.

## Input

Use a real gate state file when one exists, or a simulated fixture while no history has been recorded:

```
python tools/gate_stats.py --input gate-state.json --plan plan.json --roadmap Claude/docs/ROADMAP.md --simulated
```

`--input` accepts three shapes:

1. The state map written by `tools/gate.py`: `{"T-101": 0, "T-102": 2, "T-103": 3}`. Zero means a first-pass PASS, 1-2 means FAIL with that many reworks, 3 means BLOCKED (the `MAX_FAILS` value in `tools/gate.py`).
2. A list of result records: `{"task": "T-101", "verdict": "PASS", "reworks": 0}`; `verdict` may be PASS, FAIL or BLOCKED, `reworks` and `first_pass` are optional.
3. An object with a `results`, `checks`, `history` or `records` list of those records.

When `reworks` is absent the tool uses `fails`, then an `attempts` list, then the verdict (PASS=0, FAIL=1, BLOCKED=3). Records are grouped by task id, so a later PASS after a FAIL is not counted as first-pass approval.

## Output

```
GATE STATS results.json data=simulated
first_pass_approval_rate=60.0% (6/10)
mean_reworks=0.70
max_reworks=3
verdicts PASS=8 FAIL=1 BLOCKED=1
gate_check_model=haiku (default)
plan=10 console=10 queue=10
PARITY OK: console, plan.json and queue show the same 10 task ids
```

The last two lines come from `tools/plan_parity.py`, called with the same `--plan`, `--roadmap` and optional `--queue`. If parity fails, the stats tool exits 1; if neither a roadmap nor a queue is supplied it prints `PARITY NOT ASSESSED` and exits 2. No separate parity command is needed.

## Gate-check model

The safe default is `haiku`, the cheap model the kit's team catalogue uses for gate and check agents (`intent-gate`, `compliance-reviewer`). Override it either with the kit setting `gate.check_model` (via `tools/kit_config.py`) or with a small JSON file passed as `--settings`:

```
{"gate_check_model": "sonnet"}
```

The output names the source: `default`, `project`, `global` or `config:<file>`.

## Tests and limitation

```
python tests/test_gate_stats.py
python tests/run_all.py
```

The tests use temp fixtures only. No real gate-result history exists yet, so every rate above is simulated data, not a measured project result. Once real state files are kept, run the same command without `--simulated`.

## Gate rules wall (T-136)

`tools/check_gate_rules.py` pins the gate constants to the newest dated line in `docs/DECISIONS.md` and re-checks the safety rules against `tools/gate.py`. A silent change to `MAX_FAILS` or `ALLOWED`, or any loosening of `python -c`, `node -e`, drive-letter paths or unsafe outputs, exits non-zero with a clear failure line.

```
python tools/check_gate_rules.py
```

`MAX_FAILS` is 3: a package gets up to two reworks; the third failure, or a repeated failure, blocks it and the rework history stays in the state file.
