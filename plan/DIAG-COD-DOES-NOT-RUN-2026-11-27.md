# Diagnosis: Cod does not run (pkg-491 / T-292)

Status: diagnosed; minimal fix proposed, not applied. The dirty live tree was preserved before any analysis.

## Safety save (first action)

- Live tree: branch `r1/pkg-459-retry`, HEAD `e79d2d8`, 24 modified tracked files plus 5 untracked files.
- Saved before diagnosis:
  - `C:/UEFNDreamTeamBot/plan/LIVE-TREE-DIRTY-2026-11-27.patch` (197884 bytes, `git diff --binary`)
  - `C:/UEFNDreamTeamBot/plan/LIVE-TREE-DIRTY-2026-11-27.files.txt` (`git status --porcelain`)
  - `C:/UEFNDreamTeamBot/plan/LIVE-TREE-DIRTY-2026-11-27.stat.txt` (`git diff --stat`)
- No reset, clean, checkout, stash, push, tag, bump or publish was performed on the live tree.

## Ordered causes, with proof

1. The running guardian is not invoking the watchdog at all.
   - `Claude/logs/pipeline-guardian.log`, cycles 207, 208 and 209 at 01:23, 01:28 and 01:33 on 2026-11-27: `watchdog | skipped (missing script: .../Content/Claude/tools/watchdog.py)`.
   - `Claude/config/kit-settings.json:47` points to the correct kit script `C:/UEFNDreamTeamBot/tools/watchdog.py`, so the live guardian is using a stale or different component resolution than the current config.
   - Process check: two guardian processes and one orchestrator process were present; no watchdog process was present.
   - `Claude/logs/watchdog.log` stops at 23:47 on 2026-11-26.
   - Consequence: even a correct watchdog file will not run until this path resolution is fixed.

2. The dirty watchdog calls `start_decision` on the wrong `relay_plan`.
   - Live `tools/watchdog.py:31` and `:41` insert `project-template/Claude/hooks` at the front of `sys.path`; the runtime import resolves to `project-template/Claude/hooks/relay_plan.py`.
   - Measured import check: `relay_plan.__file__` is the template copy and `hasattr(relay_plan, "start_decision")` is `False`.
   - The lab copy `Claude/hooks/relay_plan.py:154` does define `start_decision`; measured `hasattr` is `True`.
   - Live `tools/watchdog.py:720-728` calls `_rp.start_decision(...)` and falls back to `reason=start_decision_unavailable`.
   - `Claude/logs/watchdog.log:7631-7635` shows five `none (start_decision_unavailable: module 'relay_plan' has no attribute 'start_decision')` lines from 23:24 to 23:47, with `cod=idle`, `inbox=4`, `running=0`.
   - The saved patch contains the watchdog call but no `def start_decision`; the C1 edit landed in the watchdog, not in the imported template module.

3. The C1-C4 results are not integrated into a release branch.
   - Live tree has 24 modified tracked files including `tools/watchdog.py`, `tools/orchestrate.py`, `tools/pipeline_guardian.py`, `project-template/Claude/hooks/relay_plan.py` and tests.
   - No branches `r1/pkg-486`, `r1/pkg-487` or `r1/pkg-488` exist.
   - `release/stable-1.124.60` is `b6672fe`; the release-tip watchdog does not call `start_decision`.
   - This is not the immediate reason the watchdog stopped, but it explains why the live fix is not represented by any branch.

4. Headless Cod authentication is not the blocker.
   - Run A: current environment, timeout 60 s, `claude -p 'Reply with the single word OK' --max-turns 1`: rc=0, stdout `OK`, no timeout or auth/credit error.
   - Run B: same command with `ANTHROPIC_API_KEY` removed: rc=0, stdout `OK`, no timeout or auth/credit error.
   - Measured before the runs: `ANTHROPIC_API_KEY` absent in both environments; `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_BASE_URL` present as names only. No key value was printed.
   - Because no watchdog process is running and no `ANTHROPIC_API_KEY` exists in this shell, the exact key environment of the old watchdog process could not be measured; the available Claude login answers correctly.

5. Three packages in `relay/done` need separate verdicts.
   - 482 and 483 have real result files in `relay/outbox/` and are really done.
   - 489 is in `relay/done` but has no result file; it is not really done.

## Minimal fix proposal

1. Fix the guardian component path first. It must invoke `C:/UEFNDreamTeamBot/tools/watchdog.py` (or reload the current `kit-settings.json` into the running guardian). This file/config is outside the edit scope allowed by pkg-491, so it is proposed, not applied.
2. Then make the watchdog load the lab `relay_plan` before the template copy, so the existing `start_decision` is used:
   - add `import importlib.util`;
   - add `relay_plan_for_lab(lab)` that loads `<lab>/hooks/relay_plan.py` when it defines `start_decision`, otherwise falls back to the imported module;
   - call `relay_plan_for_lab(lab).start_decision(...)` and use the same helper in `plan_for`.
   - Test first with a temporary lab containing a stub `hooks/relay_plan.py` that defines `start_decision`; assert the watchdog helper returns that module and the stub action. Before the fix this test fails with `module 'watchdog' has no attribute 'relay_plan_for_lab'`.
3. Keep `model_route` as the only route decider and `relay_plan` as the only start decider; do not add a second decision owner to the guardian.

## Fix state

- No kit code was changed on `r1/pkg-491`; the branch contains this report only.
- The helper code above was tried as a test-first draft in the worktree, then reverted because the primary blocker is the guardian path and the release-tip watchdog has no `start_decision` caller to fix.
- The dirty live tree is still dirty and fully saved in the patch above.

## What the owner must decide

- Approve the guardian path/config fix and the watchdog import shim as the two changes for the next release; if only one is approved, fix the guardian path first, because no watchdog runs today.

## Verification

- Measured with read-only imports, log reads, saved `git diff`, process enumeration and two 60 s headless runs.
- No personal identifier, key value or home-folder path is written in this report.
