---
tags: [kit, manual]
created: kit-1.128.11
updated: kit-1.128.11
sources: [docs/manual/troubleshooting.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Troubleshooting

Updates, the doctor, and the problems people meet most.

## Keep the kit up to date

Every time you start `claude` in a project, the kit compares that project's files with the copy in `~/.claude/kit-template/` and updates what is old or missing. The previous version of a replaced file is saved in `Claude/logs/kit-backup/`. Your own data is never touched: `Claude/docs/`, `Claude/logs/` and your `CLAUDE.md` outside the kit blocks.

> **Note** Kits older than v1.108.3 do not update themselves: run `/kit-update --fetch` once (see [[install|Installing]]).

The copy in `~/.claude/` updates itself too: at most once every 6 hours the session start checks GitHub in the background and, if a newer release exists, downloads it without slowing the session. The project then updates at its next session start. The update downloads the release file `kit.zip`; GitHub counts those downloads, which is how the author knows roughly how many machines take each version (nothing is sent from your computer). The check logs one line in `~/.claude/kit-auto-update.log`. To switch it off, create an empty file `~/.claude/kit-auto-update.off`. Both the project hook and the global hook start the check. The very first time, run `/kit-update --fetch` (or `update-my-profile.cmd`) once, so that the new files are in place.

- `/kit-update` updates the current project now.
- `/kit-update --fetch` first downloads the latest release from GitHub into `~/.claude/kit-template/`, then updates the project.
- After an update, **open a new session** (rules, agents and hooks are read at the start) and reload the console page.
- At the first start after an update the kit tells you what changed, in numbers: for example "Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change", counted over every release since the one you had, with up to three highlights. The numbers come from the release notes (`CHANGELOG.md`); a note that starts with `[feature]`, `[fix]` or `[other]` is counted as that kind, others are sorted by their wording.

## The doctor

`/kit-doctor` checks the project's health: versions, hooks, backups, and the **five needs** of a project, each marked critical or recommended with the remedy in plain words: instructions (the project rules are in place), state (a task list and a status page not older than 14 days), verification (a playtest or audit list once something is Done), scope (every task says how we know it works) and hand-over (no command left half done, a hand-over note). It tells you in a few lines what is fine, what is wrong and what to do. `/kit-doctor --fix` repairs the common problems.

## Checking the kit itself

The official check is `python tests/run_all.py`, run from the kit repository root. It runs every test file in its own process, then the privacy, skill and token checks, and ends with a line such as `247/247 steps passed`. Use that number to say whether a change is safe. A step that passes leaves no temp files and a green run keeps only its summary; after a failure the log in `_private/test-runs/` says which temp folder was kept.

Do not use plain `pytest tests` as the whole-kit check. Several older standalone test files call `sys.exit()` while they are being imported, so pytest stops during collection with `INTERNALERROR`. Naming one test file with pytest is still fine while you work on that file; the release check is always `python tests/run_all.py`.

## The console does not move

Windows has a setting, Animation effects (Settings, Accessibility, Visual effects). When it is off, your browser tells the page to reduce motion and the console stops the things that move: the light across the top, the lift of the panels, the sheen on the bars. The breathing of the panels, the pulsing dots and the pixel wave stay. Press **Motion** in the header to see everything anyway. To turn off the cube wave on its own, run `localStorage.setItem("kit-pixel-wave","off")` in the browser console of the page.

## Restore points

`/restore-point` makes a snapshot of your Verse code and documents, shows what changed since, or undoes a change. Run it without arguments to see what changed. A restore always shows what would change before it does anything, and never deletes files.

## What the agents changed in the editor

`/editor-changes` lists what the agents wrote to the open editor, session by session (created, set, moved, deleted; reading calls are left out). `/editor-changes undo-plan` prints the steps that would undo the newest session. It never touches the editor: a creation can be undone by deleting what it created, but a changed value, a move or a rename cannot, because the old value was not recorded. For those it says "manual": use the editor's own Undo, or a restore point for the Verse code. Deleting in a real project always waits for your yes.

Only one session at a time may write to the editor. If a second Claude session tries, its write is refused with a message that names the first session; reading is never blocked. The lock goes stale after ten minutes without a write. `python Claude/hooks/editor_lock.py status` shows who holds it, `release` removes it, and `UEFN_KIT_LOCK=0` switches it off for a session.

## A read was refused

If an agent tries to read a whole document over 40 KB (a long changelog, a big manual page, a large json), the kit refuses and answers with the headings or keys and the line numbers. The agent then reads one part. This saves tokens and is not an error. To read a file whole on purpose, set `UEFN_KIT_READ_KB` to a larger number, or `UEFN_KIT_READ_GUARD=0` to switch the guard off.

## A write was refused by the path guard

Windows has no sandbox for Claude Code, so a hook (`Claude/hooks/path_guard.py`) keeps agents inside the kit and the project. It refuses, with exit 2 and a message that names the path, a Write, Edit or MultiEdit whose target is outside the allowed folders: this project and the UEFN project folder around `Content`, the kit repo, the second brain vault, and the kit-managed files in `~/.claude`. It also refuses a new folder or a copy of a project inside the UEFN projects folder, and any file in Temp or Downloads. The allowed folders live in one file, `Claude/config/path-roots.json` (tokens, no machine paths); to allow one more folder, add it to `permissions.additionalDirectories` in `.claude/settings.json`. Switch it off for a session with `UEFN_KIT_PATH_GUARD=0`.

**This is best effort for Bash.** A Bash rule sees only the text of the command. The hook checks redirects (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` and the PowerShell commands `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. It cannot see a path built from a variable, a file written by a script (`python -c`, a `.py` file) or anything a program decides to write, and a target it cannot work out from the text is let through. It is a strong net for honest mistakes, not a wall against a determined one. If the hook breaks, the call goes through (it never blocks work by failing). The kit doctor shows a line "Path guard is on". The check itself takes under 1 ms; most of the roughly 60 ms a call spends in the hook is Python starting.

## The gate says "not assessed"

`Claude/hooks/release_gate.py` ends with a line `NOT ASSESSED` and the code 2 when it could not look at a part of the project: the scan of the package never ran, there is no audit, or a playtest row has not been observed. It is not a failure and not a pass: run `/audit`, fill `PLAYTEST.md` by playing, then check again. The same word appears on the Score page for a criterion that no task measures, and in `/kit-doctor` for a check that could not run.

## Checking Verse before a build

`python Claude/hooks/verse_static.py` reads the Verse files without the editor and reports the mistakes that are certain from the text: unbalanced brackets, mixed tabs and spaces, `@editable` on a `var`, `OnBegin` without `<override>`, the same class defined in two files, and missing imports (a warning). A clean result does not mean the code compiles: only `/verse-check` (it needs the open editor) says that.

## The console shows a red status

The page cannot reach its local server. In order:

1. Open the console as `http://127.0.0.1:8765/`, not as a file from your disk.
2. Start the server by hand in a terminal opened in the project:

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

or, on any system with Python 3:

```
python3 Claude/hooks/agent-console-server.py
```

3. Reload the page. If you just updated the kit while the server was running, restart it: it does not notice file changes by itself. Opening a new session does this for you.

## The console is quiet while agents work

Nothing shows until an agent actually runs. If agents run and the page stays empty, check that the project's `.claude/settings.json` still has the kit's hooks, which `/kit-doctor` does for you. After a Claude Code update that renames its internal dispatch tool, the console goes quiet the same way until the hooks are updated by a kit update.

## The round starts with 0 participants after I changed references

A reference (device to device, widget, asset) or a list of references was set through the MCP and the game manager lost the link: its settings look fine but nobody takes part. The editor does not report an error. Open the device and look at the reference fields; restore them by hand or from a restore point (`/restore-point`). From now on the agents read a reference before and after changing it and stop if it differs (skill `mcp-tool-contracts`). If you did not ask for the change, ask the agent to list every reference it wrote (`/editor-changes`).

## Claude loses UEFN

The UEFN server listens on `http://127.0.0.1:8000/mcp` by default.

**The kit gets it back by itself (v1.124.54).** When an MCP call fails because the server is gone, the session waits up to 8 minutes for UEFN to answer again, then goes on; if Claude Code's own connection stays closed, it calls the tools through `python Claude/hooks/uefn_mcp.py call`, a new connection every time. A session that tries to end its turn waiting for you because of the MCP is sent back to work (`uefn_mcp.py wait`, then the tasks that do not need the editor). What happened is in `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` tells you at once whether the server answers.

If it stays down, go in this order:

1. **Is anything listening on port 8000?** In PowerShell: `Get-NetTCPConnection -LocalPort 8000 -State Listen`. No result means the server is off.
2. **Read the editor Output Log** for the server start-up lines. A port conflict shows up there.
3. **It listens but does not answer?** Run `npx @modelcontextprotocol/inspector` and connect to `http://127.0.0.1:8000/mcp` with the Streamable HTTP transport. If the tools are listed, the server is fine and the problem is on the Claude side: restart the session.
4. **Restart the server by hand** from the editor console: `ModelContextProtocol.StartServer`, optionally with a port, such as `ModelContextProtocol.StartServer 8000`.

## There are two files called settings.json

They are different and must never be merged by hand. `~/.claude/settings.json` is yours: Claude Code's own preferences. `<project>/.claude/settings.json` belongs to that project: the kit's hooks and permissions. Claude Code reads both and combines them. The full table is in [[install|Full installation]].

## Auto mode keeps blocking the kit's own scripts
There is an optional block for auto mode. Nothing adds it by itself: run `python tools\auto_mode_block.py apply` if you want it. It tells Claude Code's safety check which folder and scripts are yours, and that pushing and publishing stay blocked there. It shows the difference first and writes only if you type GO; your own entries are not changed. To also trust a test project, set `DREAM_KIT_LAB` to its `Content` folder before you run it. See the difference at any time with `python tools\auto_mode_block.py show`, and take the block out with `python tools\auto_mode_block.py remove`. The block trusts scripts that helpers can edit, so read it before you type GO. `/kit-doctor` also points out allow rules that are too broad, stale, or that let a push through.

## The Knowledge page of a Fab product looks old, or has no Checklist tab
The console you see was started before the last update. Run `update-my-profile.cmd`, then start the console again with `fab_lab.py console <project> --foreground`: it now replaces an older console of the same product by itself. Press Ctrl+F5 in the browser.

## The console stops by itself
The SessionEnd hook (`Claude/hooks/agent-console-shutdown.ps1`) stops the console server and the pipeline guardian only when the session that ends is the last interactive one. A headless worker (`claude -p`, or a session started by a package) stops nothing, and neither does an interactive session while another one is still open. To see what it decided, create an empty file `Claude/logs/shutdown-debug.on`, close a session, then read `Claude/logs/shutdown.log`: the lines say `worker session: nothing stopped`, `left running: N other sessions` or which process was stopped. If the pipeline is off after a restart, `Claude/plan/NIGHT-LOG-<date>.md` has a line saying no guardian was alive and `Claude/STOP` was written: turn on the pipeline switch on the Roadmap page.

## A console page does not load, or ends on an error page
Since v1.124.122 the console sends every page in small pieces, because on some Windows PCs one large piece sent to `127.0.0.1` arrived cut and the browser gave up after about 20 seconds. It also refuses to start a second server on a port that already has one, and pages always show the version in `Claude/KIT-VERSION`. A server started before the update still runs the old code: restart it with `python Claude/hooks/console_restart.py`, then press Ctrl+F5.

## The What's new page is empty

It shows the summary of the last release, shipped with the kit. After a release, run `/kit-update --fetch` and open a new session. Sections about contributors fill up only when lessons from other creators arrive.

## My map shows as "not published"

The page says why. The usual reasons: the project has no island code saved, Epic has no public data for it yet, or Epic could not be reached. See [[community|Community]].

## Something is wrong with a community lesson

Use **Submit an issue** on the What's new page. See [[community|Community]].

## The automatic pipeline stops at editor tools

A session nobody is watching (the pipeline starts `claude -p`) stops at the first editor call that needs your permission, because nobody can answer. On builds where the editor offers one gateway tool, every editor call goes through `mcp__unreal-mcp__call_tool`, reads included.

To let it through, add this to the `permissions` of a settings file (add the line to the list you already have, do not replace the file):

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- One project only: `<project>/Content/.claude/settings.local.json`
- All your projects: `~/.claude/settings.json`

If your UEFN gives every tool its own name (43.00), the rule for the whole server is `mcp__unreal-mcp`.

Instead of editing the file you can type `/permissions` in Claude Code, choose Allow, add the same rule and pick the project or your user settings.

**Risk:** with this rule, calls that change or delete things in the level run without asking. The kit guards that refuse a call still apply in projects that have the kit. Work on a map you can restore.

**Undo:** delete the line (or remove the rule in `/permissions`) and start a new session.

> **Note** With interactive Claude Code there is no such block: you are there and answer the permission request. If you do not want to add the line, do the work that uses the editor interactively.

## Still stuck?

Open an issue on the [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), or ask on the creator's [Discord](https://discord.gg/WXF9UgzvRX). Tell us your kit version (shown at the top of every console page) and what `/kit-doctor` said.

## Related articles
- [[install|Full installation]]
- [[community|Community]]

## Sources
- The kit manual, chapter "Troubleshooting" (docs/manual/troubleshooting.md), kit v1.128.11. Rebuilt on every kit release: do not edit this page, edit the manual.
