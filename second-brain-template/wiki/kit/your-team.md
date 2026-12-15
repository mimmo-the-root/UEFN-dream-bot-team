---
tags: [kit, manual]
created: kit-1.124.70
updated: kit-1.124.70
sources: [docs/manual/your-team.md]
type: kit
status: current
---
# Your team

Twenty-two agents, each with one narrow job, so that the one who writes is never the one who approves.

You do not need to remember all of them. In day-to-day work you talk to OpenCode, and it calls the right agent. You can also ask for one by name.

## How to call an agent

- In plain words: *use the coder agent to add the respawn checkpoint*.
- By name, which guarantees the hand-off: ask for the `coder` subagent with the task.
- Or just describe the task. OpenCode can pick the agent from each one's description.

## The path of one task

Every change follows the same five stages, shown live on the console:

1. **planner-docs** opens a task in the roadmap with its acceptance criteria.
2. **intent-gate** checks that the task is concrete enough to build without guessing.
3. **coder** writes the code and compiles it.
4. **intent-reviewer** checks that the result matches the acceptance criteria, line by line.
5. **compliance-reviewer** checks the kit's mechanical rules: logging, naming, multiplayer authority and so on. Only then does **planner-docs** mark the task Done.

> **Note** The coder never closes its own task. Two independent reviewers must pass it first.

## The agents and their models

Every agent runs on DeepSeek through OpenCode's built-in provider (default `deepseek/deepseek-chat`, which supports tool calling). You can point an agent or a light task at another model from `opencode models deepseek` by editing its `model:` line.

| Agent | Model | What it does |
|---|---|---|
| project-bootstrap | DeepSeek | Use once, at the start of a project: maps existing code or asks the questions for a new one. |
| planner-docs | DeepSeek | Owns the roadmap and the status. Opens and closes tasks. |
| intent-gate | DeepSeek | Checks the task is clear before any code is written. |
| coder | DeepSeek | Writes and fixes code, in a compile and fix loop. |
| coder-prep | DeepSeek | Internal helper: writes one independent area of code in parallel. |
| intent-reviewer | DeepSeek | First review gate: does it do what the task asked? |
| compliance-reviewer | DeepSeek | Second review gate: does it follow the kit's rules? |
| qa-regression | DeepSeek | Finds regressions and unseen bugs after changes and playtests. |
| release-gate | DeepSeek | Go or no-go before a release, from the project's own documents. |
| codebase-auditor | DeepSeek | Independent audit of the whole codebase, on demand. |
| skill-reflector | DeepSeek | Proposes lessons for your genre after a real playtest. |
| piece-orchestrator | DeepSeek | Cuts a big task into small pieces and runs each in a fresh short session (`/pieces`); a failed piece is cut again (up to 3 levels), then tried on the DeepSeek models in `UEFN_PIECE_MODELS` (default `deepseek/deepseek-chat`), then skipped: the run never stops on a failure. |
| learn-slicer | DeepSeek | Internal: runs ONE slice of the map learning (a batch of code, a batch of documents, the devices, the blueprint) with a fresh context; started only by `/learn-map`. |
| growth-manager | DeepSeek | Everything about getting the map found and played: titles, thumbnails, trailers, launch plans. |
| materials-expert | DeepSeek | Audits and reuses materials in the project. |
| template-reader | DeepSeek | Reads an Epic template, read only. |
| second-brain-librarian | DeepSeek | Optional: keeps a shared Obsidian vault of reusable mechanics. |
| second-brain-trainer | DeepSeek | Optional: a deliberate sweep of the project to fill that vault. |
| Explore | DeepSeek | Read-only search and reading: finds files, reads logs, lists what a folder holds, summarizes long documents. Use it instead of a general-purpose agent. It never edits or decides. |
| second-brain-scout | DeepSeek | Internal helper of the trainer: analyses one area, read only. |

The kit defaults every agent to `deepseek/deepseek-chat`. If your account has a cheaper DeepSeek model that supports tool calling, use it for bookkeeping/review agents by changing their `model:` line.

> **Tip** Agents that only check keep their reports short on purpose: their report lands in your main session, the most expensive place to spend words.

## The five MCP sub-agents

Five of the thirty-five are sub-agents that do the hands-on work through UEFN's MCP. You do not call them yourself: the `coder` calls them, one narrow task each (about 15 MCP calls, a reply of 10 lines at most), and assembles the result. Only one of them writes at a time, because the editor is a single shared instance.

| Sub-agent | Model | Job |
|---|---|---|
| mcp-build | DeepSeek | Exploration lab: Verse writes, `BuildAll`, scripting batches, in a disposable lab project. Not used to build your game. |
| mcp-session | DeepSeek | Play-in-editor smoke test and the log verdict. |
| mcp-level | DeepSeek | Exploration lab: actors, devices, event bindings, entities, meshes, physics assets, in a disposable lab project. Not used to build your game. |
| mcp-ui-assets | DeepSeek | Widget Blueprints, assets and data tables. |
| mcp-material-vfx | DeepSeek | Exploration lab: materials, material instances and Niagara, in a disposable lab project. Not used to build your game. |

## The ten area agents

For your own game, ten more agents each own one area of UEFN's tools. The main session (or OpenCode as coordinator) hands one step to the right one; each reads back what it changed and answers in ten lines. The kit's guard refuses a tool that belongs to another agent and says who owns it, so two agents never fight over the editor. Reads of the editor core are open to all.

| Agent | Model | Owns |
|---|---|---|
| scene-scout | DeepSeek | Reads of the scene and assets; scene capture. Never changes anything. |
| env-builder | DeepSeek | Actors, components, folders, data layers, camera, PCG, geometry, physics assets. |
| asset-builder | DeepSeek | Materials, textures, data tables, collections, meshes, imports. |
| device-builder | DeepSeek | Place devices, properties, event bindings, gameplay tags. |
| entity-builder | DeepSeek | Scene Graph entities, components, prefabs. |
| verse-dev | DeepSeek | Verse build, push, sessions, logs. |
| ui-builder | DeepSeek | Widgets, view models, widget animations. |
| fx-audio | DeepSeek | Niagara and MetaSound. |
| perf-profiler | DeepSeek | Spatial Profiler and Insights measurements. |
| cinematics | DeepSeek | Sequencer sequences, tracks, keys. |

## What reports tell you

The audit agents (`qa-regression`, `release-gate`, `codebase-auditor`) end every report with two lines: what they **verified** and what they did **not** verify. A pass is never silent about what it did not check.

## Overriding an agent for one project

Create an agent with the same name in that project's `.opencode/agents/` folder. It wins there and only there.

## Spending fewer tokens

The session that writes stays on one model (`deepseek/deepseek-chat` by default) and stays the only one that writes in the editor. The savings come from who does the reading and how big each context is, not from a bigger model.

- **Reading goes to the `explore` subagent.** Finding files, reading logs, listing a folder or the level, summarizing long documents: ask for `explore`, not for a general-purpose agent.
- **Learning runs in slices** (`/learn-map`): one fresh `learn-slicer` per slice. The old single agent, resumed again and again, re-read 136k to 425k tokens at every resume and was the largest single cost in the measured project.
- **Keep the first message of a task short and exact**, with file names, so no agent has to scan the project.

### Measuring during a real job

Before changing anything else, take measures on real work (a game jam is a good one). For each finished task, add one line to `Claude/logs/token-notes.md`: date, task ID, model and effort of the session, which sub-agents ran (type and model), and the numbers from `/usage` (and `/context` at the start of the session). Compare tasks of the same size only.

What to test afterwards, one change at a time, against those lines:
1. Tasks with an automatic check (`/verse-check`, the tests, the Fab checklist): run at low effort and repeat at high effort only if the check fails.
2. `learn-slicer` on a cheaper DeepSeek model (if available): keep it only if the proposals it queues stay as good.
4. Moving the situational parts of the two `AGENTS.md` files into references read on demand, after `/context` shows how large the fixed part really is.
A coordinator that starts writer agents is adopted only if it costs the same or less per finished task than the single writer, with the same final check.

## Sources
- The kit manual, chapter "Your team" (docs/manual/your-team.md), kit v1.124.70. Rebuilt on every kit release: do not edit this page, edit the manual.
