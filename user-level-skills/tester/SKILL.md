---
name: tester
description: Runs the UEFN testing suite: device-graph simulation, Verse harness asserts and session probes that verify devices and logic without a manual playtest. Use when a Verse change or device wiring needs fast repeatable evidence before a human playtester is involved.
---

# Repeatable UEFN testing

## Result

A change gets a small, named test with a written expected result. Simulation catches wiring mistakes, harness asserts catch Verse logic drift, and a session probe catches build or startup failures. The test can be re-run unchanged after the next fix.

## When to use

- A Verse function, device event or state transition needs a check that survives later edits.
- A device graph must be exercised without asking a player to walk through the map.
- A regression was fixed and the same failure must never come back silently.

**When not to use:** judging fun, clarity or onboarding (use `playtester`), reading production logs after a live failure (use `uefn-logs`), or measuring frame cost (use `uefn-profiling`).

## Workflow

1. Name the single behaviour under test and write the expected result before writing the test.
2. Choose the smallest layer: device-graph simulation for wiring, Verse harness assert for logic, session probe for build and startup.
3. Keep test data local to the test. Never depend on a live player's progress or on a previous run's state.
4. Run the test once to see it fail for the intended reason. A test that never fails proves nothing.
5. Fix the cause, re-run the unchanged test, and record the evidence with the task id.
6. Add a second case for the multiplayer edge: two players acting at the same time or a late joiner.
7. If a session probe starts a live session, always close it with the matching stop step, even on failure.
8. Store the command and the verdict; a green test with no command recorded is not reusable.

## Errors (symptom, cause, remedy)

- **Test passes before the fix:** assertion was too weak or pointed at the wrong object. Tighten it and re-check the failure.
- **Test depends on previous run:** state was left in the level or in a device. Isolate and reset before each run.
- **Session hangs after assert failure:** stop step was skipped on the error path. Put cleanup in a finally-style block.
- **Device event never fires in simulation:** the event binding was assumed instead of inspected. Verify the graph first.
- **Green suite, broken island:** only unit logic was tested. Add a session probe and one observed playtest.

## See also

`playtester`, `uefn-session-regression`, `uefn-logs`, `verse`, `uefn-safe-verification`
