# Suite hang investigation — 2026-11-26 (T-271, pkg-469)

## Measured seconds

- Isolated `tests/test_integrate_batch.py`: 20 s before, 19 s after; PASS before and after.
- Full `tests/run_all.py` on a clean tree: 440 s / 309-309 before, 432 s / 310-310 after. The extra step is the new runner-kill test.
- Both timings used `python tools/progress_beat.py --wrap` with a scratch `--lab`. The live relay mailbox and the live integrator lock were never touched.
- Independent re-check on the same clean branch: 458 s / 310-310 steps, 0 FAIL and 0 TIMEOUT lines; wrapped run log kept in the temp folder.
- Worker hand-off measurement (2026-11-26 16:22, `.par/469`, wrapped suite): 467.1 s, 310/310 steps passed; isolated `tests/test_integrate_batch.py` 20.9 s (120 s hard limit) and `tests/test_run_all_kill.py` 5.5 s. The difference from 432 s is machine load; both runs are below the 900 s guardian timeout.

## Cause

`tests/test_integrate_batch.py` drove `git` and `tools/integrate.py` with subprocesses that had no timeout and no private lock path, so any stuck child could keep the test open. `tests/run_all.py` capped a step at 300 s, killed only the direct child, and printed `TIMEOUT` instead of a named `FAIL`. With the integrator allowed 900 s per batch, one stalled step consumed the batch budget before the run advanced or bisected: the pkg 468 log stops at `RUN  test_integrate_batch.py`, and pkg 463 reported the live integrator waiting on its 900 s per-batch timeout.

## Fix

- The batch test now uses only temp folders, passes `--lock-path` to its own temp lock, gives every subprocess a timeout, and closes stdin.
- `tools/integrate.py` accepts `--lock-path`, bounds git and helper subprocesses, and kills the whole child tree on timeout.
- `tests/run_all.py` uses `TIMEOUT_KEY = UEFN_TEST_TIMEOUT` and `DEFAULT_TIMEOUT = 180`. On timeout it kills the child tree and prints both `FAIL  <name> after N s (TIMEOUT)` and the existing `TIMEOUT  <name> after N s` line, so the step is named and cannot keep the suite open.
- `tests/test_run_all_kill.py` proves the runner kills a hung test and its grandchild, names the test, and exits in about 2.5 s with a 2 s limit.

## Guardian timeout

The measured suite is 432 s, below the current 900 s guardian timeout. No new `--timeout` is proposed for `Claude/config/kit-settings.json`; this package does not edit that file.
