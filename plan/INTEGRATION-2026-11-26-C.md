# Integration 2026-11-26 C (pkg-455, OpenCode)

## Guardian/integrator check
- `pipeline_guardian.py supervise --lab .../Content/Claude` was running (PIDs 32336/26008 global, 41736/29100 lab copy).
- Auto-integrator PID 43812 held `C:\UEFNDreamTeamBot\.git\integrate.lock` at the start; command: `python tools/integrate.py --repo C:/UEFNDreamTeamBot --target release/stable-1.124.60 --lab .../Claude --min-pkg 346 --timeout 900 --batch 5` (PID 20736 orchestrator).
- `pipeline-guardian.log` shows repeated `orchestrate | failed (rc=1)` and `cycle 122 | orchestrate | failed (TimeoutExpired)`; live release reflog stayed at `a2cfb2276e6c26ae6aa457bacc86248efa66f76f`. The live target worktree is dirty with another worker's files, so `advance_target` would refuse anyway.
- Guardian/integrator is active but not landing commits into the live release. pkg-455 kept the live tree read-only and integrated only into `r1/pkg-455` and its conflict branches.
- A separate earlier attempt left a temp bare integration running at `***anonymized***/AppData/Local/Temp/opencode/pkg455-integ-20261126`; it was not touched, and its `result.json` was still empty at 14:45.

## Method
- Release tip before/observed: `a2cfb2276e6c26ae6aa457bacc86248efa66f76f` (`release/stable-1.124.60`).
- `tools/integrate.py` was used through its `Batch` class in `C:\UEFNDreamTeamBot\.par\455`, target `r1/pkg-455`, `--batch 5`, `test_cmd=python tests/run_all.py`, `timeout=2400`, lab pointed at a scratch folder. The first wrapper run hit the tool timeout; the second produced the batch results below. No force, no push, no live stable ref write.
- Conflicts were resolved on `r1/pkg-455-<n>` branches only; FEEDBACK-only conflicts were resolved by taking the union of DECISION lines. No force and no protected file edits.
- Branches whose batch went red only because a concurrent run pruned the temp worktree mid-suite (`432`, `433`) were merged cleanly afterwards and covered by the final suite. `436-report` initially failed `test_heavy_guard.py`, then landed through its conflict branch and passed the final suite.

## Scope check
- Already ancestors / skipped: `427`, `428`, `435`, `437`, `440`, `441`; no-code skips `426`, `430`; no-result skip `448`; report-conflict-branch skip `436-411`; older hand-handled results `302`, `314`, `316`, `320`, `321`, `392-364`; no-code/no-result `444`, `446`, `449`, `456`, `457`.
- Candidate branches checked: `429`, `431`, `432`, `433`, `434`, `436-report`, `438`, `439`, `442`, `443`, `450`, `451`, `452`, `453`.

## Landed on r1/pkg-455
| Branch | Source tip | Integration commit |
|---|---|---|
| r1/pkg-429 | e1f80e620 | 02a0f79f9e215224b098ff632076f94ba215eeda |
| r1/pkg-434 | b172ff38c | 25b10837c3f7e9ec5f8164881892fd70307b547c |
| r1/pkg-453 | 34bdaafc9 | 4722293f4fd15559fda9a92a96d5e5ae9b8091c4 |
| r1/pkg-436-report | d8c2b115e | 1551347 (r1/pkg-455-436-report) |
| r1/pkg-442 | 8e66d71c7 | e425212 (r1/pkg-455-442) |
| r1/pkg-450 | 95c14d529 | cb6e290 (r1/pkg-455-450) |
| r1/pkg-452 | d687a57e5 | 06c0e01 (r1/pkg-455-452) |
| r1/pkg-432 | be337bd30 | beb0e7a |
| r1/pkg-433 | 2eddb4c7e | c1a1126 |

## Red branches
| Branch | Tip | Reason |
|---|---|---|
| r1/pkg-431 | a7ef50794 | merge conflict in `tools/model_keeper.py` |
| r1/pkg-438 | 183af11c9 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and `tools/watchdog.py` |
| r1/pkg-439 | f4f7e9e9d | merge conflict in `tools/orchestrate.py` |
| r1/pkg-443 | 178492006 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and `project-template/Claude/hooks/relay_plan.py` |
| r1/pkg-451 | 5846ed95d | integrated, then reverted: on the combined tip `test_architecture_opencode_heartbeat.py` failed with `real heartbeat field missing: planned_start`; no HEARTBEAT file was edited |

## Tests
- Baseline on `a2cfb22`: `302/303 steps passed`, transient `FAIL test_live_logs_untouched.py (ConnectionAbortedError)`; focused rerun passed.
- Final on `56a1dcd` after the pkg-451 revert: `python tests/run_all.py` -> `307/307 steps passed`.
- Acceptance command: `python tools/progress_beat.py --lab <scratch> --worker opencode --pkg 455 --every 60 --wrap -- python tests/run_all.py`.
- `plan/PROBLEMS-FROM-COD.md` was left untracked; it came from the earlier attempt and was not modified here.
