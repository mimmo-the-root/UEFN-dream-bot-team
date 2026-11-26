# Close gates for OpenCode rows - 2026-11-26

Base: `release/stable-1.124.60` (`a2cfb2276e6c26ae6aa457bacc86248efa66f76f`). Each sha was checked with `git merge-base --is-ancestor <sha> release/stable-1.124.60` (exit 0 = yes). Each acceptance check ran once from worktree `r1/pkg-450`. Status writes are not made here: the parent worker owns ROADMAP.md and applies `task_status.py --gate-pass` from the `roadmap_update:` lines in the result file.

| Task | sha | ancestor of stable? | acceptance command | result | verdict |
| --- | --- | --- | --- | --- | --- |
| T-180 | 7804d18d9 | yes (exit 0) | `python tests/test_mcp_probe_params.py` | `mcp_probe_params tests OK`; golden 14/14 (100%), four 43.00 renames found, read-only calls 11/11; exit 0 | close - probe acceptance measured, gate evidence ready for parent |
| T-181 | 7f4121e6e | yes (exit 0) | `python tests/test_mcp_discovery.py` | `Ran 6 tests ... OK`; exact added/removed/renamed/schema diff and version-change trigger covered; exit 0 | close - diff acceptance measured, gate evidence ready for parent |
| T-185 | 87630ae30 | yes (exit 0) | `python tests/test_mcp_battery.py` | `Ran 6 tests ... OK`; 10 fixture results, recipe updates, scratch-level write refusal covered; exit 0 | close - battery acceptance measured, gate evidence ready for parent |
| T-188 | 3c4f36e7 | yes (exit 0) | `python tests/test_mcp_parallel_free.py` | `test_mcp_parallel_free: ok`; two disjoint toolsets, seq queue order, both free providers in token meter; exit 0 | close - row's suite 303/303 also re-measured; gate evidence ready for parent |
| T-191 | f73fafd08 | yes (exit 0) | `python tests/test_stall_exit.py` | `STALL 61min` requeued with note, repeat failure stopped after 2 cycles, flat metric after 3 cycles; exit 0 | close - stall acceptance measured, gate evidence ready for parent |
| T-193 | 1c4a9bb5 | yes (exit 0) | `python tests/test_release_lessons.py` | `PROMOTED 1`, relay_plan prints the lesson, `GATE RULES OK ... 1 promoted lesson rule(s) enforced`; exit 0 | close - five-rejection promotion measured, gate evidence ready for parent |
| T-198 | e0710026f | yes (exit 0) | `python tests/test_island_code_capture.py`, `python tests/test_reset_lab.py`, `python tests/test_manual.py`, plus artifact check | capture/reset/manual checks exit 0; `tools/` only, BUGS.md and KIT-LICENSE-REVIEW.md present, runner named in docs/manual/troubleshooting.md; suite green | close - housekeeping acceptance measured, gate evidence ready for parent |
| T-217 | b2d97323 | yes (exit 0) | `python tests/test_model_keeper.py` | `test_model_keeper: ok`; paid and unknown-price models skipped pre-network, coverage/spacing/cap/list diff covered; exit 0 | close - keeper acceptance measured, gate evidence ready for parent |
| T-081 | e8e76bc9 | yes (exit 0) | `python tests/test_safety_samples.py` | `test_safety_samples ok`; exit 0 | keep open - deferred to pkg-453 by the owner DECISION in plan/FEEDBACK-FROM-OPENCODE.md; checked here, not closed to avoid a double-close |

Full suite: `python tests/run_all.py` wrapped with `tools/progress_beat.py --wrap` -> `303/303 steps passed`.
Docs lint: `python Claude/hooks/docs_lint.py` on the mailbox project -> `docs format OK`.
