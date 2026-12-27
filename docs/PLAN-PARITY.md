# Plan parity (T-013)

The console reads the tasks table of the Lab roadmap (open rows, any status that does not start with `Done`). `plan.json` is generated from that roadmap, and the queue is built from `plan.json` by `tools/pm_queue.py`: queued tasks plus the owner-only tasks listed under `excluded`. All three therefore show the same open task IDs.

Every open item has `needs_owner` (boolean) and a `contract` with `inputs`, `allowed_paths`, `allowed_tools`, `acceptance`, `proofs`, plus matching `size` S/M/L, `lane`, `depends_on` and `gate`. Each item's `command`, first `acceptance` entry and first `proof` are runnable checks. Owner-runtime tasks (`T-011`, `T-021`, `T-027`, `T-044`, `T-047`, `T-071`, `T-090`, `T-104`, `T-117`) set `needs_owner: true` and name the owner step in `notes`/`acceptance`.

## Exact commands

From `C:\oc-par-013` (worktree `r1/pkg-013-oc`):

1. Build the repo-root plan from the read-only Lab roadmap:

   `python tools/plan_json.py build --roadmap "C:\UEFNProjects\root_example_lab\Content\Claude\docs\ROADMAP.md"`

2. Validate the baseline contract of all 28 open items (the Lab wrapper `Claude/plan/plan_check.py` calls this validator):

   `python tools/plan_check_baseline.py --plan plan.json`

   One task only, used as the runnable acceptance command in each item:

   `python tools/plan_check_baseline.py --plan plan.json --task T-013`

   Result: `28 open items, 0 problems`, exit 0. Bad schema, missing contract fields, non-runnable checks, unsafe allowed paths, dishonest size, wrong lane, unknown dependencies or an unmarked owner task print `FAIL` lines, `N open items, M problems` and exit 1.

3. Prove console/plan/queue parity (the queue is derived from `plan.json`; pass `--queue QUEUE.json` to check a real queue file as well):

   `python tools/plan_parity.py --plan plan.json --roadmap "C:\UEFNProjects\root_example_lab\Content\Claude\docs\ROADMAP.md"`

   Result: `plan=28 console=28 queue=28` and `PARITY OK: console, plan.json and queue show the same 28 task ids`, exit 0. A missing id or a mismatched queue prints `FAIL` lines and `PARITY FAIL`, exit 1.

4. Targeted test on temp fixtures (never the Lab roadmap or the repo plan):

   `python tests/test_plan_parity.py`

5. Whole suite, once:

   `python tests/run_all.py`

No Lab file is written: the roadmap is read-only input, and the tools read `plan.json` and (optionally) a queue file only.
