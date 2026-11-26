# Suite speed, 2026-11-26 (pkg-433, T-240)

Measured: every `tests/test_*.py` once, serially, one process each, same env as `tests/run_all.py`, wrapped in `tools/progress_beat.py --wrap`.
298 files, 627.9 s in total, all exit 0. Machine was shared (about 14 python processes from other agents, I/O heavy), so numbers are noisy:
the same file moved by a factor of 2 between runs (test_kit_doctor 55 s, then 24-26 s). Read them as a ranking, not as exact values.
Common cost on this machine: a file open costs 3-16 ms (virus scanner on fresh temp files), so tests that copy or hash the 369-file `project-template` pay seconds.

## 15 slowest (first serial run, seconds)

| # | File | s | Reason | Status |
|---|------|---|--------|--------|
| 1 | test_kit_fetch.py | 78.0 | big fixture: zips and unpacks the whole template, first sync opens about 1700 files (profiled: 26 s inside `open`) | not changed (every file is needed by the asserts) |
| 2 | test_kit_doctor.py | 55.4 | `kit_doctor.check` x18 re-hashes about 450 template files each time (8128 `_norm_hash` calls, 27 s in `open`) | sped up |
| 3 | test_mcp_preflight.py | 41.6 | replay of 526 ledger rows, each call writes the state file (4531 opens) | sped up |
| 4 | test_watchdog.py | 36.9 | subprocess reads plus real sleeps (14 `time.sleep`, 5.5 s) | not changed (protected tool, subprocess timing is the point) |
| 5 | test_music.py | 21.3 | big fixture: two full `sync_files` of the template (1074 opens) | not changed |
| 6 | test_mcp_cover.py | 20.8 | real sleeps (3 s, 3 s, 2 s polls, 8 calls) plus about 200 local HTTP round trips | sped up |
| 7 | test_integrate_batch.py | 19.0 | not profiled (name: integrate subprocess work) | not changed |
| 8 | test_integrate.py | 17.4 | not profiled | not changed (protected tool) |
| 9 | test_orchestrate.py | 17.0 | not profiled | not changed (protected tool) |
| 10 | test_sync_relay.py | 12.7 | not profiled | not changed |
| 11 | test_live_logs_untouched.py | 11.2 | not profiled | not changed |
| 12 | test_dream_router.py | 11.1 | not profiled | not changed |
| 13 | test_watchdog_governor.py | 10.7 | not profiled | not changed |
| 14 | test_kit_autoupdate.py | 10.7 | not profiled | not changed |
| 15 | test_config_page.py | 9.7 | not profiled | not changed |

## The 3 sped up (test files only, no assert removed or changed)

- test_kit_doctor.py: `kit_sync._norm_hash` is cached per (path, mtime, size) inside the test; KIT-VERSION is always re-read.
- test_mcp_preflight.py: in the replay test the brake state is kept in memory as the same JSON round trip instead of a file per call. Result unchanged: caught526=458/526, blocked_ir=181/197. File persistence stays covered by the earlier tests of the same file.
- test_mcp_cover.py: the module's polling `sleep` is 20x shorter in the test; loops still end on the mock server's answer.

## Seconds, same worktree, same method, serial, one file at a time

| File | before run 1 | before run 2 | after run 1 | after run 2 |
|------|-------------|-------------|-------------|-------------|
| test_kit_doctor.py | 25.8 | 23.6 | 16.3 | 15.9 |
| test_mcp_preflight.py | 28.4 | 25.7 | 11.7 | 11.5 |
| test_mcp_cover.py | 20.9 | 21.0 | 9.6 | 9.5 |

(Full-suite first pass had 55.4 / 41.6 / 20.8 for the same three: the machine was more loaded then.)
Next candidates: the shared template copy in test_kit_fetch and test_music (a smaller fixture tree), and profiling rows 7-15.
