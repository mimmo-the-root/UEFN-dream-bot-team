<!-- SEED FILE, not update-safe: this becomes the project's own live CLAUDE.md the first time
     Phase 2 setup runs (Project identity, Conventions get filled in below). A kit update must
     NEVER re-copy this file over an existing project's CLAUDE.md — see the manual's chapter "Full installation",
     section "Updating a project", for exactly what is and isn't safe to bulk-copy. -->

# <AUTO_PROJECT_NAME>

## What this is
(Short description of the project, 1-3 sentences)

## Project type
- [ ] UEFN project (Verse + Creative Devices) connected via UEFN MCP
- [ ] Other project type: ____________

## Project identity (detected once during setup, don't recompute by hand)
UEFN project name: **<AUTO_PROJECT_NAME>**

Layout: this scaffold lives inside `Content/`, so the name above is the folder that CONTAINS `Content`, written once at setup; never recompute it.
UEFN's MCP serves whichever project is open: before any MCP tool verify it matches the name above (`~/.claude/skills/mcp-tool-contracts/SKILL.md`); if not, stop and warn the owner. Full text: `Claude/reference/rules/hard-rules.md`.

<!-- KIT:BEGIN mcp-reconnect -->
If the MCP connection drops (refused, closed, the unreal-mcp tools fail or disappear), never stop to
wait for the owner: run `python Claude/hooks/uefn_mcp.py wait --max 3600`, then go on; if Claude
Code's own tools stay disconnected, call the tools with `python Claude/hooks/uefn_mcp.py call <tool> '<json>'`.
<!-- KIT:END mcp-reconnect -->

## Conventions
- Code style / naming to follow:
- Technical constraints (e.g. Verse limits, performance targets, supported devices):

## Where things are
Everything we manage lives in `Claude/` (`.claude/` with the dot is Claude Code's own, leave it): docs in `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS, RETENTION-NOTES, RELEASE-READINESS), logs in `Claude/logs/`.

## Rules for this project's agents
Each line is a pointer; the full text of every rule is in `Claude/reference/rules/hard-rules.md` (read the part you need, on demand).
- **Privacy (GDPR).** Never write a personal identifier (user name, email, home path) in any text: write `***anonymized***`. Never touch assets created by Epic.
- **Genre check, every session, right after the kit self-update** (global rule 14 comes first): `Claude/docs/.genre` must exist and be non-empty; if not, follow `~/.claude/agents/project-bootstrap.md` Step 0.5 (Epic template: write `epic-template`, no question). Full: hard-rules.md.
<!-- KIT:BEGIN team-roles -->
- **Plan-first and the team** (rule 13 in `~/.claude/CLAUDE.md`): no code without a ROADMAP.md task row. Gates by task size (S: compliance only; M: intent + compliance, intent-gate only if vague; L: all), then **planner-docs** marks Done. Reviewers never write code; no agent touches files outside `Content/` (except **growth-manager**). Full: `Claude/reference/rules/team-roles.md`.
<!-- KIT:END team-roles -->
<!-- KIT:BEGIN skill-harness -->
- **Skill Harness**: read the genre skill (`~/.claude/skills/genre/<slug>/SKILL.md`) once before core gameplay work; after a playtest or gate invoke `skill-reflector`; never edit the skills yourself. Full: `Claude/reference/rules/skill-harness.md`.
<!-- KIT:END skill-harness -->
<!-- KIT:BEGIN ui-harvest -->
- **UI reference harvest** (automatic): file `Claude/docs/ui-screenshots-pending/` images and changed UI `.verse` files. Full: `Claude/reference/rules/ui-harvest.md`.
<!-- KIT:END ui-harvest -->
<!-- KIT:BEGIN console-fallback -->
- **Agent Console** starts by itself; if the hook note did not reach you: `Claude/reference/rules/console-fallback.md` (`http://127.0.0.1:8765/whoami`).
<!-- KIT:END console-fallback -->
<!-- KIT:BEGIN technique-skills -->
- **Technique skills**: before audit, review, QA or implementation run `python Claude/hooks/skills_lib.py techniques .` and apply what it returns. Full: `Claude/reference/rules/technique-skills.md`.
<!-- KIT:END technique-skills -->
<!-- KIT:BEGIN brain-before-asking -->
- **Second brain before asking**: look in the vault (if a path is set) and the skills before asking the owner; propose what you found. Order: `wiki/hot.md`, `wiki/index.md`, thematic index, page. Full: hard-rules.md.
<!-- KIT:END brain-before-asking -->
<!-- KIT:BEGIN delivery-standard -->
- **Delivery standard** (planner-docs): phases and releases `P<phase>-R<n>`, every bug a BUGS.md row first, max 2 tasks In progress. Full: `Claude/reference/rules/delivery-standard.md`.
<!-- KIT:END delivery-standard -->
<!-- KIT:BEGIN first-choices -->
- **Session opened without a task**: no approved GAME-SPEC and no task, ask ONE AskUserQuestion. Full: `Claude/reference/rules/first-choices.md`.
<!-- KIT:END first-choices -->
<!-- KIT:BEGIN island-code -->
- **Island code** lives ONLY in `Claude/docs/.island-code`; never write it elsewhere, never ask about it. Full: hard-rules.md.
<!-- KIT:END island-code -->
<!-- KIT:BEGIN kit-writes -->
- **Writes stay in the kit folders**: you and every sub-agent create files only in `Claude/` and `.claude/` (notes, plans, data, reports, handoffs, mailbox), never elsewhere in `Content/`. Editor test assets only in `/McpScratch`, removed and read back at the end. Test packages say the same.
<!-- KIT:END kit-writes -->
<!-- KIT:BEGIN docs-format -->
- **Docs format**: add rows to ROADMAP.md/BUGS.md, never sections; run `python Claude/hooks/docs_lint.py` after each edit. Full: `Claude/reference/rules/docs-format.md`.
<!-- KIT:END docs-format -->
<!-- KIT:BEGIN cost-discipline -->
- **Cost discipline**: size each task S/M/L and spawn only the agents that size needs (S = compliance-reviewer only); never re-run a reviewer on unchanged work. Full: hard-rules.md.
<!-- KIT:END cost-discipline -->
<!-- KIT:BEGIN token-discipline -->
- **Token discipline**: never read ROADMAP.md, STATUS.md or BUGS.md whole (Grep the id); Verse files you touch are read fully; small sub-agent pieces; 3+ identical calls become one script. Full: `Claude/reference/rules/token-discipline.md` and hard-rules.md.
<!-- KIT:END token-discipline -->
<!-- KIT:BEGIN learning-first -->
- **Learning announced at session start** (a `LEARN` or `GENRE` line) is done FIRST, without asking: `.claude/commands/learn-map.md`. Full: hard-rules.md.
<!-- KIT:END learning-first -->
<!-- KIT:BEGIN relay -->
- **The mailbox** (`Claude/relay/`): read `Claude/relay/RELAY-README.md` before relay work; `Claude/relay/STOP` stops everything. Full: `Claude/reference/rules/relay.md`.
<!-- KIT:END relay -->
<!-- KIT:BEGIN plain-language -->
- **The owner reads business language**, not developer language; technical detail only after `Technical:`. Examples: `Claude/reference/rules/plain-language.md`.
<!-- KIT:END plain-language -->
<!-- KIT:BEGIN decisions -->
- **An owner decision is asked once**: record it in `Claude/docs/DECISIONS.md` and apply it. Full: hard-rules.md.
<!-- KIT:END decisions -->
<!-- KIT:BEGIN player-clarity -->
- **A new player understands the game in ten seconds**: goal line, how line, counter and time on screen; a playtest that was not understood is a defect Claude fixes. Full: hard-rules.md.
<!-- KIT:END player-clarity -->
<!-- KIT:BEGIN check-and-gate -->
- **Same failure twice: stop and ask.** Gate by the price of undo, see the undo-price table in `docs/manual/how-the-kit-thinks.md`: one-click ships on green, cleanup needs green plus trace plus second opinion, no-undo needs the owner; dead ends in `Claude/docs/NEVER.md`. Full: hard-rules.md.
<!-- KIT:END check-and-gate -->
<!-- KIT:BEGIN no-delete -->
- **Cannot delete a file? Park it** in `_to_delete/<yyyymmdd-hhmmss>/` and tell the owner in one line. Full: hard-rules.md.
<!-- KIT:END no-delete -->
- **Never close or kill a RUNNING UEFN editor.** Restart only with `python Claude/hooks/uefn_session.py recover` after a crash and with the owner's opt-in (`auto-recover: yes` in `Claude/LAB-PROJECT.txt`). Full: hard-rules.md.
<!-- KIT:BEGIN debug-flags -->
- **Obey the debug flags**: read `Claude/config/kit-settings.json` (`debug`) at session start; write each debug file (`exchange_log`, `problems_log`, `pending_tests`, `task_status_log`, `router_error_log`, `safety_samples`) only if its flag is on, via `tools/debug_log.py`. Formats: `docs/DEBUG-EXCHANGE.md`.
<!-- KIT:END debug-flags -->
