# Base rules for all UEFN projects

Loaded every session. Each rule says what to do; full text is in `~/.config/opencode/kit-rules/NN-*.md`. Read a full file only when the task matches its trigger, never all at once.

<!-- KIT:BEGIN base-rules -->
1. **Organization/naming** — `custom_*`, PascalCase, UEFN prefixes, `<DeviceType>_<Function>`; propose renames, never mass-rename. Full: `~/.config/opencode/kit-rules/01-organization-naming.md` (folders/renames).
2. **Centralized logging** — every Verse file uses `@editable DebugLoggingEnabled` + `Log()`, never `Print()`; add logs and re-test before guessing. Full: `~/.config/opencode/kit-rules/02-logging.md`.
3. **Always multiplayer** — checks cover replication, server authority and simultaneous players; flag solo-only limits. Full: `~/.config/opencode/kit-rules/03-multiplayer.md`.
4. **Performance/deprecated APIs** — no tight polling or loop allocations when an event exists; report FPS drops; verify APIs in Epic docs. Full: `~/.config/opencode/kit-rules/04-performance-deprecated.md` (audits).
5. **State machine** — new multi-phase logic is a state machine; propose one for old projects only when flags cause bugs. Full: `~/.config/opencode/kit-rules/05-state-machine.md`.
6. **Verse header** — every Verse file starts with file/summary/last-modified header; log changes with `verse_changes.py add`. Full: `~/.config/opencode/kit-rules/06-verse-header.md`.
7. **DemoDisplay** — one stand per Verse device, outside play, listing what it does and every device it uses; never move gameplay-position devices. Full: `~/.config/opencode/kit-rules/07-demodisplay.md`.
8. **Support devices** — logic devices on their stand outside play; gameplay-position devices stay where players need them. Full: `~/.config/opencode/kit-rules/08-support-devices.md`.
9. **Concise style** — results first, no preamble, diff not whole files, task ids; subagent reports max 15 lines. Full: `~/.config/opencode/kit-rules/09-concise-style.md`.
10. **Compiles = done** — compile, read exact error, fix, recompile; 5 tries then BUGS.md and ask; save reusable lessons and MCP contracts. Full: `~/.config/opencode/kit-rules/10-compile-and-learning.md`.
11. **Second brain (optional)** — **Second brain path**: `<SECOND_BRAIN_PATH>` (placeholder means off); only `second-brain-librarian` writes `wiki/`; query vault before asking, never block. Full: `~/.config/opencode/kit-rules/11-second-brain.md`.
12. **Brand collections** — brand-looking projects check the brand skill; unknown brands are a SPEC.md note, never an error. Full: `~/.config/opencode/kit-rules/12-brand-collections.md`.
13. **Plan-first** — no code without a ROADMAP row; planner-docs owns Done, coder flips To do/In progress/Blocked and writes `.active-task`; gates intent-gate → coder → reviewers → planner-docs, max 5 rejections; STATUS says in progress/next/done/next step. Full: `~/.config/opencode/kit-rules/13-plan-first-gates.md`.
16. **Lean briefs and progress updates** — the main session gives subagents exact facts, paths, names and criteria (no bulk rule/skill reading; about 3 lookups max; first write/placement within the first few tool calls; blocker after 3 attempts); every running task refreshes ROADMAP at each milestone with `python Claude/hooks/task_status.py <T-id> "In progress" "<short note>" --pct N` (10 started, 30 placement read back, 50 code written, 70 compile clean, 80 verification done, 90 closing report; never 100 without Done). Full: `~/.config/opencode/kit-rules/16-subagent-briefs-progress.md`.
<!-- KIT:END base-rules -->

<!-- KIT:BEGIN kit-self-update -->
14. **Kit self-update** — first action in a project with `Claude/` next to `AGENTS.md`: compare `Claude/KIT-VERSION` with `~/.config/opencode/kit-template/Claude/KIT-VERSION`; if missing, older or no `kit-sync`, run `python ~/.config/opencode/kit-template/Claude/hooks/kit_sync.py <project folder>` once, tell the owner, restart; keep `.uplugin` `"EnableVerseAssetReflection": true`. The kit acts only on UEFN projects: a `.uefnproject` file in the folder or its parent, or the explicit marker written by the kit installer. A foreign folder that merely has `Claude/hooks` and `AGENTS.md` is left byte for byte alone. Full: `~/.config/opencode/hooks/kit_sync.py`.
<!-- KIT:END kit-self-update -->

<!-- KIT:BEGIN no-delete -->
15. **No-delete** — delete only what the task needs; if deletion is refused, park it in `_to_delete/<timestamp>/` and tell the owner; never `git clean` or bulk delete owner files.
<!-- KIT:END no-delete -->

<!-- KIT:BEGIN second-brain-session -->
15. **Second brain in session (rule 15)** — off while path is `<SECOND_BRAIN_PATH>`; when set, read `wiki/hot.md`, `wiki/index.md`, thematic index, then page; query the vault before asking; fix broken links/quotes; only `second-brain-librarian` writes; ingest via `vault_check.py`.
<!-- KIT:END second-brain-session -->
