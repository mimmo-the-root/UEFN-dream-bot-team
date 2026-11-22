# Plan parity (T-013)

The console reads the tasks table of the Lab roadmap (open rows, any status that does not start with `Done`). `plan.json` is generated from that roadmap, and the queue is built from `plan.json` by `tools/pm_queue.py`: queued tasks plus the owner-only tasks listed under `excluded`. All three therefore show the same open task IDs.

## Exact commands

From `C:\oc-par-013` (worktree `r1/pkg-013-oc`):

1. Build the repo-root plan from the read-only Lab roadmap:

   `python tools/plan_json.py build --roadmap "C:\UEFN_Progetti\root_ai_lab\Content\Claude\docs\ROADMAP.md"`

2. Prove console/plan/queue parity (the queue is derived from `plan.json`; pass `--queue QUEUE.json` to check a real queue file as well):

   `python tools/plan_parity.py --plan plan.json --roadmap "C:\UEFN_Progetti\root_ai_lab\Content\Claude\docs\ROADMAP.md"`

   Result: one counts line (`plan=N console=N queue=N`) and `PARITY OK: console, plan.json and queue show the same N task ids`, exit 0. A missing id, an invalid plan item or a mismatched queue prints `FAIL` lines and `PARITY FAIL`, exit 1.

3. Targeted test on temp fixtures (never the Lab roadmap or the repo plan):

   `python tests/test_plan_parity.py`

4. Whole suite, once:

   `python tests/run_all.py`

No Lab file is written: the roadmap is read-only input, and the parity tool reads `plan.json` and (optionally) a queue file only.
