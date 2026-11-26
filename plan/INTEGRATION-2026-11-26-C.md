# Integration 2026-11-26 C (pkg-455, OpenCode)

## Guardian/integrator check
- `pipeline_guardian.py supervise --lab .../Content/Claude` running (PIDs 32336/26008 global, 41736/29100 lab copy).
- Active auto-integrator holds `.git/integrate.lock` (pid 25844, alive): `python tools/integrate.py --repo C:/UEFNDreamTeamBot --target release/stable-1.124.60 --lab .../Claude --min-pkg 346 --timeout 900 --batch 5`.
- Guardian/integrator appears active; pkg-455 did not start a competing integration to avoid lock contention/target races.

## pkg-455 scope check
- Release tip before/observed: `a2cfb2276e6c26ae6aa457bacc86248efa66f76f` (`release/stable-1.124.60`).
- Candidate whitelist (Done/Partial results, not ancestor, excludes 430/426/454): r1/pkg-429,431,432,438,439,442,443,450,451,452,453,456,457,458,302,433,434,436-411,436-report,444,446,448 (22 branches).
- No merges performed by pkg-455; no conflicts resolved; no branches marked red by pkg-455.

## Blocker
- Concurrent integrator lock prevented safe batch integration in this package window. Re-run pkg-455 after lock clears or let the active integrator finish; verify with `git merge-base --is-ancestor <branch> release/stable-1.124.60`.

## Tests
- Not run by pkg-455 (no integration performed). Suite status on tip unknown from this package.
