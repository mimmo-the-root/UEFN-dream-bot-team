---
name: animation
description: Creates, retargets, bakes and plays skeletal animations in UEFN: Mixamo and FBX import, IK Rig and IK Retargeter pose fixes, AnimSequence bake, Animated Mesh device, GetPlayAnimationController and NPC AnimPresets. Use when a character or creature must play a custom animation instead of a stock loop.
---

# Skeletal animation for UEFN

## Result

One rig, one retarget setup, one baked sequence per action. The mesh, skeleton, animation and playback device agree on the same skeleton; the player or NPC plays the right clip at the right time, and there is no T-pose flash or foot sliding left in the build.

## When to use

- A custom character needs a wave, dance, attack, death or idle clip.
- Mixamo or external FBX animation must be retargeted to the island skeleton.
- An Animated Mesh device, NPC AnimPreset or player animation controller must be wired.

**When not to use:** simple prop movement without a skeleton (use `uefn-level-devices`), facial animation on a MetaHuman (use `metahuman`), or VFX-only motion (use `vfx`).

## Workflow

1. Confirm the target skeleton before importing. A mismatched skeleton is the root of most retarget failures.
2. Import the FBX or Mixamo clip; keep source files outside the island content folder unless they ship.
3. Build an IK Rig and IK Retargeter pair. Fix the retarget pose by aligning feet, hips and hands before baking.
4. Bake the result into an AnimSequence on the target skeleton. Do not leave the retargeter as a runtime dependency.
5. Check the clip in the viewport for pops, T-pose frames and root motion drift.
6. For world objects, wire an Animated Mesh device and verify start, loop and playback rate.
7. For players, use `GetPlayAnimationController` with a full override only when the base locomotion must be replaced; use additive overlay for upper-body actions.
8. For NPCs, assign an AnimPreset on the character definition and test it with a live spawner.

## Errors (symptom, cause, remedy)

- **Character snaps to T-pose:** retarget pose was not saved or sequence is on the wrong skeleton. Fix the pose and re-bake.
- **Feet slide:** root motion or retarget IK settings differ from the source. Correct foot planting in the retargeter.
- **Animation plays once and stops:** loop flag is off on the sequence or device. Enable it where the clip is meant to repeat.
- **Player clip overrides walking forever:** full override was used where additive was needed. Switch to an overlay action.
- **NPC ignores the clip:** AnimPreset is on the wrong character definition. Reassign and respawn the probe.

## See also

`metahuman`, `npc-ai`, `uefn-materials`, `vfx`, `camera-audio-uefn`
