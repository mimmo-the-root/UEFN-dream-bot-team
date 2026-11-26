# Queue refill from the roadmap — 2026-11-26

## Finding

The overnight idle time was not caused by max_parallel, by a missing roadmap row, or by packages stuck in `relay/later`. No component generated new packages from the roadmap at all. `T-200 pkg_split.py` was Done but was never wired into the orchestrator or the guardian. The orchestrator only promoted packages that already existed in `relay/later`, and `pm_routine.py` only moved ids listed in `plan/QUEUE.json`, which is empty. The single active release chosen by the orchestrator was P0-R13, while the remaining To do rows were spread over P0-R13, P0-R14, P0-R15, P0-R16, P0-R17 and P0-R19, all with In progress rows. That is why both workers drained their queues and then sat idle until the owner woke them.

## Evidence from dry runs on the real roadmap

- `python tools/orchestrate.py --lab <lab> --dry-run` before the fix: `active release: P0-R13`, `To do 15 / Planned 1 / In progress 13 / Done 175`, queue `418, 419, 420, 421, 410, 416, 417`, `moved: nothing`, no generated package line.
- `python tools/pkg_split.py <lab> --dry-run --json`: `active: P0-R13`, tasks `T-137, T-202, T-203`, one package (`422-t-203...`), two `NOFIT`; the guardian's default component list is `orchestrate, watchdog, pm_routine, dc_auto, brain_hot_update`, with no `pkg_split`.
- `python tools/pm_routine.py <lab>`: `plan/QUEUE.json` is `{"queue": []}`, dated 2026-11-22, so `requeue` and `moved` were empty; `later` held only `302-t-236-opencode-supervision.md`, which is not a To do roadmap row.
- 15 To do rows: 4 in P0-R13, 3 in P0-R14, 2 in P0-R15, 2 in P0-R16, 2 in P0-R17, 2 in P0-R19. In progress rows exist in each of those releases, so refill must use active releases in plural, not only the first one.
- `python tools/orchestrate.py --lab <lab> --dry-run` after the fix: `would create: relay/inbox/424-t-137-r13-claude-close-the-stable.md worker=cod task=T-137`, `would create: relay/inbox/426-t-202-r13-claude-automatic-merge-on.md worker=cod task=T-202`, `would create: relay/inbox/428-t-203-r13-claude-close-the-orchestration.md worker=cod task=T-203`, then `skip: T-151: owner task`, `skip: T-177: needs UEFN`, `skip: T-047: owner task`. Dry run wrote nothing.

## Fix

`tools/orchestrate.py` now refills from the To do/Planned rows of every release with an In progress row. For each of Cod and OpenCode it counts ready packages in `inbox` plus `later` against the configured parallel cap and creates only the missing ones. A package counts when its task id is still To do or Planned; an orphan package from an owner request outside the roadmap does not block roadmap refill. Rows tagged `[Cod]` or `[OpenCode]` keep that executor; `[Claude]` rows with code or document artifacts become Cod packages with `reassigned_from: claude`. Owner rows, live-editor work and real UEFN needs are skipped and listed in dry-run output, in the orchestrator section of STATUS.md and in the run log; a source label that merely begins with the product name is not treated as live work. Generated packages follow the small-package template and pass `pkg_validate.py`.

## Verification

New tests in `tests/test_orchestrate.py` cover every active release, one fake inbox package filling two free slots, orphan packages not taking a slot, Claude-to-Cod reassignment, owner/UEFN skips, package validity and idempotence. All were failing before the code change.
