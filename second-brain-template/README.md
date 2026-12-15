# Second brain template (Obsidian)

Optional. This is a separate knowledge base, meant to live in its own Obsidian vault — not
inside any single UEFN project — that accumulates game mechanics and Verse device
implementations across every project set up with this kit, so a pattern that already works on
one island can be reused by copying an up-to-date snippet instead of rebuilding it from scratch.

It's a different thing from `user-level-skills/uefn-lessons/`: that one is short, one-line
Verse/UEFN/MCP tooling gotchas read by every OpenCode session automatically. This one is a
full Obsidian wiki — structured articles, cross-links, kept current per device/mechanic — that
you browse yourself in Obsidian, and that the kit's agents read and write to when configured.

## Set up the vault (once)

1. Create (or reuse) an Obsidian vault folder anywhere on your machine — it does NOT need to be
   inside any UEFN project.
2. Inside it, create exactly these three folders and nothing else yet: `raw/`, `wiki/`,
   `output/`. Create `wiki/index.md` too, titled "Wiki index" with a one-line note:
   "List of wikis in the order they were created."
3. Copy `AGENTS.md` from this folder into the vault's root.
   - **Windows gotcha, verified on a real setup**: if File Explorer has file extensions hidden
     (the default), renaming or saving this file through Explorer can silently produce
     `CLAUDE.MD.md` instead of `AGENTS.md` — Explorer hides the trailing `.md` because it's a
     "known" extension, so the double extension looks identical to the correct name in the file
     list and is easy to miss. Before moving on, verify the REAL filename from a terminal, not
     Explorer: open a terminal in the vault folder and run `dir CLAUDE*` (Windows) or `ls
     CLAUDE*` (macOS/Linux) — it must show exactly `AGENTS.md`, nothing else. If it shows
     `CLAUDE.MD.md` (or any other variant), rename it: `ren "CLAUDE.MD.md" "AGENTS.md"` on
     Windows. This same terminal-over-Explorer check is worth doing for `raw/`, `wiki/`,
     `output/` too if anything looks off later — Explorer's view can be stale or misleading in
     ways a directory listing isn't.
4. Note the vault's full absolute path — you'll need it for the kit-side setup step below (see
   the manual, chapter "Full installation"). The kit has no default vault location: you choose it
   (for example `C:\path\to\your\vault`).
5. **Optional but recommended**: install the community `obsidian-skills` OpenCode plugin
   marketplace (by kepano, an Obsidian team member) — a set of skills that teach OpenCode
   better conventions for working inside an Obsidian vault (formatting, linking, front matter,
   and similar Obsidian-specific habits), on top of whatever `second-brain-librarian` already
   does. Run once, from any terminal:
   ```
   /plugin marketplace add kepano/obsidian-skills
   /plugin install obsidian@obsidian-skills
   ```
   This is independent of this kit — it's a general-purpose Obsidian plugin, not something this
   kit ships or maintains — but it's a good pairing if you spend meaningful time in the vault
   yourself (browsing, editing, asking OpenCode questions from inside it) rather than only
   through `second-brain-librarian`'s own handoffs.

## Give it the kit's own knowledge (once, and after each kit update)

`wiki/kit/` in this folder is the kit manual written as wiki pages (built by `tool/build_kit_wiki.py`, one page per chapter, links already in vault format). Copy it into your vault's `wiki/` folder and add a line for it to `wiki/index.md`. From then on a helper can answer "how does the kit do this?" from the second brain instead of guessing. Copy it again after a kit update: the pages say which kit version they come from and must not be edited by hand.

## What runs by itself (no AI tokens)

Once the vault path is set, two hooks of the project (`Claude/hooks/brain_brief.py`) and the checks in `~/.config/opencode/skills/second-brain-query/scripts/vault_check.py` do the housekeeping:

- **At the start of every session**: prints `wiki/hot.md` (a dozen lines on what is going on), the read order and how many raw sources wait to be ingested.
- **After every page written under `wiki/`**: runs `links` and `quotes`; a broken link or a quote that is not word for word in its raw file comes back to Claude in the same turn.
- **By hand or by the librarian**: `status` (which raw files are new, changed or deleted since the last ingest, by content hash, with the pages that went stale), `done raw/<file> wiki/<page>...` (records an ingest), `hot`, and the older `names`, `links`, `stats`, `dups`.

### Daily free checks (no AI tokens)

`Claude/hooks/brain_upkeep.py` (called by `brain_brief.py` at session start) runs the daily free
checks at most once per day:

- Runs `vault_check.py links dups stats status`
- Counts the number of files in `Clippings/` that are not yet compiled
- Writes the result to `<vault>/output/upkeep/YYYY-MM-DD.md`
- Prints one line in the session context only when something needs work, e.g. `vault: 163 to compile, 4 broken links`

### Real pass (with AI tokens)

The real pass is due when the last one is more than 7 days ago OR a release just closed
(`learn_gate.py`). It runs as `/pieces` with `--mode free` (never the plan), one piece per batch
of about 10 files to compile, then audit, then `hot.md` and the indexes. State is kept in
`<vault>/output/upkeep/state.json` so an interrupted pass continues where it left off, and one
line per pass is logged in `wiki/log.md` (e.g. `upkeep | compile 10, fixed 4 links`).

The mailbox worker starts the due pass by itself when the inbox is empty: `brain_upkeep.py`
writes one command to `Claude/relay/inbox/` with `parallel: yes`. A session never runs the real
pass in the foreground.

### Optional: daily-vault-compile.ps1 (Windows Task Scheduler)

If you prefer OS-level scheduling over the session-start hook, you can register
`daily-vault-compile.ps1` (in this folder) with Windows Task Scheduler. It writes to
`<vault>/output/upkeep/scheduler.log` each run:

```
schtasks /create /tn "SecondBrainDailyCompile" /tr "powershell -ExecutionPolicy Bypass -File <your-vault>\daily-vault-compile.ps1" /sc daily /st 06:00 /rl highest
```

With the mailbox worker (point 3 above) this scheduled task is no longer needed, because the
worker starts the due pass by itself when the inbox is empty. The daily free checks still run at
session start via `brain_brief.py`.

Habits that make it work: one file, one topic, named for what it holds; hard claims carry a quote line `> "exact text" - raw/<file>`; `raw/` is never edited; run the audit now and then, because a wiki that only grows ends up contradicting itself.

## How it connects to the kit

Once you set `Second brain path` in `~/.config/opencode/AGENTS.md` (Phase 1 of the main setup guide), a
dedicated sixth agent from the kit, `second-brain-librarian`, owns this vault. `coder` and
`project-bootstrap` don't write here themselves — when they learn a reusable game mechanic or
device pattern during normal UEFN project work, they hand off to `second-brain-librarian` with a
short brief, and it updates `wiki/` following this file's conventions — see `~/.config/opencode/AGENTS.md`
rule 11 for exactly when and how.

You don't need to run this vault's own `compile` command for that handoff to happen. `compile`
is for when YOU drop raw material (PDFs, articles, notes) into `raw/` yourself — ask a Claude
Code session (inside this vault, or inside a UEFN project) to invoke `second-brain-librarian`
with the `compile` command, and it'll process `raw/` per this file's own workflow. The same
agent also answers queries against the KB and runs `audit`/`lint` when asked.

It also actively looks for connections between articles you didn't ask it to find — during
`compile`, a query, or `audit` — and keeps a running `wiki/meta/knowledge-frontiers.md` of open
questions and promising-but-unformalized patterns. For a deliberate, whole-KB synthesis pass
(new higher-order articles combining existing ones), ask it to `evolve` or `synthesize [topic]`
— it drafts proposals for your review rather than applying anything on its own. See the vault's
own `AGENTS.md`, "Emergent synthesis and evolution," for the full mechanics.

## Automate the weekly UEFN release-notes sync (optional)

`second-brain-librarian` can also keep a running record of official UEFN release notes in
`wiki/uefn-release-notes/` — one article per release, backfilling everything the first time
it runs, then adding only newly published entries on every later run (it diffs against what's
already indexed, never re-creates or duplicates an entry). See its "UEFN release-notes sync"
workflow (mode 3) in `second-brain-librarian.md` for exactly how.

To run it once by hand, ask any OpenCode session with this kit installed: *"use
second-brain-librarian to sync UEFN release notes into the second brain."* The first run does
the full backfill; every run after that only adds what's new.

To run it automatically every Thursday, use `weekly-release-notes-sync.ps1` (Windows) or
`weekly-release-notes-sync.sh` (macOS/Linux) from this folder, wired into your OS's own
scheduler — OpenCode itself has no built-in weekly scheduler, so this is standard OS
automation, the same way the kit's own post-playtest hook is just a script OpenCode's hook
system calls. Two gotchas found on a real Windows run and already fixed in the script — worth
knowing if you ever edit it: `claude -p` (non-interactive/print mode) can't prompt for
permission, so it refuses to read/write outside its working directory unless that directory is
explicitly `cd`'d into and/or passed via `--add-dir`; and a prompt with embedded double quotes
gets silently truncated right at the first one when PowerShell hands it to an external `.exe` —
keep prompts passed this way free of nested double quotes.

**Test the script by hand before scheduling it** — run it once directly and confirm it reports a
sync result with no permission errors:
```
powershell -ExecutionPolicy Bypass -File <your-vault>\weekly-release-notes-sync.ps1
```
Only wire it into Task Scheduler/cron once this works standalone.

**Windows (Task Scheduler, via `schtasks`)** — run once, from a terminal, replacing `<your-vault>`
with your vault's absolute path:
```
schtasks /create /tn "SecondBrain-UEFN-ReleaseNotes" /sc weekly /d THU /st 09:00 ^
  /tr "powershell.exe -ExecutionPolicy Bypass -File <your-vault>\weekly-release-notes-sync.ps1"
```
Verify it's registered: `schtasks /query /tn "SecondBrain-UEFN-ReleaseNotes"`. Remove it later
with `schtasks /delete /tn "SecondBrain-UEFN-ReleaseNotes" /f`.

**macOS/Linux (cron)** — `crontab -e`, then add (adjust the path to your vault):
```
0 9 * * 4 /bin/bash /path/to/your/vault/weekly-release-notes-sync.sh >> /tmp/second-brain-sync.log 2>&1
```
(`4` = Thursday in cron's day-of-week field.)

Either way, this only runs the release-notes sync — it does NOT run `compile` on your `raw/`
folder or touch anything else in the vault, and it never runs unattended UEFN project work.
