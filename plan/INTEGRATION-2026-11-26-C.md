# Integration 2026-11-26 C (pkg-455, OpenCode)

## Result
- Release tip after this package: `6b9dfe85cf307633f78d14cf66ada1cef30b76e4` on `release/stable-1.124.60`; live tree stayed on that branch and is clean.
- Full suite on that tip: `309/309 steps passed` (exit 0). `r1/pkg-451` was merged, went red on the real heartbeat fixture, and was reverted; the green rerun is the reported number.

## Guardian/integrator check
- `pipeline_guardian.py supervise --lab .../Content/Claude` was running (PIDs 26008 and 29100 global/lab copy).
- Guardian log shows both `orchestrate | failed (rc=1)` and later `orchestrate | ok`; the configured integrate command is `python tools/integrate.py --repo C:/UEFNDreamTeamBot --target release/stable-1.124.60 --lab .../Claude --min-pkg 346 --timeout 900 --batch 5`.
- The relay integrator that was active during this package landed only `r1/pkg-429` and `r1/pkg-434` into the release. The remaining candidates were still ahead, so pkg-455 batched them through `tools/integrate.py --batch 5` in a temporary bare clone and fast-forwarded the live release after the suite was green. No force, push, tag, version bump or publish.

## Method
- `tools/integrate.py --repo <temp bare clone> --target release/stable-1.124.60 --min-pkg 427 --batch 5 --test-cmd "python tests/test_console_pages_smoke.py" --timeout 120` (wrapped with `tools/progress_beat.py`, lab in `***anonymized***/AppData/Local/Temp/opencode/pkg455-beat`).
- Batches merged 14 branches, then the live integrator's new merges were merged into the result; `r1/pkg-451` was reverted after the full suite exposed the heartbeat fixture failure. All checks ran outside the live tree until the final fast-forward.
- Merge conflicts were not forced: the affected branches are listed as red with their reason below. The earlier conflict branches `r1/pkg-455-<n>` were left untouched.

## In the release
| Branch | Source tip | Merge commit in release |
|---|---|---|
| r1/pkg-427 | 116031cf9 | 4040617dd |
| r1/pkg-428 | 507f07c46 | 38f3b0be6 |
| r1/pkg-429 | e1f80e620 | 5fe683e78 |
| r1/pkg-432 | be337bd30 | 1350ba475 |
| r1/pkg-433 | 2eddb4c7e | a06004be5 |
| r1/pkg-434 | b172ff38c | aef7e4a95 |
| r1/pkg-437 | 948274524 | 71bb89f6c |
| r1/pkg-440 | 8a333588a | 733d8c9ff |
| r1/pkg-441 | 826262da1 | ae9c774cc |
| r1/pkg-444 | ffbf36a05 | b504142a5 |
| r1/pkg-446 | dc6c953e8 | 9b2814fa4 |
| r1/pkg-448 | 4a21c7c85 | 0283e3680 |
| r1/pkg-453 | 34bdaafc9 | 74c89fac7 |
| r1/pkg-456 | 2f50ef72e | 5c3313d8a |
| r1/pkg-457 | 561f2cb41 | 162d92e7e |
| r1/pkg-458 | 5182b824e | de12d29a9 |
| r1/pkg-465 | 6616c73dd | 86aa27142 |

## Red branches
| Branch | Tip | Reason |
|---|---|---|
| r1/pkg-431 | a7ef50794 | merge conflict in `tools/model_keeper.py` |
| r1/pkg-438 | 183af11c9 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and project hooks |
| r1/pkg-439 | f4f7e9e9d | merge conflict in `tools/orchestrate.py` |
| r1/pkg-442 | 8e66d71c7 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` |
| r1/pkg-443 | 178492006 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and `project-template/Claude/hooks/relay_plan.py` |
| r1/pkg-450 | 95c14d529 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` |
| r1/pkg-451 | 5846ed95d | merged, then reverted: full suite red on `test_architecture_opencode_heartbeat.py` (`real heartbeat field missing: planned_start`) |
| r1/pkg-452 | d687a57e5 | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` |
| r1/pkg-464 | 633f47f6b | merge conflict in `plan/FEEDBACK-FROM-OPENCODE.md` and console hooks |

## Skipped
- `426` and `430`: no code. `427`, `428`, `437`, `440`, `441` and `436-411` were already ancestors. `314`, `316`, `320`, `321` and `392-364` were handled by hand in earlier releases. `436-report`, `463` and `467` have no result file.

## Acceptance evidence
- Command: `python tools/progress_beat.py --lab <scratch> --worker opencode --pkg 455 --every 120 --wrap -- python -u tests/run_all.py`
- Output: `suite_rc=0`; `309/309 steps passed`.
- Agent file used: `C:\Users\***anonymized***\.claude\agents\coder.md`.
