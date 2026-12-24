---
tags: [kit, manual]
created: kit-1.124.161
updated: kit-1.124.161
sources: [docs/manual/commands.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# All the commands

Type a command in Claude Code's chat. A command never runs by itself: you type it, and every change still waits for your approval. This list is written from the command files, so it is always the real one.

## From idea to game, in order

| Command | What it does | When |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Start a game from an idea, or iterate its spec: genre, scored idea, 5-line loop, spec v0, technical risks, one approval | You have an idea, or none: start here. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Look up a game mechanic (what it needs, its parameters, edge cases, bugs, how UEFN does it) or check a set of mechanics before you build them | You are choosing what the game does: look a mechanic up, or check a set before building. |
| `/game-plan [--jam]` | Turn the approved game spec into the principles (CONSTITUTION.md) and the technical plan (PLAN.md), with one approval | The spec is approved. |
| `/task-list` | Break the approved plan into tasks (T-xxx) with verifiable criteria, stories, dependencies and parallel marks, ready for coder | The plan is approved. |
| `/consistency` | Read-only coherence check of spec, plan and tasks with a severity per finding, before building or after a change | Before building: do spec, plan and tasks agree? |
| `/environment [--playtest]` | Check the environment for the planned game (read only), fix safe things, list what only the owner can do, then the playtest checklist | Before building and before the playtest. |
| `/audit [fix]` | Audit the finished game for bugs: fix the minor ones by itself within the limits, list the serious ones for the owner | A build is ready: check it against the rules, Fab and island compliance. |
| `/delivery` | Before delivery: the list of what only the owner can do, the private release, the memory check with the owner's flags, then the playtest | Before the private release. |

## See the kit work

| Command | What it does | When |
|---|---|---|
| `/demo [--auto]` | The whole kit flow on a pilot game, from idea to playtest, timed: /demo with you, /demo --auto without a single question | You want to watch the whole flow on a pilot game, in a new empty test project. |

## Fab and jam

| Command | What it does | When |
|---|---|---|
| `/fab-check` | Run all the Fab checks on this product, then propose a fix for every problem and apply the ones the owner picks |  |
| `/concept-card` | Score a game idea on Epic's seven jam criteria plus feasibility and scope (out of 100) and write the concept card |  |
| `/jam-check` | Check a jam entry before handing it in (Verse headers, asset names and path length, dev log, concept card) plus the manual list |  |
| `/devlog` | Write the jam dev log (what was built, day by day, and how AI was used) from the kit's logs |  |
| `/text-scan` | Scan publication texts for emoji, decorative Unicode and invisible characters |  |
| `/ui-kit-check` | Check that Epic's Verse UI Kit and its AGENTS.md are installed, and whether Epic changed the guide |  |

## Verse and the editor

| Command | What it does | When |
|---|---|---|
| `/verse-check` | Ask the open UEFN to build the Verse project and report clean / errors / not analyzed |  |
| `/verse-map` | Build or refresh the Verse map (index, component cards, symbols, wiring) so nothing has to be re-read |  |
| `/editor-changes` | What the agents changed in the open editor, session by session, and a plan to undo the newest session |  |
| `/mcp-snapshot` | Map UEFN's MCP now (the kit also does it by itself) and show what is new |  |
| `/learn-map` | Learn now from the Verse code, the project documents and the devices in the level, one slice at a time with a fresh agent per slice; queue skill proposals; report where documents disagree with code |  |
| `/performance [memory | spatial | trace]` | Measure the open map with the profiler during a play session and write Claude/docs/PERFORMANCE.md (metrics against budget, worst areas, fixes); never changes the map | The map lags or is heavy: measure it in a play session (new, not tried on a real map yet). |

## Safety and continuity

| Command | What it does | When |
|---|---|---|
| `/restore-point` | Restore points for Verse code and docs: create one, see what changed since, or undo |  |
| `/handoff` | Write a short HANDOFF.md so a fresh session (or another model) can continue without re-reading everything |  |

## The kit itself

| Command | What it does | When |
|---|---|---|
| `/kit-update` | Update this project to the newest kit version now; with --fetch first download the latest release from GitHub |  |
| `/kit-doctor` | Check this project's kit health and repair common problems (versions, hooks, .verse backups, second brain path) |  |
| `/riavvia-server` | Restart the Agent Console server of this project (after a kit update, or when a page says the server has no route yet) |  |

## Other

| Command | What it does |
|---|---|
| `/learn-slice` | One slice of the learning (genre, one batch of code, one batch of documents, the devices, or the blueprint); run by /learn-map, one fresh agent per slice |
| `/pieces` | Cut a big task into small pieces, each run in a fresh short session; failures are cut again or retried on other models, never a stop |
| `/relay` | Be the worker of the mailbox: poll Claude/relay/inbox, run up to 5 commands in parallel (relay_plan.py), answer in outbox (or show the state with `status`) |
| `/release-run` | Run a release end-to-end from ROADMAP rows: create relay packages, pm_routine/integrate/gate/task_status loop, stop with digest |
| `/verse-test` | Verse in-game test workflow — write tests, run them in a session, read results |

## Two ways to see the flow work

- `/demo`: the whole round on a pilot game (idea, spec, plan, tasks, environment, build, audit, delivery), asking you at each approval.
- `/demo --auto`: the same round, no questions: the AI approves for you and writes it down. The Docs page shows the clock.

## Sources
- The kit manual, chapter "All the commands" (docs/manual/commands.md), kit v1.124.161. Rebuilt on every kit release: do not edit this page, edit the manual.
