---
name: soak-test
description: Runs a longer UEFN session to find failures that a short smoke test misses: memory growth, FPS decay, repeated-spawn bugs, fatigue in the loop and late-session edge cases. Use before release when players may stay for many rounds or the island has procedural or persistent systems.
---

# Soak test

## Result

A timed session protocol plus a short verdict: what was held constant, when the first deviation appeared, which metric or behaviour drifted and whether the build is stable for the intended play length. It complements, not replaces, a smoke test.

## When to use

- A map loops for many rounds or players can stay for a long session.
- Procedural placement, spawning, elimination or persistent state may accumulate objects.
- A short playtest passes but the owner reports slowdown or weird behaviour after a while.
- Before a publish where session length matters for retention.

**When not to use:** checking build and session startup (use `uefn-session-regression`), measuring a single frame hotspot (use `uefn-profiling`) or judging fun in a short window (use `playtester`).

## Workflow

1. Define the intended play length and the pass criteria: no crash, no locked loop, memory and FPS within an agreed band.
2. Choose a stable automation or player loop that repeats the real core activity, not idle standing.
3. Hold variables constant: player count, camera, graphics settings, build and script version.
4. Sample metrics at fixed intervals and record the exact time of any warning, hitch or state change.
5. Count growing things: actors, devices, spawned props, Verse tasks, effects and references held by lists.
6. Exercise repeat boundaries: round restart, respawn, late join, player leave, shop restock and procedural regeneration.
7. Watch the player-facing side too: note when the loop becomes repetitive, confusing or unrewarding.
8. Stop cleanly after the planned duration and read the logs; never rely only on what the viewport looked like.
9. If a deviation appears, shorten the loop until it reproduces, then hand the cause to the right skill.
10. Re-run only the fixed build with the same duration and record before and after samples.

## Errors (symptom, cause, remedy)

- **FPS drops only after ten minutes:** objects or tasks accumulate. Count lifetimes and release them.
- **Loop freezes at round change:** a transition event was not re-armed. Test that boundary directly.
- **Late joiner breaks the session:** state was assumed instead of replicated. Re-check with a second client.
- **Metrics pass but players leave:** fatigue is a design issue. Re-check with `fortnite-retention-gamedesign`.
- **Test cannot be compared:** settings changed between runs. Freeze the build and environment before starting.

## See also

`uefn-session-regression`, `uefn-profiling`, `playtester`, `playtest-report`, `tester`
