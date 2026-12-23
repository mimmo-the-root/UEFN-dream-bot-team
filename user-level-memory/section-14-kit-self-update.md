<!-- KIT:BEGIN kit-self-update -->
14. **Kit self-update** — first action of a session in a project with `Claude/` next to `CLAUDE.md`, before the project's genre check: compare `Claude/KIT-VERSION` with `~/.claude/kit-template/Claude/KIT-VERSION`; if missing, older or no `kit-sync`, run `python ~/.claude/kit-template/Claude/hooks/kit_sync.py <project folder>` once, tell the owner, restart; keep `.uplugin` `"EnableVerseAssetReflection": true`. Full: `~/.claude/hooks/kit_sync.py`.
<!-- KIT:END kit-self-update -->
