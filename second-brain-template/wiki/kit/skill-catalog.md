---
tags: [kit, manual]
created: kit-1.124.161
updated: kit-1.124.161
sources: [docs/manual/skill-catalog.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Skills catalog

Skills are small folders of knowledge that Claude reads only when the task needs them. Each has a short description (so Claude knows when it is relevant without loading it), a dense body, and a `references/` folder for detail that is loaded on demand. That keeps your sessions cheap. For the skills that learn from your own maps, read [[skills-and-lessons|Skills and lessons]].

## Building the map

| Skill | What it gives you |
|---|---|
| `verse-patterns` | Reusable Verse idioms: state machines, multiplayer authority, central logging and timers, item pools, round progression. The coder reads the matching file before it writes a common pattern from scratch. |
| `uefn-device-gotchas` | Quirks of individual device types: DemoDisplay sizing and orientation, Elimination Manager and Item Granter timing, Storm Controller and Player Spawner placement. |
| `uefn-lessons` | Verse, UEFN and MCP mistakes seen across all your projects. Read before writing or debugging Verse, and extended when something non-obvious is found. |
| `mcp-tool-contracts` | One table of "what I want to do through the MCP server" and "the exact tool that works for it". The coder, QA and bootstrap agents all use it instead of each describing the check in their own words. |
| `performance-uefn-checklist` | The short checklist the bootstrap runs in its static review and QA uses when it watches frame rate. |
| `brand-collections-uefn` | Recognises which official Fortnite collection (TMNT, LEGO, Fall Guys and others) a project is built on, and how to record markers for a new one. |
| `game-ui-designer` | A style guide for in-game screens such as shops, missions or teleporters. Still a draft that grows as you add reference examples. |
| `ui-motion-decisions` | Decides whether an in-game UI moment should animate, then fixes its purpose, frequency, properties, curve and duration before any motion is built. |
| `motion-review` | Reviews existing UI motion and returns ranked findings, concrete fixes and a BLOCK, APPROVE WITH CHANGES or APPROVE verdict. |
| `motion-performance` | Diagnoses janky UEFN UI motion by naming the cause, the smallest fix and the measurement that proves it on target hardware. |
| `motion-audit-plan` | Audits UI motion across a UEFN project and writes prioritized, self-contained fix plans without touching source files. |
| `ui-stress-test` | Feeds realistic worst-case data into a UEFN screen, exposes a dev-only demo/worst switch and reports what breaks before fixing it. |
| `motion-vocabulary` | Turns a vague description of a motion effect into the precise term, close alternatives and the likely UEFN implementation surface. |
| `verse-ui-kit` | How to build and wire screens with Epic's free Verse UI Kit: focus, gamepad, Back, shared click events, and what to do when Epic updates its guide. Still a draft. |
| `console-ui` | How to build or change any page of the console from the kit's shared colours and pieces, so every page looks and pulses the same. `Claude/hooks/ui_lint.py` checks it. |
| `dream-illustration` | The hand-drawn picture style of the README, manifesto and philosophy, with the script that draws them, so new pictures match the old ones. |
| `project-scoring` | How the console's Score page measures the project against its plan: what each criterion counts, how tasks are linked to criteria, and how a new criterion is proposed and approved. |
| `fab-product` | Prepares a Fab product: checks the package against Epic's rules, creates the Documentation and FabListing texts from the code, and writes a clean zip. |
| `economy-sim` | Plans a tycoon or arena economy with numbers: how long each milestone takes, which generator is never worth buying. Pure arithmetic, no editor needed. |
| `genre` | Your genre skills, filled from your real maps. See [[skills-and-lessons|Skills and lessons]]. |
| `uefn-disciplines` | An index: you name a concept (feedback, layout, camera, enemies, waves, shop, quests) or a genre and it tells which skill or recipe to read. |
| `game-feel-uefn` | Layered feedback with sound, effects and screen text, in proportion to how important each event is. |
| `uefn-pcg` | Scatter props, trees and rocks over an area with a PCG graph made through the MCP: the order, the placement trap, what to ask the owner. |
| `uefn-profiling` | Measure performance through the MCP: Spatial Profiler metrics and hotspots, Insights traces and memory snapshots, and what to report. |
| `uefn-asset-budget` | The gate for a generated or imported prop: triangle band, one material, simple collision, texture size, scale in centimeters, a test in the editor and a record. |
| `uefn-quests` | Custom quests with the Verse Progression API that UEFN 43.00 lets you publish: pieces, workflow, compile errors and their fixes, a minimal example. |
| `uefn-version-upgrade` | The routine for each new UEFN release (about every 15 days): diff the Verse API and the tools, update the few kit places that hold version facts, and check a project before a publish. Per-release notes, 43.00 first. |
| `uefn-epic-skills` | When to read Epic's own editor skills served by the MCP (PCG, Sequencer, MetaSound, lighting, generated media) and which skill wins when Epic's and the kit's both apply. |
| `level-design-uefn` | Blockout first, sizes measured with the real character, a pace of tension and rest, gates that teach before they test, no dead ends. |
| `camera-audio-uefn` | When to change the camera and how to give it back, and an audio mix that stays readable. |
| `game-ai-uefn` | Roles, counts and pressure for enemies and creatures, and how to keep the map fast. |

## Keeping token use down

| Skill | What it gives you |
|---|---|
| `token-aware-coding` | Habits for any agent: targeted search instead of reading a whole file, precise file mentions, not re-reading what is already in context. |
| `docs-librarian` | One-pass rule for docs changes: classify what changed, update every touched file (console, manual, CHANGELOG, release texts), rebuild and check once, then report in five lines. |
| `second-brain-query` | Rules for asking the second brain narrowly, so an answer stays short, and its free checks (`status`, `done`, `quotes`, `links`, `hot`) that cost no tokens. |
| `discover-retention` | The facts about the signals Discover uses (bounce rate, QPTR and others) plus a log of retention ideas tried and what happened. |

## Growing the map

These eight skills are about what happens once the map exists: being found, clicked, played longer and visited again. You do not need to know their names. Talk to **growth-manager** in plain words (*help me plan the launch*, *why is my CTR low*, *write a thumbnail for this map*) and it picks one skill or chains several in a sensible order. You can also name a skill yourself: *use the fortnite-thumbnail-pro skill for this*.

| Skill | When it is used |
|---|---|
| `fortnite-analytics-coach` | You paste Creator Portal numbers (CTR, playtime, day 1 and day 7 retention, CCU) or ask for a performance read. It returns a prioritised plan. |
| `fortnite-competitor-analyzer` | You ask what works in your genre. It studies top maps from public trackers and finds where you can stand out. |
| `fortnite-marketing-launch` | You are about to launch, or want to push a live map. A pre-launch, launch and post-launch plan with a content calendar. |
| `fortnite-retention-gamedesign` | Players leave too early. Design-level fixes for onboarding, the core loop, progression and pacing. |
| `fortnite-social-trailer` | Trailer scripts, short-video hooks and captions built around a strong first second. |
| `fortnite-thumbnail-pro` | Thumbnail concepts and generation prompts that respect Epic's rules (1920x1080, no clickbait). |
| `fortnite-title-description` | The whole publishing package: title, description, genre, four tags and three how-to-play lines, with character counts checked, plus a community blog text. |
| `fortnite-update-writer` | Patch notes, short Discord versions and announcements that make players want to come back. |
| `fortnite-growth-lessons` | The shared record of what really worked or flopped in growth work. Read before the eight above, and extended when a real result is known. |

> **Note** `growth-manager` does not touch Verse or devices and never writes `STATUS.md`, `ROADMAP.md` or `BUGS.md`.

## UEFN MCP skills

Fourteen skills built from the 388 tools of Epic's MCP, tested in a lab project. Per-area detail, recipes (each with a `verified` or `unverified` status) and the coverage report live in the `mcp-tool-contracts` references.

| Skill | What it gives you |
|---|---|
| `uefn-mcp-lab-guard` | How an agent tries MCP tools safely in the lab project: GUID path form, what the guard refuses and why, never work around a refusal. |
| `uefn-validation-failure-diagnosis` | What to do when `StartSession` fails with `Validation failed` (for example a stray TargetPoint actor) and how to read the validation log. |
| `uefn-create-use-remove-one-script` | Create, use and remove a test object in ONE script call, so a failure never leaves clutter in the level. |
| `uefn-mcp-heavy-calls` | Cost limits for heavy MCP reads and writes: which calls are slow or large, and how to batch or filter them. The worst two are also refused by a hook. |
| `uefn-ui-widgets` | Widget Blueprints through the MCP: widget tree, text, Verse fields, MVVM bindings, animations. |
| `uefn-assets-data` | Create, find, copy, move and delete assets and data tables through the MCP. |
| `uefn-editor-logs` | Read only the NEW editor log lines after an action; log filters and the client-log limits. |
| `uefn-level-devices` | Place and edit actors and devices, tags, folders, event bindings, entities and device properties. |
| `uefn-editor-dispatch` | One checked door for editor writes: check the island, name the touched resource, serialize clashes, read back. |
| `uefn-plan-verify` | Small task leaves with a written Done.when check, then Diagnose, Fix, Verify with independent evidence. |
| `uefn-private-publish` | Upload a private island build, keep the access code, and verify it on a client before calling it publishable. |
| `uefn-safe-verification` | Verify a build or script in a disposable state; read back the result and leave no trace in the owner's project. |
| `uefn-agent-discipline` | Efficiency and evidence rules: batch reads, search once, keep your lane, use mapped tools first, prove the result. |
| `uefn-verse-build` | Read, write, build and fix Verse through the MCP: the write, BuildAll, read errors, fix loop. |
| `uefn-session-regression` | Play-in-editor smoke test: StartSession, StartGame readiness, log verdict, StopGame, StopSession. |
| `uefn-scripting-batch` | Run five or more MCP calls in one server-side script, and the traps (no rollback, guard blind inside scripts). |
| `uefn-materials` | Materials and material instances: create, parameters, parent, usage flags. |
| `uefn-vfx-niagara` | Niagara systems and emitters: create, add and set modules, read and restore. |
| `uefn-physics-mesh` | Static and skeletal meshes, physics assets and textures through the MCP, with the tools known to be refused or crash-prone. |
| `scenegraph` | Scene Graph entities, components and Entity Prefabs from Verse: spawn, query, inventory grants, cameras and read-back under server authority. |
| `virtualpointer` | Cross-platform pointer input: TouchMapping, PointerSelect/PointerZoom, tap and swipe gestures, screen deprojection and world traces. |
| `localization` | Project localization, PO export, reviewed auto and manual translation, L10N assets and localizable Verse or UMG copy. |
| `animation` | Import, retarget, bake and play skeletal animation: Mixamo/FBX, IK Rig, AnimSequence, Animated Mesh device and player animation controller. |
| `playtester` | Short observed playtests with step scripts, per-step evidence and concurrent testers to judge what players actually see and do. |
| `asset-authoring` | Integrated 3D authoring route: model, sculpt, UV, PBR, rig and QA an asset, then check it against the UEFN budget and export. |
| `blender` | Blender via MCP: inspect scene, run bpy edits, clean UVs, materials and collision, export with explicit axes and scale for UEFN. |
| `asset-optimization` | Pre-import budget gate: triangles, one material, simple collision, texture size, centimetre scale, LODs and an editor verdict. |
| `unreal-export` | Blender to UEFN export: UCX collision naming, applied transforms, stable sockets and bones, LODs, material slots and post-import checks. |
| `islandsettings` | Session core setup: MaxPlayers, starting class, teams and spawn rules, with one Player Spawn Pad per slot and a full-lobby check. |
| `metahuman` | MetaHuman pipeline for UEFN: Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner wiring, face/body animation and groom budget. |
| `tester` | Repeatable UEFN tests: device-graph simulation, Verse harness asserts and session probes with cleanup and recorded verdicts. |
| `game-design-review` | Cross-discipline design triage: turn flat, sluggish or unfair feedback into three prioritized fixes with owner skills and evidence. |
| `balance-check` | Finds overpowered options, broken progressions and dominant strategies, then returns one-knob fixes with repeatable checks. |
| `art-bible` | One-page visual contract for an island: gameplay read, shape language, palette, surfaces, UI tone and acceptance criteria. |
| `asset-audit` | Project-wide asset inventory: naming drift, duplicates, orphans, missing references and a ranked, reviewable cleanup plan. |
| `content-audit` | Design-to-island gap table: promised features vs delivered, partial, placeholder or undocumented, ranked by player impact. |
| `playtest-report` | Structured playtest evidence: per-step result, severity, system, one fix and one proof step for the next run. |
| `soak-test` | Long-session UEFN protocol for leaks, FPS decay, repeated-spawn bugs, late joiners and loop fatigue. |
| `security-audit` | Abuse-path review for rewards, inventories and hidden state: client trust, repeat triggers, authority and validation fixes. |
| `vertical-slice` | Smallest complete playable island: one loop, one area, one encounter, one reward and a clear proceed/fix/stop verdict. |
| `review-all-gdds` | Cross-document conflict matrix: opposing rules, dominant strategies, dependency gaps and pillar drift with owner decisions. |
| `prototype` | Cheapest throwaway test of one design hypothesis with a pre-written signal and a PROCEED / PIVOT / KILL verdict. |
| `uefn-editor-automation` | Safe map of installed Python editor automation: bulk edits, level health, arenas, Verse bridge and quirks, with official MCP first. |

## Design review, testing, art and motion

| Skill | What it gives you |
|---|---|
| `art-bible` | Defines the visual rules for a UEFN or Fortnite island before asset production: silhouette, palette, shape language, surface treatment, UI tone and acceptance criteria. |
| `asset-audit` | Audits a UEFN project's asset inventory for naming drift, duplicate or orphaned content, missing references, wrong folders and broken dependencies. |
| `asset-authoring` | Creates and ships 3D assets with an integrated Blender-based authoring engine: hard-surface, sculpt, retopo, UV, PBR, rig, animation, QA and export to UEFN, UE, Unity, Godot, Roblox or print. |
| `asset-optimization` | Checks a prop or material against the UEFN budget before import: triangle band, one material, simple collision, texture size, centimetre scale, LOD and an editor test. |
| `balance-check` | Finds balance failures in a UEFN or Fortnite game — overpowered or useless options, broken progressions, dominant strategies and unfair rewards — and returns a short ranked list of fixes with a repeatable check. |
| `blender` | Drives Blender through MCP for UEFN asset work: inspect the scene, run bpy operations, import and export FBX or glTF, set materials, UVs and collision, and route the many artistic sub-skills that depend on a clean Blender scene. |
| `content-audit` | Compares what a game design document promises with what a UEFN project actually contains, finding announced modes, levels, characters, items or mechanics that are missing or only partially built. |
| `game-design-review` | Runs a cross-discipline review of a UEFN or Fortnite game idea, prototype or design doc and turns vague feedback like flat, sluggish or unfair into a short, prioritized list of fixes. |
| `islandsettings` | Sets the UEFN island session core: MaxPlayers, starting class, teams and spawn rules, with the hard pairing of one Player Spawn Pad per player slot. |
| `localization` | Localizes UEFN islands: project settings, Export Localization PO files, auto and manual translation, L10N asset folders, and Verse or UMG text that can actually be translated. |
| `metahuman` | Creates and assembles MetaHuman characters for UEFN: MetaHuman Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner wiring, face and body animation, and groom performance. |
| `motion-audit-plan` | Audits all UI motion in a UEFN project and writes prioritized, self-contained fix plans without changing source files. |
| `motion-performance` | Diagnoses janky or frame-dropping UI motion in UEFN and returns the named cause, a bounded fix and the measurement that proves it. |
| `motion-review` | Reviews existing UI motion in UEFN projects and returns ranked findings, concrete fixes and a clear verdict. |
| `motion-vocabulary` | Turns a vague description of a motion effect into the precise term and close alternatives, then maps it to a UEFN implementation surface. |
| `playtest-report` | Turns raw playtest notes, recordings or observations into a structured UEFN report with per-step evidence, severity, affected principle, concrete fix and a proof step for the next run. |
| `playtester` | Runs real, observable playtests with one or more testers: a short step script, one action about every second, and recorded reactions from Fortnite, UEFN, UE or Godot builds. |
| `prototype` | Tests a game idea with the cheapest throwaway build that can answer one design question, then returns an explicit PROCEED, PIVOT or KILL verdict. |
| `review-all-gdds` | Cross-checks several UEFN design documents for contradictions, conflicting rules, dominant strategies, dependency gaps and drift from the island's core pillars. |
| `scenegraph` | Creates and wires UEFN Scene Graph entities, components and Entity Prefabs from Verse, with read-back and authority checks. |
| `security-audit` | Reviews a UEFN island for cheats, client-side trust, exploit paths, save or score manipulation and information leaks between players, with server-authority fixes. |
| `soak-test` | Runs a longer UEFN session to find failures that a short smoke test misses: memory growth, FPS decay, repeated-spawn bugs, fatigue in the loop and late-session edge cases. |
| `tester` | Runs the UEFN testing suite: device-graph simulation, Verse harness asserts and session probes that verify devices and logic without a manual playtest. |
| `uefn-editor-automation` | Maps an installed Python automation package for UEFN to safe game-making tasks — level health, procedural arenas, asset organization, a Verse bridge and documented editor quirks — while keeping Epic's official MCP first. |
| `ui-motion-decisions` | Decides whether an in-game UI moment should animate at all, then fixes its purpose, frequency, properties, curve and duration for UEFN screens. |
| `ui-stress-test` | Stress-tests UEFN interface screens with realistic worst-case data and reports every break before fixing anything. |
| `unreal-export` | Exports Blender assets to Unreal and UEFN with the compatibility details that matter: UCX collision naming, LODs, sockets, skeletal meshes, material slots and a post-import check. |
| `vertical-slice` | Builds the smallest complete playable slice of a UEFN island — core loop, one area, one encounter, minimal UI and one reward — so the team can judge the real game before expanding content. |
| `virtualpointer` | Adds cross-platform pointer input to UEFN with Verse Enhanced Input: TouchMapping, PointerSelect, PointerZoom, swipe and tap gestures, screen deprojection and world traces. |

## Where they live

User-level skills are installed in `~/.claude/skills/<name>/`. The kit does not delete skills you added yourself. A project can override any agent by putting an agent with the same name in its own `.claude/agents/` folder; the project's version wins, only there.

## Related articles
- [[skills-and-lessons|Skills and lessons]]

## Sources
- The kit manual, chapter "Skills catalog" (docs/manual/skill-catalog.md), kit v1.124.161. Rebuilt on every kit release: do not edit this page, edit the manual.
