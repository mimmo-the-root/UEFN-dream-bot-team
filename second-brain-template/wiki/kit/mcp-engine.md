---
tags: [kit, manual]
created: kit-1.128.31
updated: kit-1.128.31
sources: [docs/manual/mcp-engine.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# The MCP engine

UEFN's MCP server is how the agents read and change what is inside UEFN: devices in the level, widgets, Verse files, assets, even a running session. It is the engine under almost everything the kit does, and it grows quickly.

## Why the kit maps it

Epic adds tools to the MCP faster than it announces them. A tool nobody knows about is a tool nobody uses. On the first full map, made on UEFN 42.40, the server offered **28 toolsets and 388 tools**, while the kit's own tool contracts documented **6**. That is under 2%.

So the kit does two things: it takes one complete map of the MCP, and from then on it tells you what changed.

## What is in it today

These families were seen in the first map. Read-only use is always fine; anything that writes, saves, builds or starts a session asks you first.

| Family | What it can do |
|---|---|
| Devices | Read and set device properties, wiring and events; place devices. |
| Widgets (UMG, Verse fields, view bindings, animations) | Read widget trees and fields, create and edit widget blueprints. |
| Verse | List and write Verse files, build the project. |
| Sessions | Start a session, push changes, read client logs. |
| Scene graph | Entities and their components. |
| Editor | Capture the viewport, read logs, run batches of calls. |
| Assets | Materials, Niagara, physics, data and curve tables, textures, meshes. |

Most of this is **not yet used by the kit**. Reading widget trees worked on the first test; writing is exposed but still to be tried. Starting a session, reading client logs and capturing the viewport look like the road to automatic playtests and screenshots, but that is a guess from the tool names, not something proven.

## The kit maps it by itself

You do nothing. At every session start the kit looks, in a fraction of a second, whether UEFN's MCP is answering. If it is, and the last full map is older than six hours, it maps the whole MCP in the background and tests the safe tools. Between full maps it makes a cheaper look (only the list of tools, at most every ten minutes) and compares a fingerprint of the whole catalog with the saved one: if Epic changed anything without a release or a version number, the full map runs at once. It costs no AI tokens and never delays the session. If UEFN is closed it stays silent and tries again next time.

**What the Knowledge page shows (Editor tools).** An Autodiscovery box counts what was found since the first map: just discovered (7 and 30 days), reworded, and the latest new tools with the day they were first seen. A tool that only changed its name is not new: it is matched to the old one (same description, same arguments, or the shipped 43.00 name table) and keeps its first-seen day.

**Are renamed tools still valid?** A renamed tool with the same description and the same arguments is the same tool: its recipes stay valid. An update does not ask you to test everything again. Only a recipe that sends an argument its tool no longer has, or whose tool is gone, shows as **does not work**. New tools start as **not tried yet**, and writing tools are never called in bulk.

The kit saves:

- the **map**, a readable catalog grouped by toolset, with a read or write guess for each tool, whether it was tested, and a mark on the ones the kit already uses;
- the **news**: the tools added, removed or changed since the last map, with a line on what each new tool does;
- the **history**: the previous map, and a line in a change log for every change, with the date and the UEFN version.

This works on its own, whether or not a new kit release is published: it reads your UEFN, not the kit repository.

The MCP belongs to UEFN, not to a project, so there is **one map for all your projects**. It lives in `.claude\skills\mcp-tool-contracts\references\map\` in your user folder. The descriptions in it are Epic's text, so this folder stays on your computer and is never published or copied into a project.

## The tests

The kit also tests the MCP, safely. It only calls tools that are read-only (the server says so, or the name starts with get, list, find, describe, query, search, count, is or has) and that need no arguments. Writing tools are never called. Each result is recorded, and a tool that worked last time and fails now is reported as **stopped working**: that is how you notice an UEFN update that broke something before it breaks your session.

You can see the numbers on the **Knowledge** page of the console, in the UEFN MCP section: how many tools have a recipe out of the total, and how many of those are proven (recomputed at every map, so you see it grow as recipes are added), what the tests found, and the latest news.

## How the agents use it

The coder, the QA agent and the bootstrap agent are told: before doing something through UEFN, search the map (`mcp_map.py --find` followed by a few words) and prefer a purpose-built tool to a workaround. They never guess a tool name. When the map finds news at the start of a session, the agent tells you in two lines what is new and what it could do for your maps, and only proposes.

## Noticing what changed

The map refreshes itself, so the news arrive the next time you open a session after UEFN was open. `/mcp-snapshot` does the same right away if you do not want to wait. `/kit-doctor` adds a note when there is no map yet, or when UEFN has not been open for a month. It is a note, never a problem.

## Recipes after a new UEFN

When UEFN changes a tool, the recipes that use it stay as they are until a real call says otherwise. `python Claude/hooks/recipes_status.py --stale` still lists the recipes whose tool changed or was removed, from the saved map history, for whoever wants to replay them with the lab guard.

## What happens with the news

1. The agent tells you what is new and what it could be used for. Nothing changes because of it without your yes.
2. When a tool proves useful, it goes into the kit's tool contracts, so every agent uses the same one and the same way.
3. Tools the kit relies on are listed in `Claude/reference/mcp-known-tools.json`; that is what the "kit uses" count is based on.

> **Warning** Writing tools change your project. Save only the paths you changed: an empty list saves every unsaved asset in the project, including work you did not mean to save. The agents are told this, and it is worth knowing yourself.

> **Note** If UEFN is closed or the MCP is not reachable, the map is not made and nothing is guessed. An old map is better than an invented one.

## The exploration lab

To learn what a tool really does, the kit has a lab module (`Claude/hooks/mcp_lab.py`). An agent uses it to call any MCP tool; every call is written to `Claude/logs/explore-ledger.jsonl`, and the safety rules live in the code, not in a request.

- **In a real project** the lab only writes inside a `KitTest` folder, needs a switch for level and play-session tools, and never deletes.
- **In a laboratory project** (a clean project you can throw away) you set `LAB_AGGRESSIVE=1` and `LAB_ROOT=/<project name>` and create the file `Claude/LAB-PROJECT.txt`. The lab starts only if that file exists and the open level is really inside that project. Then it can delete, place devices, run game sessions, edit Verse and run Python. It never quits or restarts the editor and never touches a disk path outside the project.

What an exploration finds is written once, per area, in the kit (`mcp-tool-contracts/references/areas/`), so nobody repeats the work. The mission to give to the explorer is in `mcp-tool-contracts/references/exploration-mission.md`.

## Calls the kit refuses

Two reads are known to be huge: `find_assets` with no filter (about 120 MB, the connection to the editor closes) and `GetLogEntries` with `maxEntries` 0 and no pattern (about 2.4 MB). A hook (`mcp_heavy_guard.py`) refuses them before they reach the editor and says what to pass instead: a `folder_path` plus a `name`, an `asset_type` or `tags`, or a `pattern`. It costs nothing and cannot be talked out of it; the owner can switch it off with `UEFN_KIT_GUARD=0`.

## Long batteries

In a laboratory project the kit can test the whole toolset without anyone writing a test per tool. `Claude/hooks/mcp_cover.py` reads each tool's input and output schema, notices which tools produce which kind of object (a tool that returns a widget blueprint can make the fixture another tool needs), builds those fixtures, and calls every tool, in several passes. Destructive tools run last, and listing tools are limited to a test folder so they cannot return the whole engine. The result is `Claude/docs/mcp/COVERAGE.md`: how many tools answered, how many are alive but still need a recipe, and which kinds of object we cannot make yet.

Three more suites repeat things to find what a single call hides: `soak` repeats create, edit, compile, save and delete many times and warns if the editor gets slower; `session` runs the game-session loop several times with timings and always stops the session; `mapcheck` confirms the saved map still matches the server.

`Claude/hooks/mcp_queue.py` runs them one after the other. Start it in a second terminal and it waits, spending no tokens, until the exploration is finished, then runs the four suites and writes `QUEUE-REPORT.md`.

## How sure is a recipe?

Each tool and each recipe is in one of three states: **works**, **does not work** or **not tried yet**. A recipe works when that exact kind of call (same tool, same argument names, same on/off switches; the text and numbers do not matter) succeeded while someone was really working. Calls made by exploring in the lab or by the long batteries do not count.

**Does a proof expire?** No. A tool or recipe is in one of three states: **works**, **does not work** or **not tried yet**. A UEFN or kit update does not change the state and asks for no retest. A later real call that fails turns it to *does not work*; a later real success turns it back. The UEFN build of each call is still written in the work log, as data only.

You do not have to do anything. Every call your agents make to UEFN during real work is noted by a small hook (`Claude/hooks/mcp_work_log.py`) in `Claude/logs/explore-ledger.jsonl`, on your computer only. The proof is also kept in your profile (`~/.claude/mcp-evidence.json`, only the names of the argument fields), so deleting a project does not lose it. `python Claude/hooks/recipes_status.py --report` prints where you stand and writes nothing. The Knowledge tab shows the same in the UEFN MCP tools card. A proof made in one project also counts in every other project on the same computer, as long as the UEFN build is the same.

To share what you proved, open the Knowledge tab (Contribute to the community is on by default) and press **Contribute** next to *UEFN MCP evidence* in *To share*. The box *New recipes to release*, in *Editor tools*, lists the recipes your work proved, with their state and the **Keep private** / **Promote all** buttons. You see the exact JSON, then finish on GitHub with your own account; nothing is sent by the kit. (From a terminal, `recipes_status.py --export out.json` makes the same file.) The file holds only a count per recipe (how many times it worked, how many failed, the last short error). It has no arguments, no paths and no project names, so it cannot reveal your islands. The maintainer merges the counts from many people and, with `--apply --write`, marks the recipes as proven in the next release. The next battery skips recipes that are already proven, and a recipe it replays with its own arguments and that works becomes proven too.

You can also skip the long batteries completely: if enough people share what they proved, the recipes become proven release after release. The batteries only make it faster. At each release only a validation run made through the guarded wrapper (`mcp_lab.py`) on the UEFN build the kit maps at that moment can turn a recipe proven for everybody; a call made during ordinary work never does.

## How a call is made, and what happens when it fails

**Arguments come from the server.** Before a call the kit compares the argument names with the schema the server publishes. A missing or wrong name is answered on your computer with one line that says how to correct it, so nothing is sent and no long error comes back.

**A failed call is not repeated as it is.** After a rejection the same call with the same arguments is held back for 24 hours (the retry brake): change the arguments or fix the cause. Compiling is never held (its result depends on your files, not on the arguments), and trying a held call again does not restart the 24 hours.

**One thing is fixed by itself.** In the lab, when a read is refused because something has to be opened first (a level sequence, for example), the wrapper opens it, repeats the read once and remembers the step. Writes are never repeated on their own.

**What is written down.** A call made during real work that reaches the editor goes into a local log as answered or rejected. The lab wrapper also writes the calls it refuses and those that get no answer, with the reason. A call the guard stops before it leaves is not sent: the reason is shown on the spot. `Claude/hooks/mcp_lessons.py` lists the errors that keep coming back.

**Last real test (UEFN 6.0.0, 28 December 2026).** In the last pass over the tools not yet proven, 41 ended without a successful call. The causes: an object UEFN does not allow, an object the editor cannot see when passed by name, a known crash risk, or a step a person has to do in the editor.

| Toolset | Tools without a successful call |
|---|---|
| ControlRigSequencerEditorLibrary | 10 |
| SequencerAnimToolsEditorLibrary | 6 |
| MovieSceneSectionExtensions | 4 |
| MovieSceneSequenceExtensions | 3 |
| WidgetBlueprintEditorSubsystem | 3 |
| LevelSequenceEditorSubsystem | 3 |
| SessionToolset | 2 |
| PCGToolset | 2 |
| PCGEditorSubsystem | 2 |
| MetaSoundAuthoringToolset | 1 |
| MovieScenePropertyTrackExtensions | 1 |
| VerseFieldsToolset | 1 |
| ProfilerToolset | 1 |
| CanvasToolset | 1 |
| MVVMToolset | 1 |

## When UEFN closes or crashes

`Claude/hooks/uefn_session.py` tells what UEFN is doing and, only after a crash, can start it again. It follows an open-source editor bridge idea; the licence credit is in the kit's third-party notices.

- `python Claude/hooks/uefn_session.py status` only looks, never changes anything. It reads the editor log, the running programs and the two ports, and answers one of: not running, starting, hub (the start screen), opening, project open, closing, another project open, open failed, crash dialog.
- `python Claude/hooks/uefn_session.py recover` starts the project again. It refuses unless all of this is true: no editor is running, the last run ended in a crash, you switched it on (`auto-recover: yes` in `Claude/LAB-PROJECT.txt`, or `UEFN_AUTO_RECOVER=1`; it is off by default), it is the same project, and it has not already tried twice in the last 30 minutes. `--wait 180` waits until the project is open again (about a minute in practice).
- A normal close is not a crash. A killed editor is a crash. The crash window from Epic's reporter next to a healthy editor is not a crash either.
- **A running editor is never closed or killed by an agent.** If UEFN stops on the start screen, the agent tells you and you open the project. To avoid that, set UEFN to open the last project on start: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (only while UEFN is closed; it keeps a backup).

## UEFN 43.00: 807 tools, named one by one

Before the first map exists (a fresh install), the Editor tools card says so: the tool list that ships with the kit is the 43.00 baseline and the list of your own UEFN is read from the gateway at the first connect.

Today the server of UEFN 6.0.0 offers **109 toolsets and 1676 tools** (668 read, 905 write and 103 execute by the server's own accessMode). This section is the story of 43.00.

On 43.00 the server offers **807 tools in 24 toolsets**. Each tool has its own name for Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) instead of one generic `call_tool`; scripts are asynchronous (`async def run()` with `await execute_tool(...)`); argument names are camelCase and the filter of `FindAssets` is nested. The kit's guards, the console and the recipes read both the old and the new shape, and a shipped table (`mcp-names-43.json`) joins the old tool names to the new ones, so a recipe or a proof is not lost when a tool is only renamed. UEFN is also the container of other Unreal Editor tools (MetaSound, Niagara, PCG, Sequencer, MetaHuman and more): they appear as toolsets of the same server and are covered like the rest.

**A silent update is noticed.** The 43.00 server reports no version at all, so the kit compares a fingerprint of the whole catalog and finds renames (same description, or the same name with other case or underscores), new tools with their first-seen date, reworded tools and removed tools, even between two UEFN releases. A cheap look at the list of tools runs at most every ten minutes; the full map and tests only when the fingerprint changed.

**Do I test everything again after a rename?** No. A tool that was only renamed, with the same description and argument names, keeps its proof. A recipe shows **does not work** only when an argument name it sends is gone, or its tool disappeared.

**Tools that stop the editor.** A tool that closed the connection or crashed the editor goes on an avoid list (`mcp-avoid.json`, plus a list the map learns on your computer). The guard refuses it, the safe tests skip it, and only you can remove it after trying it in a throwaway project. Tools that wait for you to act in the viewport (like the PCG spline drawing) are on the list too. `tests/test_guard_names.py` checks, offline against the saved map, that every tool name in the avoid list, the rejection hints and the recipes still exists; a name that is gone is deleted from the guard files, or listed with a reason in `guard-names-allowlist.json`. `kit_doctor` shows the result in one line.

**Required arguments come from the server (1.124.86).** Before a call the kit checks the arguments the server's own input schema marks as required, for the current tool names (UEFN 6.0.0: 1676 tools, 1427 with required arguments; `python tools/build_required_args.py <schemas.json>` rebuilds the table). A missing one is refused with one line that says what to add. A tool whose schema the kit does not know is let through and noted once a day in `Claude/logs/mcp-preflight-ledger.jsonl`. The avoid list has the 6.0.0 names too: where the old tool no longer exists, its closest 6.0.0 tools are blocked until you try them in a throwaway project.

**One agent per area.** Ten agents each own a slice of the toolset (reads of the editor, the level and PCG, assets, devices, Scene Graph entities, Verse and sessions, UI, effects and audio, profiling, Sequencer), so two of them do not write to the editor at the same time. `python Claude/hooks/mcp_owner.py Toolset/Tool` says who owns a tool; a tool Epic adds tomorrow belongs to the main session until a rule names its owner.

**Epic's own skills.** The server lists about thirty skills of its own. The kit does not copy them: `uefn-epic-skills` says when to read one first and what the kit adds (what to decide and prove).

## Known traps of UEFN 43.00

- A level sequence made through the MCP is not saved by itself; an editor restart loses it. Save it, or rebuild it.
- Some tools stop the editor when called with made-up arguments, and the sample arguments of a map are made up. Call a tool with real ones, from a reading, or on a fixture made for it.
- Positions are shown in LUF but tools take engine XYZ.
- The project's class filter refuses some classes (a plain static mesh actor, for example); use a plain actor with a component.
- A preset or builder that reads an asset outside the project is refused by the lab guard: copy the asset into the lab first.
- Experimental features (the health and damage pipeline, the model NPCs, `timer`, `playable`, Gaussian splat) make an island that cannot be published.

## Known traps of UEFN 42.20

These are written in the skills too, so the agents avoid them.

- **Static mesh readers that crash the editor:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` and `agg_geom.export_text()`. Do not call them.
- **Dynamic input schema:** `GetDynamicInputSchema` crashed the editor once on an input that was not dynamic. Use it only on a verified dynamic input.
- **UI components:** `AddUIComponent` accepts only the classes the project permits; any other class answers "is not permitted in this project".
- **"Overwrite Existing Object":** creating an asset with a name that already exists opens a window that waits for a click and blocks the MCP. Pick a new name, or check first that it does not exist.
- **Tools marked `[experimental]`:** ask the owner before using them; the map shows them as "ask the owner first".
- **Editor in the background:** some calls wait until the UEFN window is in front. If a call hangs, say so instead of retrying in a loop.
- **Revision Control disconnected:** `StartSession` fails with "Validation failed" and the MCP can hang. Reconnect it first.
- **A call that changes something and times out:** it may have worked. The agent reads the editor state before any retry, so it does not create a second device, entity, file or session.
- **`save_assets` with no list of assets** would save every unsaved asset of the project. The kit's guard refuses it; the agent names the assets it changed.
- **Mesh numbers without the crash:** read the asset-registry tag `Triangles`, `static_materials`, the bounding box or the Nanite settings instead of the crashing readers.
- **More calls that crash the editor:** the console command `EDIT COPY` with no world context, and opening an asset editor from Python.
- **Calls that need a panel:** a call such as `SelectAssets` can time out when the panel it needs (the Content Browser) is not open or not ready. Other tools blame the 'Use Less CPU when in Background' setting; in our test the call answered in 1.4 s with another app on top, so check the panel first.
- **Rotations:** pass a rotator by name (roll, pitch, yaw), never by position; the order (roll, pitch, yaw) turns an actor the wrong way.
- **UEFN 42.40 asks two new questions** that block the editor until you answer: a trust prompt when a project opens and a notice to enable Python Editor Scripting.

## Discovery and the test battery (R17)

The kit does not only map the tools; it tries them. The first full map of the live server held **807 tools in 24 toolsets**, and a second map later found the same 807 tools, so nothing needed repair that day.

- **Read-only battery.** All 358 read-only tools were called once with empty arguments: 69 answered, 253 asked for arguments, 10 failed without an open sequence or a session, 20 were skipped on purpose and 6 were not in the live list. The check that runs the kit's standard 30 calls gave the same result before and after (21 of 30 pass).
- **Scripts save reading.** The same work done as 5 scripts instead of 52 direct calls returned 9,658 characters instead of 185,086 (-94.8%).
- **Recipes repair themselves.** When a tool changes an argument name, the repair tool maps the old recipe to the new name, queues one live re-check, and marks a recipe that cannot be saved as not working so it is never sent again. On real recipes this has not run yet: not measured.
- **Not yet tested.** The 411 write tools (they need a scratch level and test assets) and the 253 tools that need real arguments. The 38 dangerous tools stay untouched. The list with the reason for each is in `docs/R17-REPORT.md` and `docs/MCP-OPEN-TESTS.md`.

## The gateway form (MCP-1A)

Some UEFN builds show only four tools (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) and keep the real tools in toolsets: measured 109 toolsets and 1676 tools. The map reads them with `list_toolsets` and `describe_toolsets` (plural, a list of names, 12 per request) and saves each tool with its toolset name and tool name apart, because `call_tool` takes `toolset_name` and `tool_name` separately and answers "not found" for a name prefixed by its toolset. Only reads are made.

Read, write and execute come from the server's `accessMode`; the tool's name is used only when the server gives none. If the name and the server disagree, the tool counts as writing and the kit never calls it. `python Claude/hooks/mcp_map.py --contrasts` lists those tools (toolset, tool, what the name says, what the server says) in `Claude/logs/mcp-access-contrasts.md`. The Editor tools card shows read, write and execute separately.

## Recipes and the gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` checks every recipe against the saved map without running anything: tool present, declared accessMode, argument names still the same. A recipe whose tool only changed toolset name is *renamed*; one that no longer matches is listed in `Claude/logs/recipes-to-replay.md` and shows as **does not work**. `--apply` first copies the recipes and the registry of proven calls into `Claude/logs/recipes-backup-<time>/`, then renames the renamed ones. It never marks a recipe proven. If a schema cannot be read, nothing is written. The kit also runs `--apply` by itself when the tool list changes, at the background refresh of a session start.

## Sources
- The kit manual, chapter "The MCP engine" (docs/manual/mcp-engine.md), kit v1.128.31. Rebuilt on every kit release: do not edit this page, edit the manual.
