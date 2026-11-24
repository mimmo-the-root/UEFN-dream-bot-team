---
name: metahuman
description: Creates and assembles MetaHuman characters for UEFN: MetaHuman Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner wiring, face and body animation, and groom performance. Use when an island needs a realistic talking or animated character rather than a stylized Fortnite body.
---

# MetaHuman in UEFN

## Result

The character arrives with a compatible skeleton, the intended face and hair, working animation and a predictable cost. The NPC Spawner references the exported asset, not a temporary lab copy, and the groom budget is checked before the build is published.

## When to use

- A realistic NPC, narrator or quest giver must appear in the island.
- A real face must be recreated with Mesh to MetaHuman.
- Face animation or body motion is needed on a MetaHuman skeleton.

**When not to use:** stylized Fortnite characters (use `animation` on the island skeleton), LLM voice and persona setup (use `conversations`), or ordinary enemy AI (use `npc-ai`).

## Workflow

1. Confirm the target platform supports the MetaHuman asset and that the project has the required plugins enabled.
2. Create the base character in MetaHuman Creator, or run Mesh to MetaHuman from a clean source scan.
3. Export with UEFN Export using the target project settings; do not migrate a full UE project blindly.
4. Check the imported skeleton, body and face meshes and the groom assets. Rename nothing that animation assets reference.
5. Wire the exported character into the NPC Character Definition and NPC Spawner. Use the stand position outside play only for demo displays.
6. Assign body AnimPresets and, if the character speaks, connect the persona/voice path described in `conversations`.
7. Test face animation in a live session; check blinking, mouth movement and body idle together.
8. Check groom and LOD cost in the target level. Reduce or disable hair that costs more than the character's role justifies.

## Errors (symptom, cause, remedy)

- **Character imports without face animation:** wrong export preset or missing face mesh. Re-export with UEFN Export.
- **NPC Spawner shows a placeholder:** definition points to the lab copy. Repoint to the imported project asset.
- **Hair costs too much:** groom LODs were left at source quality. Reduce or swap the groom.
- **Body animation does not play:** skeleton differs from the AnimPreset target. Re-export or retarget to the project skeleton.
- **Face looks wrong only in client:** material or groom did not cook. Build a private version and verify on the client.

## See also

`conversations`, `animation`, `npc-ai`, `uefn-profiling`, `uefn-private-publish`
