---
name: playtester
description: Runs real, observable playtests with one or more testers: a short step script, one action about every second, and recorded reactions from Fortnite, UEFN, UE or Godot builds. Use when a change must be judged by what a player actually sees and does, not only by a green build.
---

# Observed playtesting

## Result

A playtest produces an evidence trail: what the tester was asked to do, what they did, what they said, and where they hesitated. It complements automated session checks by answering the human question — is this understandable, fair and fun — while keeping the run short enough to repeat after each fix.

## When to use

- A new flow, onboarding step or UI needs a human read before release.
- A bug was reported as "it feels wrong" and logs alone do not explain it.
- Two or more players can interact and the multiplayer behaviour needs observation.

**When not to use:** verifying a build compiles or a session closes (use `uefn-session-regression`), reading Verse logs after a failed test (use `uefn-logs`), or measuring FPS and memory (use `uefn-profiling`).

## Workflow

1. Write the smallest step script that reaches the behaviour under test. No step should depend on hidden knowledge.
2. Give one instruction at a time and wait about one second for the action before prompting again.
3. Watch without correcting. Note hesitation, wrong clicks, repeated attempts and exact player words.
4. Record the observed result per step: pass, partial, fail or not reached. Include the build and language used.
5. For multiplayer, run at least two testers at the same time and note who acted first and what each client showed.
6. Separate a design finding from a technical bug. Send the bug to logs and reproduction; keep the design finding with the step that exposed it.
7. Fix one cause, rebuild, and replay the same script. Changing the script between runs destroys the comparison.
8. Stop the session cleanly and attach the step results to the task verdict.

## Errors (symptom, cause, remedy)

- **Tester says "I don't know what to do":** the step assumed prior knowledge. Rewrite the on-screen instruction, not the prompt.
- **Only one client saw the event:** replication or authority issue. Re-run with two testers and capture both views.
- **Result changed after a fix:** the script or build changed too. Freeze both and replay only the fixed build.
- **Test ran too long to repeat:** too many steps. Cut to the shortest path that still reaches the behaviour.
- **Feedback is only "it was weird":** no per-step notes. Ask at the moment of hesitation and quote the words.

## See also

`uefn-session-regression`, `uefn-logs`, `uefn-profiling`, `fortnite-retention-gamedesign`, `game-feel-uefn`
