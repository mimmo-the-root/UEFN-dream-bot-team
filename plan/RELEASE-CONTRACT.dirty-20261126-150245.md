# Release contract - IN / OUT / NEXT

This is the one-page release contract for 1.124.59 (releases P0-R13 Integrity and P0-R14 Skills).
Status of each task is the ROADMAP row; this page lists what the release promises.

## Goal spec per release

Every release has these seven parts. `python project-template/Claude/hooks/docs_lint.py` (the copy in Claude/hooks) flags a release block with a part missing or a Horizon without a stall exit.

### P0-R13

- Outcome: nothing is lost between the Lab, the branches and the kit
- Metric: tasks Done that are reachable from the stable branch (check_done_reachable) and gate runs that pass
- Counter-metric: passing checks in the suite must not go down (gate ratchet)
- Review unit: one task per package, one cherry-pick per task
- Feedback sink: plan/FEEDBACK-FROM-COD.md and the gate result
- Horizon: closed with 1.124.59; stall exit: the same failure twice with no new fact stops the task and is reported
- Budget and escalation: free workers first; paid planner only to integrate; escalate to the owner after 2 rejections of the same unit

### P0-R14

- Outcome: the 30 skills of the skill branch are in the kit and checked
- Metric: skill integrity test passes and the tiers match the filesystem
- Counter-metric: no existing skill loses its text or its tier
- Review unit: one skill per check
- Feedback sink: tests/test_skill_integrity result and the Skills console page
- Horizon: closed with 1.124.59; stall exit: a skill that fails the integrity test twice is parked in OUT
- Budget and escalation: free workers; escalate a skill overlap to the planner

### P0-R15

- Outcome: the six robustness numbers are measured, not guessed
- Metric: robustness report values against data/robustness-targets.json
- Counter-metric: the paid spend cap and the number of owner interventions must not rise
- Review unit: one metric or one scenario per task
- Feedback sink: plan/robustness.json and plan/REALUSE-LOG.md
- Horizon: 3 days of real use; stall exit: a metric with no new data for a full day is reported, not retried
- Budget and escalation: free workers; paid model only for the independent audit; owner confirms the targets

### P0-R16

- Outcome: MCP calls cost fewer tokens for the same result
- Metric: tokens and rejected calls per golden-set run, before and after
- Counter-metric: successful recipes of the golden set must not drop
- Review unit: one recipe or one script per check
- Feedback sink: plan/telemetry/ files and the A/B report
- Horizon: one release (about 3 days); stall exit: two golden-set runs with the same numbers stop the tuning
- Budget and escalation: free models for runs; the editor is ONE process so live calls go through one queue; escalate when the golden set loses a recipe

### P0-R17

- Outcome: every MCP tool is known, classified and tested within its safety class
- Metric: tools tested out of tools listed, recipes repaired
- Counter-metric: dangerous tools must never run unattended
- Review unit: one toolset per battery manifest
- Feedback sink: plan/telemetry/ battery results and DEEP-TESTS.md
- Horizon: one release; stall exit: a tool that fails the same way twice is marked open, not retried
- Budget and escalation: read-only tools unattended, write tools on a scratch level only; owner needed for the dangerous class

### P0-R18

- Outcome: goal-driven release: every release has a goal, a stop rule and a review unit
- Metric: releases with all seven parts out of releases planned, and rejections answered per unit
- Counter-metric: rework per unit must not grow; the owner reading time must not grow
- Review unit: one unit (task or package), never the whole batch
- Feedback sink: docs/RELEASE-LEARNINGS.md and the review screen
- Horizon: one release; stall exit: the same rejection reason seen twice stops the loop and asks
- Budget and escalation: budget governor limits paid spend; escalate to the owner after 5 rejections or a stall exit

## IN

Done and integrated (R13 Integrity): T-128, T-129, T-130 (Lab telemetry hooks ported), T-131 (console and planner hooks ported), T-133 (branch ledger), T-135 (roadmap and lint hardening), T-136 (gate regression wall), T-161 (Done-task reachability check), T-163 (pipeline guardian lock), T-164 (branch ledger records), T-166 (roadmap lint hardening), T-167 (gate regression wall), T-168 (lab-kit parity check), T-171 (release gate ratchet), T-172 (safe tagged kit-sync), T-173 (router call log), T-177 (settings ships with hooks), T-183 (Lab telemetry ported).
Done and integrated (R14 Skills): T-139 (tiers regenerated from the filesystem), T-140 (skill integrity test), T-142 (update-my-profile skill copy test), T-144 (console Skills page), T-169 (daily real-use log), T-170 (failure scenarios), T-174 (skill read log), T-176 (console strip counts), T-181 (second brain vault).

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
