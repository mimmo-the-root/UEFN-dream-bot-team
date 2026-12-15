---
tags: [kit, manual]
created: kit-1.124.70
updated: kit-1.124.70
sources: [docs/manual/quick-start.md]
type: kit
status: current
---
# Quick start

From nothing to a first working session. Do part A once per computer and part B once per project.

This page is the short path. [[install|Full installation]] has the long version, with every optional step.

## Part A: once per computer

1. **Download the kit** from the [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (green Code button, then Download ZIP) and unzip it somewhere you will remember.
2. **Let UEFN run its MCP server.** In the UEFN installation folder (on Windows usually `C:\Program Files\Epic Games\Fortnite`), create a file named `.mcp.json` with this content, then start UEFN. (This file is read by UEFN's *Auto Start Server*; OpenCode is configured separately in step 6.)

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Turn the server on** in UEFN: Edit, Editor Preferences, Model Context Protocol, then switch on *Auto Start Server*.
4. **Install the OpenCode profile.** From the kit folder run `update-my-profile.cmd` (or, on any system, `python tools/install-opencode-profile.py`). It copies the agents, commands, skills, `AGENTS.md` base rules, hooks, the kit template and the OpenCode plugins into `~/.config/opencode/` (Windows: `%USERPROFILE%\.config\opencode\`).
5. **Configure DeepSeek.** Set the environment variable `DEEPSEEK_API_KEY` (from https://platform.deepseek.com/api_keys) before starting OpenCode, or run `/connect` inside OpenCode and choose DeepSeek. The kit's agents use `deepseek/deepseek-chat`; change it in `opencode.json` or in an agent file if your account has other DeepSeek models.
6. **Register the UEFN server once** (the installer already adds it to `~/.config/opencode/opencode.json`; this command does the same by hand):

```
opencode mcp add unreal-mcp --global --url http://127.0.0.1:8000/mcp
```

> **Checkpoint** `opencode mcp list` shows `unreal-mcp` connected.

## Part B: once per project

> **Shortcut** If the project has no kit yet, open a session from its `Content/` folder: the kit asks whether it is a map or a Fab product and, for a map, offers to do steps 2 to 4 for you (see *A UEFN map project* and *A Fab product project*). The steps below are the manual way.

1. In UEFN, open **Project Settings** and enable *Python Editor Scripting* and *UEFN MCP Toolsets* for this project.
2. Copy the **contents** of the kit's `project-template/` folder into the project's `Content/` folder.
3. Open a terminal **inside that `Content/` folder** and start `opencode`.
4. Tell it: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* It checks the connection, asks what the project is, and sets up the rest.
5. On the first session, ask for **project-bootstrap**. With existing code it maps the project and writes a first spec and bug list. With an empty project it asks you questions instead of inventing anything.

> **Checkpoint** Open `http://127.0.0.1:8765/` in your browser. The console is running, and it shows 35 agents, all idle.

> **Tip** Open the console as that web address, not as a file from your disk, or it cannot talk to the local server.

## Your first idea

A new game starts from an idea. Tell OpenCode what you want to make, or ask it for ideas ("give me 5 game ideas I can finish in a few days"), then score them with `/concept-card` and ask for **project-bootstrap** to turn the best one into a plan. The steps are in [[daily-work|A working day]], section "Starting a new game: from the idea"; for the contest, see [[epic-ai-megajam|the jam chapter]].

## And then

Work as usual. Ask the coder agent for a feature, let the checks run, and ask the planner to update `STATUS.md` before you close. The next chapter, [[your-team|Your team]], says who does what.

## Related articles
- [[install|Full installation]]
- [[daily-work|A working day]]
- [[epic-ai-megajam|2026 Epic AI MegaJam]]
- [[your-team|Your team]]

## Sources
- The kit manual, chapter "Quick start" (docs/manual/quick-start.md), kit v1.124.70. Rebuilt on every kit release: do not edit this page, edit the manual.
