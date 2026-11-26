# Release contract - IN / OUT / NEXT

This is the one-page release contract for 1.124.59 (releases P0-R13 Integrity and P0-R14 Skills).
Status of each task is the ROADMAP row; this page lists what the release promises.

## IN

Done and integrated (R13 Integrity): T-128, T-129, T-130 (Lab telemetry hooks ported), T-131 (console and planner hooks ported), T-133 (branch ledger), T-135 (roadmap and lint hardening), T-136 (gate regression wall).
Done and integrated (R14 Skills): T-139 (tiers regenerated from the filesystem), T-140 (skill integrity test), T-142 (update-my-profile skill copy test), T-144 (console Skills page).

## OUT

Not in this release until their row is Done: T-132 (integrate the two tool branches, in progress), T-134 (Windows suite on the owner PC), T-137 (close the 1.124.58 baseline), T-138 (the 30 skills of r1/oc-skills), T-141 (skills overlap audit), T-143 (profile check on the owner PC), T-145 (analysis traceability), T-146 (real use of five UEFN skills, in progress).
Also out: R15 Measure (T-148..T-155), any version bump, tag push or publish.

## NEXT

1. Close the OUT list above; each closed task moves to IN and gets a line in CHANGELOG.md.
2. R15 Measure: robustness report, missing metric events, console Robustness card, independent audit (T-155).
3. Owner decides when the local tag for 1.124.59 is created; nothing is pushed.

## Director's Cut

The Director's Cut (`tools/dc_auto.py`, rules in `docs/DIRECTORS-CUT-RULES.md`) keeps its own contract for a release, in the same three parts.

### IN

What is already in the release at the time of a pass: every roadmap row of the Active release. The Director's Cut never removes or edits these rows.

### OUT

Ideas parked in `relay/later` or in the proposal files, not in the release. Freeze at 20% time left: nothing new enters. An idea not picked for two sprints is archived to Later; every rejected or deferred idea gets one line in the regret log.

### NEXT

At most five new rows per pass, added to the roadmap after a `.bak-DC-<timestamp>` copy and an entry in `plan/DC-LOG.md` that says how to undo.

### Exchange rule

- The Director's Cut writes rows only; it never touches `relay/`.
- The Product Manager moves packages only; it never edits the roadmap.
- A replan reaches the queue only after the Auditor approves it (no open task dropped, no owner-only task queued, at most 3 in parallel). A rejected replan writes nothing.
- Each side reads the other's output file, never its code; the owner's decision outranks both.

## Verification

- `python tools/check_contract.py` exits 0.
- `python tools/check_done_reachable.py` exits 0.
- `python tool/build_whats_new.py --check` exits 0 (whats-new.json matches CHANGELOG.md).
- `python tests/test_release_wiring.py` exits 0 (roles, how-it-runs page, Director's Cut contract, Architecture nodes).
- `python tests/run_all.py` is green.
- Every Done task of R13 and R14 is named in the 1.124.59 section of CHANGELOG.md.
