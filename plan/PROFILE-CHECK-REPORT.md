# Profile check (T-143, package 448)

Read-only check. Profile folder: ***anonymized***/.claude/skills. Nothing was written there.

## Counts (measured)
- Skill folders in profile: 105 (plus 4 non-skill json files)
- Skill folders in kit user-level-skills at HEAD / release/stable-1.124.60: 87 (release/stable-1.124.58: 86)

## Differences by name
- In kit, missing in profile (1): docs-librarian
- In profile, not in kit (19): account, browser, conversations, datatables, ducky, forge, leveldesign, materials, modeling, npc-ai, pcg, physics, ponytail, synced, uefn, uefn-logs, unreal-engine, verse, vfx
  (these come from the Ducky app / other sources, not from the kit)

## Which release the profile matches
The profile holds all 86 kit skills of release/stable-1.124.58 and lacks docs-librarian, which the kit has in 1.124.59 and 1.124.60. By names, the profile matches 1.124.58, not 1.124.60 (older by 1 skill).

## kit-doctor (project-template/Claude/hooks/kit_doctor.py, report mode, no --fix)
4 problems, 0 fixed:
- no kit version file in the project
- 235 kit files differ from the profile copy
- no .claude/settings.json (hooks not active)
- more than one guardian process (2 guardian, 2 console, 0 watchdog)

## Owner action
Run the profile update (update-my-profile) to install docs-librarian and align the 235 differing files.
