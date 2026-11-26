# Integration 2026-11-26 evening (pkg-467, T-269)

## Release ref
- Before: `aef7e4a951bd3b5173240b12f662cef081f2bb18` (`release/stable-1.124.60`, live worktree on this ref, status clean).
- After: `6b9dfe85cf307633f78d14cf66ada1cef30b76e4` — moved during this package's lock wait by another worker's `pkg-455` integration (`f66bf50`, `0076284`, `6b9dfe8`), not by this package. No merge was performed by this package.

## What was done before the lock wait
1. Saved a copy of the dirty target file to `plan/RELEASE-CONTRACT.dirty-20261126-150245.md` (116 lines, content preserved).
2. The live file had stopped changing and no running package outside this one edits it; it was restored in the live tree and the two real IN lines were committed on `r1/pkg-467` with LF (`86a9305`). Live tree is clean.
3. Added `.gitattributes` rules pinning generated docs to LF, including `docs/RELEASE-CONTRACT.md` (`a2786e6`). A grep of all writers found no kit tool that writes `RELEASE-CONTRACT.md`; only readers (`tools/check_contract.py`, `docs_lint.py`) and tests that write to temporary folders. The CRLF rewrite came from an editor-side rewrite outside the kit tools; the attribute now normalizes it.
4. `tools/integrate.py` treats a dirty tracked file whose only difference is CR-at-EOL as clean, logs `ignore EOL-only local change in ...`, restores only that file, and leaves real local changes untouched. EOL-only evidence from `tests/test_integrate.py`: `PASS EOL-only dirty file is treated as clean: {'r1/pkg-eol': 'merged'}`, `PASS integrator logs the EOL-only file`, `PASS EOL-only file is normalized and the target stays clean`, `PASS a real dirty file still blocks the merge`, `PASS other dirty files are not touched`.
5. Extra reliability fixes committed on this branch: `tests/test_heavy_guard.py` now isolates the preflight brake state in a temp folder (it was failing on reused Windows PIDs), and `tools/integrate.py` gained `--only` to integrate an explicit branch list without touching branches that are still running (`3a143f5`).

## Exact blocker for step (5)
- Lock: `C:\UEFNDreamTeamBot\.git\integrate.lock`, PID `40476`, mtime `2026-11-26 15:28:06`.
- Command line: `python .../tools/integrate.py --repo .../UEFNDreamTeamBot --target release/stable-1.124.60 --lab .../root_ai_lab/Content --min-pkg 429 --batch 5 --timeout 900 --json`.
- The PID was still alive at `15:53:14` (25 minutes old, under the 40-minute takeover age), CPU frozen near 0.859 for over 20 minutes and the release tip had not moved. The old session that started it is gone.
- The package allowed a 20-minute wait from `15:33`; that wait elapsed at `15:53` with the lock still held. Per the ground rules the process was NOT killed and the lock was NOT taken over, so no integration was attempted and no force merge was made.

## Candidate branches (read-only merge-base check against the final release tip)
- Already in the final tip by another worker: `r1/pkg-432`, `r1/pkg-433`, `r1/pkg-444`, `r1/pkg-446`, `r1/pkg-448`, `r1/pkg-451`, `r1/pkg-453`, `r1/pkg-456`, `r1/pkg-457`, `r1/pkg-458`, `r1/pkg-465`.
- Still outside the final tip and intended for this run (finished, not skipped): `r1/pkg-436-report`, `r1/pkg-464`, `r1/pkg-467`.
- In by this package: none (lock blocked).
- Red / skipped: `r1/pkg-431`, `r1/pkg-438`, `r1/pkg-439`, `r1/pkg-442`, `r1/pkg-443`, `r1/pkg-450`, `r1/pkg-452`, `r1/pkg-455`, `r1/pkg-455-436-report`, `r1/pkg-455-442`, `r1/pkg-455-450`, `r1/pkg-455-452` — either already recorded at their exact tips in the live `PROBLEMS-FROM-COD.md` as merge conflicts, or superseded by the other worker's `pkg-455` integration; pkg-465's dirty-target retry rule does not apply to the recorded conflicts.
- Excluded: `r1/pkg-463` and `r1/pkg-468` are still in `running/`; `r1/pkg-426` and `r1/pkg-430` have no code; older `r1/pkg-3xx` branches and non-package branches are outside the `--min-pkg 429` queue.

## Verification
- Branch tip: `3a143f5717552e89805d5aaef06434d263f1ecfd` on `r1/pkg-467`.
- Acceptance command: `python tests/run_all.py` (wrapped with `tools/progress_beat.py --wrap`, beats written to a temp folder only).
- Output: `303/303 steps passed` (first run before the state-isolation fix was `302/303`; the only failure was the stale preflight brake in `test_heavy_guard.py`).
- Targeted tests: `python tests/test_integrate.py`, `python tests/test_integrate_batch.py`, `python tests/test_heavy_guard.py` — all PASS.
- Live tree at the end: `release/stable-1.124.60` at `aef7e4a951bd3b5173240b12f662cef081f2bb18`, `git status --short` empty.
- Agent file used: `coder.md` (`C:\Users\***anonymized***\.claude\agents\coder.md`).
