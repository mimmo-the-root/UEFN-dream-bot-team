---
tags: [kit, manual]
created: kit-1.124.156
updated: kit-1.124.156
sources: [docs/manual/quick-start.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Quick start

From nothing to a first working session. Do part A once per computer and part B once per project.

This page is the short path. [[install|Full installation]] has the long version, with every optional step.

## Part A: once per computer

1. **Download the kit** from the [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (green Code button, then Download ZIP) and unzip it somewhere you will remember.
2. **Let UEFN talk to Claude.** In the UEFN installation folder (on Windows usually `C:\Program Files\Epic Games\Fortnite`), create a file named `.mcp.json` with this content, then start UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Turn the server on** in UEFN: Edit, Editor Preferences, Model Context Protocol, then switch on *Auto Start Server*.
4. **Install the agents, commands, skills and hooks.** Double-click `update-my-profile.cmd` in the kit folder.
5. **Keep a copy for automatic updates.** Copy the whole `project-template/` folder into `~/.claude/kit-template/`. From then on every new session updates the kit files of the project you are in.
6. **Register the UEFN server once** by running this in a terminal:

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Checkpoint** `claude mcp list` shows `unreal-mcp` with scope user.

## Part B: once per project

> **Shortcut** If the project has no kit yet, open a session from its `Content/` folder: the kit asks whether it is a map or a Fab product and, for a map, offers to do steps 2 to 4 for you (see *A UEFN map project* and *A Fab product project*). The steps below are the manual way.

1. In UEFN, open **Project Settings** and enable *Python Editor Scripting* and *UEFN MCP Toolsets* for this project.
2. Copy the **contents** of the kit's `project-template/` folder into the project's `Content/` folder.
3. Open a terminal **inside that `Content/` folder** and start `claude`.
4. Tell it: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* It checks the connection, asks what the project is, and sets up the rest.
5. On the first session, ask for **project-bootstrap**. With existing code it maps the project and writes a first spec and bug list. With an empty project it asks you questions instead of inventing anything.

> **Checkpoint** Open `http://127.0.0.1:8765/` in your browser. The console is running, and it shows 35 agents, all idle.

> **Tip** Open the console as that web address, not as a file from your disk, or it cannot talk to the local server.

## Your first idea

A new game starts from an idea. Tell Claude what you want to make, or ask it for ideas ("give me 5 game ideas I can finish in a few days"), then score them with `/concept-card` and ask for **project-bootstrap** to turn the best one into a plan. The steps are in [[daily-work|A working day]], section "Starting a new game: from the idea"; for the contest, see [[epic-ai-megajam|the jam chapter]].

## And then

Work as usual. Ask the coder agent for a feature, let the checks run, and ask the planner to update `STATUS.md` before you close. The next chapter, [[your-team|Your team]], says who does what.

## Related articles
- [[install|Full installation]]
- [[daily-work|A working day]]
- [[epic-ai-megajam|2026 Epic AI MegaJam]]
- [[your-team|Your team]]

## Sources
- The kit manual, chapter "Quick start" (docs/manual/quick-start.md), kit v1.124.156. Rebuilt on every kit release: do not edit this page, edit the manual.
