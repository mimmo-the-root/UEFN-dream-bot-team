# What you still need to do before publishing 1.124.60 (2026-11-26)

1. Save or commit your open kit files, then look at the kit folder: result — no file shows as changed.
2. Run the full test suite on this PC from the 1.124.60 release: result — the last line says `N/N steps passed` and the command exits without errors.
3. Run the three release checks on this PC (matching files, tasks reachable from the release, docs format): result — each command exits 0 and prints no failure.
4. Bring your local main copy up to the 1.124.60 release: result — main and the release point to the same commit, the folder is clean, and the local 1.124.58 tag is still there.
5. Check the live usage log first, then remove only the lines that tests wrote into it: result — the first command prints how many test lines were found; the second moves them into a separate file and keeps a backup, and the Models page lists only real providers.
6. Check the automatic cycle with a short watch: result — the plan prints the steps, the check passes, and the watch ends with no failed sample.
7. Confirm the release notes and manual are already up to date: result — the drafts and pages written in packages 454 and 462 are present in the release; there is nothing to write again.
8. Check that the model route still behaves after the last release merge: result — the full suite passed 312 of 312 steps, the one decision file was refreshed during the automatic cycle, and with 60 percent of the week used no paid model was chosen quietly; the tracking row is closed.
9. Publish 1.124.60 yourself only after steps 1 to 8 are green: result — the published island uses the same commit that passed step 2.

Technical:
- Commands in steps 1 to 4 run from `C:\UEFNDreamTeamBot` with the release branch checked out:
  - `git status --short`
  - `python tests\run_all.py`
  - `python tools\check_parity.py --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude"`
  - `python tools\check_done_reachable.py --branch release/stable-1.124.60`
  - `python project-template\Claude\hooks\docs_lint.py` (in the project, run `python Claude\hooks\docs_lint.py` from `C:\UEFN_Progetti\root_ai_lab\Content` instead)
  - `git switch main` then `git merge --ff-only release/stable-1.124.60` (do this only when `git status --short` is empty)
  - `git rev-parse main release/stable-1.124.60` must print the same sha; `git tag -l stable-1.124.58` must still print the tag
- Step 5, router log (default is a dry run, `--apply` writes):
  - `python tools\clean_router_log.py "C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\router-calls.jsonl"`
  - `python tools\clean_router_log.py "C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\router-calls.jsonl" --apply`
  - It removes only lines whose model is `fake-free`, `claude-plan/claude-x`, `ok/good-coder-model`, `ok/pinned-model` or `local-safety`; the removed lines go to `router-calls.test-removed.jsonl` next to the log and the original is kept as `router-calls.jsonl.bak`.
- Step 6, automatic-cycle check from `C:\UEFNDreamTeamBot` (read-only):
  - `python tools\reboot_test.py --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude" --plan`
  - `python tools\reboot_test.py --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude" --check`
  - `python tools\reboot_test.py --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude" --watch 15`
- Step 7 evidence: result files 454 and 462 in the relay outbox; they report the docs update and the docs pass after integration.
- Step 8 evidence: `python tests/run_all.py` 312/312 on `1d41a0e945cc7dc83acb4b665f174f65799d9935`; `test_model_route.py` 11/11; `current-route.json` rewritten in the automatic cycle with `weekly_used_pct=60.0`, no provider or model id and `status: unrouted`; T-274 closed with results 472 and 476 as evidence.
- Step 9 has no agent command: the owner alone publishes. No agent pushes, tags, bumps or publishes.
- Which tracked item each step closes: step 2 is the T-134 Windows suite, step 3 the release checks, step 4 the T-137 main fast-forward, step 5 the T-220 live log clean, step 6 the reboot test from package 456, step 7 the docs already written in packages 454 and 462, step 8 the post-merge route check from package 478. Step 1 is the owner's save or commit of open files before those checks.
10. T-203 (orchestration loop) stays open: result - the report still leaves two numbers unmeasured (how many packages were split and how many times you had to step in) and the trial-branch run has not happened, so no pass is claimed; the r1/pkg-446 work itself is already in the release.
- pkg-477 evidence: on release tip b6672fe, r1/pkg-452 tip d687a57e and r1/pkg-446 tip dc6c953e8 are ancestors; the raw 30828b997 merge commit is not in the release because it would delete about 2200 lines, including tools/reboot_test.py and the protected tools/watchdog.py; T-203 keeps the one-line reason above and T-100 is Done with gate pass.
