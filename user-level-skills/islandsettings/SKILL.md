---
name: islandsettings
description: Sets the UEFN island session core: MaxPlayers, starting class, teams and spawn rules, with the hard pairing of one Player Spawn Pad per player slot. Use when changing player count, matchmaking expectations or where and how players enter the game.
---

# Island Settings core session

## Result

The session configuration and the placed spawners agree. MaxPlayers is not a number typed in isolation: the level has one valid spawn pad per slot, teams are declared before spawn logic depends on them, and a full lobby starts without overlapping or missing players.

## When to use

- Setting or changing MaxPlayers for an island.
- Choosing a starting class, team setup or spawn rule.
- Debugging players spawning inside each other, in the wrong place or not at all.

**When not to use:** writing Verse team APIs directly (use `verse` and `verse/sys_teams`), placing a teleporter or lobby device (use `uefn-level-devices`), or tuning AI difficulty (use `game-ai-uefn`).

## Workflow

1. Write the intended player count and team layout in the task before touching the settings device.
2. Set MaxPlayers in Island Settings to that number. Do not leave the template default.
3. Place exactly one Player Spawn Pad per slot, spread enough that simultaneous spawns do not overlap.
4. Set teams before any spawn logic checks team membership; a spawn rule that reads teams too early sees the default.
5. Choose the starting class only after confirming the class exists in the project and has the expected inventory.
6. Check spawn order with a full lobby, not a solo playtest. Player 1 and the last slot must both land correctly.
7. Read back the Island Settings values and the spawn pads after any change; a UI edit may not have committed. Island Settings is not a placeable device the MCP lists (`ListDeviceAssets` finds no `island` device, only `PID_Device_PlayerSpawnPad` for the pads), so read the values in the Island Settings panel.
8. Re-test elimination/respawn flow with the same player count used for the start check.

## Errors (symptom, cause, remedy)

- **Players spawn inside each other:** fewer spawn pads than MaxPlayers, or pads too close. Add pads and spread them.
- **Last player has no spawn:** MaxPlayers was raised without adding a pad. Pair the numbers again.
- **Team check fails on first frame:** spawn logic ran before teams were set. Move the check after initialization.
- **Wrong starting weapon:** class changed but inventory reference did not. Verify the class asset.
- **Solo passes, full lobby fails:** only one slot was tested. Re-run with every slot occupied.

## See also

`uefn-level-devices`, `uefn-session-regression`, `verse`, `game-ai-uefn`, `playtester`
