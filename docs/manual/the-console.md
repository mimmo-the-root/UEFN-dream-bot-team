<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# The console

A local web page that shows what your team is doing, what the kit has learned, and what changed.

The console runs on your own computer. It starts by itself when you open a session in a project, at `http://127.0.0.1:8765/`. Nothing in it is sent anywhere. The menu at the top has Console, Stats, Roadmap, Flow, Knowledge, What's new, Score and Models, then Problems and Settings. A Fab product also has Checklist.

> **Tip** Open it as that web address, not as a file from your disk, and reload the page after a kit update.

## Console

The live view, drawn like a small solar system. The chief of staff, which is your main Claude session, is the sun. Six **planets** orbit it, one per group: BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (the Obsidian Vault), UEFN MCP (the MCP server) and UEFN AREAS (the ten agents that each own one area of the editor's tools, see [Your team](ch:your-team)). The other agents are the **moons** of their planet: they turn around it in the opposite direction and more slowly. An agent lights up while it works, and a pulse travels from one to another on a hand-off. You are the small red card near the sun. The MCP server pulses on every call to the editor, whether it comes from a session or from a script that goes through the lab wrapper (the pulse carries the name of the caller: the chief of staff, `cod`, or an area agent), and the lines between the working agent, its planet and the sun move while it works. An agent that waits for you has a yellow badge.

- **Session running for** and **tokens this session** in one compact row at the top, so the whole system stays visible without scrolling. The token count is an approximation, summed from the session transcript; its details (in, out, cache) sit beside the total. When a model provider does not send cache counts, the cache detail says "not reported by this provider" instead of showing a misleading zero.
- **Summary line** (1.114): one line under the menu says where the work stands (tasks done, what Claude is building, what is built and waits for your playtest, open bugs) and, when only you can move on, the amber sentence "Your turn: play one round and tell Claude what you saw". It is read from the project's roadmap and bug list, never typed.
- **Look and screen size.** The default look is deep indigo with a violet accent; the Aura cubes still offer the other five colours. Every page fits a phone (390px) and a tablet (820px): the header wraps, the tab bar scrolls inside itself and tables scroll inside their own box.
- **The kit's numbers** (1.114): in the card next to the tokens, badges for **AI agents**, **skills**, **genre lessons** and **recipes proven on an earlier UEFN**, with the state of the agents (idle, working, broken, waiting) under them. Below the cards a strip of badges shows the **UEFN MCP tools mapped** and the kit's public badges (licence, release, downloads, stars, UEFN, Verse, Claude Code, Fortnite maps). The numbers are read from the kit, not typed by hand: if the strip is missing, reload the page after restarting the console server. A badge with a brain icon shows the [second brain](ch:the-second-brain): `off` in grey, or its number of wiki pages, in amber with how many raw sources still wait to be ingested.
- The **five-stage rail** follows the current task from intent-gate to planner-docs.
- The **activity log** on the right lists what each agent started and finished.
- A coloured arc around the whole system, one per group, as long as the tokens that group used (last 30 days). The numbers on the arcs are those tokens.
- A small light on each card: grey when idle, green while working, yellow while waiting for a helper, red when it has run suspiciously long.

Below the cards, **Tokens per agent (last 30 days)** opens a table with, for each agent, how many times it ran and how many tokens it used (input, output, cache read, cache write, total) and on which model. It is read from the transcripts Claude Code keeps for each helper, so it shows only what exists on this computer: if nothing is found, it says "not available" instead of zero. It counts tokens, not money, because prices change, and it leaves out your main session, which the box above already shows. The first opening can take a few seconds while older runs are read.

Under the map there is a row of six round switches. Each one shows or hides one thing, and the choice is remembered in this browser:

- **Token**: the coloured arcs around the system.
- **Queue**: a red `⏳ n` label on a group when some of its agents are waiting for a helper.
- **Chain**: numbers 1, 2, 3 on the lines of the agents that are working, in the order they started.
- **Detail**: click any card to see what it is doing, how often it ran this session and its tokens, in a card under the map.
- **Pins**: press Pin in that card and the agent stays in a row of small cards under the map.
- **Needs you**: a red line under the map when an agent is waiting for your approval.

The long explanation of every animation is folded under **How to read this page**.

**Why it is there.** To answer one question without reading a log: is my team working, on what, and is something stuck? The ring shows who is busy, the rail shows how far the task has come, and the red light warns about an agent that has been running for suspiciously long.

![The Console page while a task runs (demo data)](images/shot-console.png)

The **Your turn** box lists the steps only you can do.

- **Queue depth** (1.124.60): the Cod and OpenCode cards each show how many commands wait, how many run, how many are ready to start and how many finished today. When commands wait and nothing runs, the card also says since when, so a stuck queue is visible at a glance.
- **Backlog in the summary line** (1.124.60): when the summary counts the whole plan, tasks already finished that sit in the Backlog are counted as `+N in Backlog` instead of being lost from the total.

## Stats

Real numbers from Epic's public data about your island: plays, unique players, minutes played, minutes per player, favorites, recommends, peak players and day-1 and day-7 retention, over the last 7 days. Each tile has a small chip with the change since the day before (`+26.3%`, green for up, red for down). Click a tile to see its chart: one thick gradient bar per day, the best day lighter. A day without data from Epic is a dot, never an invented bar.

Epic usually shows numbers only after the map is published and has had visitors, so a new map shows one message instead of empty tiles. The page needs the island code saved in the project.

**Why it is there.** Epic's numbers tell you whether people come, stay and come back. Day-1 and day-7 retention are the ones to watch: they show whether the first minutes work and whether the map is worth returning to. The analytics coach works from the same numbers when it proposes changes.

![The Stats page (demo data)](images/shot-stats.png)

## Roadmap

The project's own documents, read from `Claude/docs/`: the game idea, spec and plan, the roadmap, bugs, status and release readiness. It is a read-only view of what the agents keep up to date. The full path of a game is in the chapter *From an idea to a playable game*.

**What you see**

- Three progress bars at the top: **Roadmap progress**, **Bug fixing progress** and **Release status**.
- **Next action** (1.114): the card has a fixed order: **Found** (where we are), **Advice** (what Claude does), **Then**, and last, in an amber box, the **Question for you**. It has a **Copy text** button: nothing runs by itself, you paste the text in Claude Code and every change still waits for your approval. A task that is built and only waits for your playtest is shown as "Your turn", never as "Claude is building". The project name shows next to it and in the connection line (for a UEFN project the name of the folder above `Content`).
- **The loop bar** (1.117): under the steps Release to Play and confirm, a bar shows the tasks of the release in progress (for example `P1-R1: 6/11 tasks`). Those steps repeat for every release, so they have their own colour. When you confirm the release in *Play and confirm*, the bar moves to the next release of the Release column of `ROADMAP.md`; *Later* is the backlog and is not counted. The same step shows a counter of tasks done.
- **Running means In progress** (1.124.117): as soon as a worker takes a package, every task it covers shows **In progress**; if the package is given back, each task gets its earlier status again.
- **A switch per task, a whole release or section, and Fix all** (1.124.116): each release, and the Tasks, Bugs, Audit and Performance sections, have **Put in pipeline** and **Take out**. They work like the switch, once per task, after a list of what will be queued and what is skipped (done, waiting for you, already queued, running). **Fix all** also moves the tasks it activates into the active release in `ROADMAP.md` (the lowest release with a task in progress), keeping a copy of the file in `Claude/backup`. Every open task row has a switch, *in the pipeline* or *off*. On asks first, then queues only that task: its waiting package is moved back into the queue, or one command is made from a fixed text. Off takes a task out only while it has not started: the package goes back to waiting and the planner routines leave it there, or a command made by the switch is parked in `Claude/relay/withdrawn`. A running task, or one queued in a command shared with other tasks, has the switch locked on with the reason. The banner and the status column show **Scheduled**, **In progress**, then **Done**. The Audit tab shows, for every finding, the task and the release that carry it (the Source column of `ROADMAP.md`: `AUDIT #4`). If no Claude Code session is polling the mailbox the banner says **Nobody is listening**; since 1.121.6 a new session starts `/relay` by itself (switch it off with an empty file `Claude/relay/NO-AUTOSTART`).
- **The Pipeline column** (1.124.119): in the task tables the switch sits in its own column right after the ID. The word beside it is the real state: **running** (a worker is working on the task now), **blocked**, **no worker** (its package is claimed but no worker is active on it), **shared command**, **in pipeline** (queued) or **off**.
- **The Roadmap tab** (1.122): the releases in progress or queued sit in a grid of at most four per row, the finished ones are one thin line each under it: no horizontal scrollbar. Every piece of work is a task with a *Kind* (feature, bug, audit, perf) and a *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Audit and Performance tabs** (1.117): in the second row of tabs (Roadmap, Tasks, Bugs, Audit, Performance, Documents), *Audit* shows the last audit (bugs by severity, what was verified and what was not) and *Performance* shows `PERFORMANCE.md` (metrics against the budget, memory in MB, the worst areas). The second row has the same look as the top menu.
- **The workflow as arrows** (1.114): Idea, Spec, Genre, Plan, Release, Environment, Build, Your turn, Learn, Audit, Delivery, Play and confirm. The arrow of the step in progress is lit and pulses; a finished step turns fully green; the ones not started are grey. When a step finishes, the page opens the next one by itself, so while Claude Code works you do not have to click: Build shows each task row light up as it changes, Environment each scenery row. A task blocked on something only you can do turns the Build arrow red and the flow stops there until you act. Roadmap, Tasks, Bugs, Audit, Performance and Documents are the small tabs below. Every step shows its page even before there is any data (greyed, with the command that fills it), so you can see what is coming.
- **Your turn and Play and confirm** (1.115): two steps where only you act. The "Your turn" step lists what the build waits for (a device field the tools cannot fill, a choice), each with a **Done** button; the agent waits and goes on by itself when all are done. The last step lists the main things the player does (from the game loop); you play, and press **Gameplay works: confirm** only if you saw it work. What the agent checked by itself during the build is shown in the Build panel, not asked of you again.
- **Ideas** (Idea step): one tab per idea, up to 5, each with its score, verdict, weak points and score history, and a **Compare** tab. With `/spec --improve N` you rework an idea to raise its score; `/spec --new-idea` adds another. If you have your own material (notes, a half-written spec) give it to `/spec`: it is the starting point; with nothing, Claude Code proposes three ideas and works with you.
- **A new map** shows something else on purpose: the three top cards become the journey (0 of 8 steps), bugs 0 and the release not started, and the next action card offers only two ways in: your own game (`/spec`) or the demo (`/demo`, `/demo --auto`), each with a copy button.
- **The demo clock** is a box next to the next action, visible unless you press **Hide next action and demo**: hours, minutes and seconds in tiles, at 00:00:00 until a demo starts. While it runs it shows the running phase; when it has finished it says "Last demo finished in ..." with the date, so an old run is never mistaken for a current one.
- **The same header on every page**: the island strip (with a note while the map is not published), then the detail of the page. The session, tokens and project cards stay on the Console page only, so the other pages keep their room for data. Under the strip a line shows the commands useful on that page, and the footer of every page links to **All commands**, the list of every command of the kit (`/commands` chapter, written from the command files, so it is always the real one).
- **Pilot demo** (the demo box above the steps): **Copy text** next to `/demo` (with you) and `/demo --auto` (on its own). They run the complete Chicken Roundup example into a test project; the **Demo timer** shows the total time on top and, smaller below, the running phase with its own time; it stops when everything is ready.
- **Files parked for cleaning** (What's new and Models pages): the kit never deletes your files; replaced or old ones wait in the `_to_delete` folder of the project. **Open the folder to inspect** shows it in the file manager; **Delete everything** or **Delete this one** (one parked folder at a time, with a second click to confirm) cleans it when you decide. Old projects are migrated automatically on `/kit-update`: the old demo copy folder is moved there.
- **Roadmap, open tasks by release**: what is still to do, grouped by the release it belongs to.
- **Open bugs, sorted by severity**: the worst first, with status.
- **Recent status**: the priorities and the actions that wait for you, taken from `STATUS.md`.
- **Documentation**: one card per document (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; the first three carry a NEW badge). Click one to read it, rendered or as raw text. A document that does not exist yet says "not created yet" instead of failing to open.
- **Live, who is working now**: the agents active at this moment.

The page follows the files: when an agent saves a document, the page redraws within about five seconds, so you can keep the tab open.

**Why it is there.** So you can see where the project stands without opening files, and check what the agents wrote. `planner-docs` is the only one that edits the roadmap and the status; you read, and approve what asks for your decision.

![The Roadmap page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Roadmap page, Idea tab](images/shot-docs-idea.png)

## Flow

A live map of how the kit works, in six columns: Actors, Control, Hooks and guards, Orchestration, Router and skills, and MCP, UEFN and kit.

**What you see**

- Numbers at the top: active tracks, relay, roadmap, agents and tasks done.
- A timeline (15 min, 1 h, 6 h, 24 h, **Live**) to replay the past.
- On the right, Parallel tracks, Flows (pick one and its path lights up) and Steps.
- Tabs below list agents, skills, hooks, MCP, providers, commands and the second brain.

**Why it is there.** To see where a task is, what it is doing and why it waits.

![The Flow page (demo data)](images/shot-flow.png)

**What is running now.** Every package a worker holds has its own line: who has it, the task, the sub-agent (from the moment it starts), the model, and whether it is working, waiting for the model, paused because the free models are busy, blocked or stopped, with the reason. A red triangle on a box shows what failed there: a stalled pipeline guardian, a failed step, a locked roadmap or a lease that ran out. A worker that is only waiting does not light up the map.

## Knowledge

**Knowledge** shows what the kit has learned, and what waits for you. At the top, four cards (what waits for you, lessons, recipes, the projects the kit learns from), each with a ring, and a **LEARN** block with one button: *Learn from this map* or *Learn from this product*. Under them, the tabs:

- **To approve**: lessons from your work, lesson packs and recipes that came back from the community, and the lessons of a Fab product. One list, five per page, with *Approve all*. What you approve leaves the list.
- **To share**: everything that can leave your computer (lessons, recipes, the UEFN MCP proof) in one list, with its state (collected, ready, shared, private) and a **Keep private** button. On the maintainer's computer ready items go out with the next release; the Community tab has a *View* switch (Maintainer / Contributor) to see what a user sees.
- **Lessons**, **Recipes**, **Skills**: everything the kit knows, with filters and a search.
- **Maps & products**: every project the kit learns from, with a bar for how much is learned.
- **This map** (or **This product** in a Fab product): the genre and type, the steps of the learning, the blueprint and the recipes of the project you are in.
- **Editor tools** (before 43.00: UEFN MCP): the whole toolset in the same five states, for tools and for recipes: **proven on this UEFN** (the exact call worked while doing real work, on the UEFN build that is open now), **proven on an earlier UEFN, replay here** (it worked before, on 43.00 or earlier, or the build was not recorded (rows before 1.124.76): not proven here until a call of the same form works on this build), **answered** (the tool replied once), **not tried** and **to replay** (a call that failed, or a tool Epic changed, renamed its arguments or removed). The *By area* line is closed by default (it says how many areas there are, how many have a proven tool and the three largest); open it for a bar with the same four colours per area, in two columns. The page remembers if you left it open, and a long area name is shortened with a tooltip that shows the full name. Beside it, *Autodiscovery* shows what was found by itself (new, renamed, reworded, removed tools; first-seen dates; Epic's skills) and a compact *Not in the kit yet* list. Under the recipe line, *Checked against the editor tools* says how many recipes are unchanged, renamed (new name), have arguments changed, have their tool gone or are ambiguous, and how many use a tool the server marks write or execute. The *Validation* line counts every tool as **ok** (it answered), **failed** (a call that gave an error, in red, only when there is one) or **not tried** (nobody has called it yet, in grey): a tool that was never called is never counted as failed. The numbers follow the lab: every answered call in its ledger moves a tool to *answered*. It fills by itself, see [The MCP engine](ch:mcp-engine).
- **Community**: the switch to share, covered in [Community](ch:community).

In a Fab product the console also has a **Checklist** tab (see [A Fab product project](ch:fab-product-project)).

The tabs carry small counters with real numbers, hidden at zero: **Knowledge** shows the lessons or pack updates waiting for your yes (plus a genre to confirm), **Roadmap** shows the tasks that wait for you (your playtest or your decision). The current tab is a filled pill with a soft gradient. More in [Skills and lessons](ch:skills-and-lessons).

**Why it is there.** The kit learns from your maps, and you decide what it keeps. This page is where you approve or reject a lesson, see how much of UEFN's toolset the kit really uses, and choose whether to share anything with the community.

![The Knowledge page (demo data)](images/shot-skills.png)

## What's new

The last release in plain words, the skills that improved, the top contributors, the thanks, and a link to submit an issue on GitHub. Right under the numbers a small card asks you to put a star on the repo and follow for updates on X. It also shows your own part: whether sharing is on, how many lessons you shared, and whether your map is published.

**Why it is there.** After an update, to know what changed and whether it concerns you, and to see the community's part in it.

![The What's new page (demo data)](images/shot-news.png)

## Models

Free routing on or off, how Cod works (Free, Paid (plan), Mixed (plan then free), Safe), your provider keys with **Test keys**, the Keeper, the models used in the last 72 hours and the last errors. It needs the free router running: see [Free models and 24/7](ch:free-models).

**Why it is there.** So you can choose what a session costs and see which free models really answer.

![The Models page (demo data)](images/shot-models.png)

## Score

How far the project is against its own plan, release by release. A chart shows the plan, what is built and what is proven, with a forecast at the current pace. Under it, every criterion has a traffic light (red act now, yellow watch, green fine) and a number saying where to work first. The primary criteria are the quality criteria of the contest or genre (70 points); the additional ones are ours (feasibility, scope, retention, publishing readiness, documentation; 30 points); a bonus track is shown but not counted.

Nothing is typed by hand. The page reads ROADMAP, BUGS and the release-readiness verdict of the project, so closing a task or a bug in the docs moves the score by itself. Tasks the page cannot link to a criterion are listed, and the team classifies them. New criteria are proposed on the Knowledge page and need your approval.

**Readiness** (1.114): under the four tiles, one honest number out of 100. Only proven work counts (open bugs already lower it); a criterion fed by a single task counts half, because a small sample proves little; a task marked Done with no written proof after the word counts half, and the page names it. The **Scope** criterion compares the plan with the number of tasks when work started: while the plan is still being written it does not count as scope creep.

**Why it is there.** To see at a glance what is missing in an advanced project, and to compare one release with the previous one.

![The Score page (demo data)](images/shot-score.png)

## The header, on every page

Logo, title and version, the menu, then a row under the title: **Aura** (six small cubes that change the accent colour), **Drift** (the colour fades by itself from one to the next) and **Motion** (always show the movement, even when your system has animation effects off). Then **♪ Music** and a small volume slider: background music while you work (see below). Under the menu, the island strip: the project, the island code (`0000-0000-0000` until the map is published, so the strip does not move) and the genre chip.

## Background music

**♪ Music** in the header plays the audio files of `Claude/music` in your project one after the other, in a loop (mp3, m4a, mp4, ogg, wav; alphabetical order, so start names with `01 `, `02 `... to choose it). The slider next to it sets the volume. The switch, the volume, the track and the position are kept by your browser, so another console page continues the music; after a page change a browser may want one click: the button then says **Resume**. The kit ships one track, `Nocturnal Focus.mp3`, once: delete it or add your own, a kit update never touches that folder again. Instructions are also in `Claude/music/README.md`.

## How the pages look and move (1.114)

Every page is built from the same pieces, so you learn one page and know them all.

- **Colour means status**: green is done and proven, amber is your turn, red is blocked, cyan is running now, grey is not started. A dot shape or a word always goes with the colour.
- **Motion shows life, and costs almost nothing**: a ring around what is running, a slow breath on what waits, a light moving across the step in progress. Nothing moves when nothing runs. If your system asks for reduced motion, every animation stops.
- **Numbers line up** in tables and counters, and text lines stay short enough to read.
- **The panels breathe**, each at its own rhythm (3 to 6 seconds), the one card a page is about a little stronger. A thin light crosses the top of the page every few seconds, the "live" dots pulse, and a number that changes gives a small tick.
- **Pixel wave**: when the data inside a panel really changes, a short wave of small translucent cubes passes over it, fast or slow, in a random direction. At most one wave per panel every 8 seconds. To turn it off, run `localStorage.setItem("kit-pixel-wave","off")` in the browser console of the page.
- **Aura**: six small cubes under the title (Cyan, Blue, Violet, Magenta, Teal, Ice) change the accent colour of the glow, the pixel wave and the title. The status colours (green, amber, red) are never themed. The cubes pulse one after the other, each at its own speed. Your choice is kept in this browser.
- **Aura Auto**: the `Drift` button next to the cubes lets the aura drift by itself, fading the gradient from one colour to the next (3 to 8 seconds), then resting for an irregular time (a second or two, or up to 15). Click a cube to take control again.
- **Bars and rings**: a progress bar eases to its new width (and grows from zero the first time), a light runs along the full bars, the rings fill with a soft curve and the percentages count up.
- **Motion**: the button next to Drift. Off follows your system; on (lit) always shows the movement, even when Windows has "Animation effects" off.
- **Hover**: every box lifts a little when the mouse passes over it and starts its own animation: a wave of cubes, bars growing again from zero, rings filling again and percentages counting up. It works the same on every page, including Skills.
- **Reduced motion**: if Windows has "Animation effects" off, the page stops everything that moves (the light on top, the tick, the lift on hover); the breathing and the dots, which only change brightness, stay.
- **The selected tab has an underline**, not a coloured bar on its side.
- **Keyboard**: every button and field shows a clear outline when you reach it with the Tab key.

The rules and the reasons are in [the console design](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md) and what each page is for in [the console product notes](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). If you add or change a page, run `python Claude/hooks/ui_lint.py`: it must print `ui_lint: ok`.

**Update banner.** When your computer holds a newer kit version than the project you are in, the console says so. Run `/kit-update`, open a new session, and reload the page.

## Page text in your language

Page text that is marked for translation follows the console language of the Settings page. English pages are served as they are, and a text with no translation stays in English. How a text is marked is in `i18n/README.md` of the kit. The review screen is the first page whose whole text, including the texts its script shows, comes from the language files. The check `python tools/i18n_lint.py` lists the texts of the console pages that are still written in English without a marker; it only warns.

## The on/off switch of the automatic pipeline

The switches are on the Roadmap page, next to the workflow arrows.

One switch turns the automatic pipeline on and off. Its position shows what is really running: **on**, **off**, or **stopping** while the current cycle finishes (click it again to cancel the stop). Turning it off asks you to confirm.

The **Lock** switch next to it holds the pipeline's lock on purpose, so that no new one starts (a running one keeps running). Turning it off removes a lock set by hand or left by a process that is gone. For a process that has not finished a cycle for over 30 minutes it asks first, and it never kills the process. The line below shows who holds the lock, its age and the project folder the console is reading.

Turning it on builds the guardian command itself (`python tools/pipeline_guardian.py supervise --lab <lab>`) from the Python in use and the real lab folder. A hand-written `plan/START-KIT-GUARDIAN-LOOP.cmd` is ignored. If no guardian shows up within 8 seconds, the button shows the reason (the last guardian log line) instead of staying red. `/kit-doctor` lists an old launcher file that points to a missing folder.

To run the pipeline without opening the console, double-click `Claude/start-pipeline.cmd` (Windows). It starts the pipeline and the free-model router in the background: no console page, no browser, no UEFN. Starting it twice keeps one pipeline per project. With the **Lock** switch on it starts no pipeline and says how to unlock it.

## The kit cleans itself

After days or weeks away, old leftovers must not block the pipeline. At every kit start, and once a day while the pipeline runs, the kit tidies the project:

- expired leases, and packages whose task is already Done or Out of scope, are moved aside;
- a lock whose owner is gone is removed (a lock you set by hand never is);
- a brake for one worker (`relay/STOP-cod`) that waits for a version you have already published is moved aside;
- a task left **In progress** with nobody working on it goes back to **To do**;
- an `after:` pointing at a finished task counts as met.

Nothing of yours is deleted. Moved files stay in `Claude/relay/archive/self-clean/` for 30 days (setting `pipeline.archive_retention_days`, 0 keeps them forever), then only the files the tidy-up put there are deleted. The Problems page shows what the last tidy-up did. `Claude/logs/self-clean.log` says what happened. Your own `STOP` files are never touched. To see what it would do without changing anything: `python tools/cleanup.py --self-clean --lab <lab>`.

Logs are rotated once a day, and at kit start when a day was missed. The lines of past days move from each log into `logs/archive/` as compressed `.gz` files, one per log and day. Archives of the text logs (`*.log`) older than 7 days are deleted (setting `logs.keep_days`). Archives of the `.jsonl` records are never deleted: the console reads them together with the live file, so its numbers do not change. This covers the project's `Claude/logs`, the kit's own logs and the router's. Data files (token ledger, model health, recipes, MCP map) are never touched. A log another program holds open is retried and left for the next run.

The Settings page also has the switch "Sub-agents" (on by default) and the number "Max sub-agents" (1 to 5): paid workers may start helpers on a package; free models never do.

The pipeline also no longer ends by itself: an error in one cycle is reported and the next cycle runs, and after a kit update it starts its new version on its own.

## Settings

Settings, last in the menu, opens the kit settings by topic in two columns, with a search box, a **language** list and one **Reset all** button that asks you to confirm. Model settings are on the Models page; pipeline on and off is on the Roadmap page.

![The Settings page](images/shot-settings.png)

## The Problems page

The page lists only what is still wrong. Equal messages are one row; the rows with the most events come first, one page at a time, with **Previous** and **Next**.

Nothing has to be ticked off. At every cycle of the pipeline a problem that is solved is removed: the package is finished, the blocked branch is merged, the missing file is back, the worker is up again. A parked package stays until you split it, fix it or drop it. Messages the kit cannot check are removed after 7 days (`console.problems_retention_days` in the settings).

A package that only waits for its turn is not reported as a problem.

![The Problems page (demo data)](images/shot-problems.png)

## Which worker the automatic pipeline starts

The automatic pipeline starts a worker program for each waiting package. There are two, and neither is required: **Cod** (Claude Code run headless, `claude -p`, through the same router and free models as the Cod you talk to) and **OpenCode**. The setting is `pipeline.worker` in `Claude/config/kit-settings.json`:

- `auto` (the default) uses what is installed. A package goes to the worker named in its `worker:` header line (no line means Cod). With only Claude Code installed, OpenCode packages simply wait.
- `cod` or `opencode` forces one worker.

The kit builds the command from the program it finds, so there is no path to write by hand. A worker that is not installed is never an error of the whole pipeline: it is said once in `logs/watchdog.log` and in the pipeline box ("opencode: not installed, 0 packages affected", "cod: ready"), and only its own packages wait. When neither program is found the box says "No worker program found: install Claude Code or set pipeline.worker". `pipeline.max_parallel` (default 5) limits how many Cod packages run at once. The watchdog treats your interactive session, the pipeline and OpenCode as three separate lanes (T-838): recent activity of an interactive session no longer stops the pipeline from starting its next package; it still waits when every slot holds a package in `relay/running`, or after a recent usage limit or block.

The kit touches only UEFN projects and only its own console. A folder with the same `Claude/` layout but no `.uefnproject` file (next to or above it) and no installer marker is left untouched by the sync. Restarting the console stops only the server this project started, checked by its project, kit id, process number and command line; a program that merely holds the console port, or the console of another project, is never stopped.
