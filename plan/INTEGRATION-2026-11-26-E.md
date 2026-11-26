# Integration 2026-11-26 evening (pkg-467, T-269)

## Release ref and lock
- Branch: `r1/pkg-467` from `6914c40`; conflict resolution on `r1/pkg-467-1`.
- Release before this package's integration: `6b9dfe85cf307633f78d14cf66ada1cef30b76e4`.
- Release after the branch integration: `fa5a481a5c14c02b1ff959dd11d9e07055b2046e`. Another worker later moved it to `9cd0ec077da25aaf4988643a6a7f30c18146ae09` (pkg-468 re-merge), so the final tip is newer than this report's merge.
- Lock: PID 30296 (pkg 463) alive until 15:27; PID 40476 (another worker, `--min-pkg 429`) then held the lock past 40 minutes. Taken over at 16:08 by declaring the stale lock and removing only the lock file. No process was killed; no force, push, tag, bump or publish.

## Branches in
- Already in before this run, by earlier integrators: `r1/pkg-429`, `432`, `433`, `434`, `436-411`, `444`, `446`, `448`, `451`, `453`, `456`, `457`, `458`, `465`.
- In by this package: `r1/pkg-468` -> `32956362c79aef4efe5075dbe278676c6a5ff0a7`; `r1/pkg-467-1` -> `fa5a481a5c14c02b1ff959dd11d9e07055b2046e`.
- `r1/pkg-467-1` carries this package's work: saved dirty snapshot `plan/RELEASE-CONTRACT.dirty-20261126-150245.md`, the two real IN lines with LF (`86a9305`), `.gitattributes` LF rules plus the EOL-only integrator rule and test (`a2786e6`), the pkg-465 retry merge (`c055094`), and the other worker's `--only` / heavy-guard state isolation (`3a143f5`).
- The original `r1/pkg-467` merge conflicted in `tools/integrate.py`; it was resolved on `r1/pkg-467-1`, never forced.

## Branches red / not merged
- Skipped as already failed at their exact tips (recorded merge conflicts): `r1/pkg-431`, `438`, `439`, `442`, `443`, `450`, `452`.
- Merge conflicts in this run, left out: `r1/pkg-314`, `316`, `320`, `321`, `392-364`, `436-report`, `464`, `455`, `455-436-report`, `455-442`, `455-450`, `455-452`, `463`.
- `r1/pkg-426` and `r1/pkg-430` have no code; not queued. No branch with red tests was merged.

## Verification
- EOL-only rule: `tests/test_integrate.py` PASS on EOL-only dirty file treated as clean, logged, normalized, with real dirty files untouched (35/35 targeted checks).
- Other targeted suites PASS: `test_integrate_batch.py`, `test_integrate_trial.py`, `test_stale_lock_fallback.py`; `tools/integrate.py` compiles.
- Acceptance suite on the release tip: `python tests/run_all.py` (wrapped) -> `309/309 steps passed`, exit 0.
- Live tree after the suite: `release/stable-1.124.60` at `9cd0ec077da25aaf4988643a6a7f30c18146ae09`, `git status --short` empty.
- Writer search: no kit tool writes `RELEASE-CONTRACT.md`; the CRLF came from Git's global `core.autocrlf=true` on checkout. The `.gitattributes` `text eol=lf` rules normalize it at checkout.
