# Publish checklist for 1.124.60 (for the owner)

Read this top to bottom. Nothing here was run by the kit: no push, no tag, no version bump has been done. Every command below is copied from the real scripts in the kit folder (`publish.cmd`, `publish.ps1`, `project-template/Claude/hooks/console_restart.py`, `tools/integrate.py`, `docs/RELEASE-POLICY.md`).

Where a path starts with the user folder, it is written `***anonymized***`.

## A. Check on your PC before publishing

1. Update your profile from the kit copy. Double-click `update-my-profile.cmd` in the kit folder. It prints that your profile was updated and is safe to run again. If it prints an error, stop and send it to the planner.
2. Restart the console. In the project folder (the one that contains `Claude/`) run: `python Claude/hooks/console_restart.py`. When it is fine it prints one line with the answer of the console and exits with code 0. If it prints that the new server does not answer (exit code 1), run it once more; if it fails again, stop.
3. In the browser press Ctrl+F5 on every console page, so you see the new pages and not the old ones.
4. Open these 5 pages at `http://127.0.0.1:8765/` and check each one loads with no red error text:
   - the main console page `/`
   - Roadmap and Status: `/docs`
   - Architecture: `/flow`
   - Models (the model routing and its mode): `/models`
   - Knowledge (skills): `/skills`
   (DECISION: the request named "the 5 pages" without listing them; these are five of the console pages the 1.124.59 and 1.124.60 changes touch. Swap them if you prefer others.)
5. Do one test mode switch. On the Models page change the mode (the choices are auto, plan, free, safe, paid) to another one, check that the status line under it changes, then set it back to what it was. Fine = the page shows the new mode and then the old one again with no error. Not fine = leave the mode as it was and tell the planner.
6. Check the budget file. `Claude/relay/outbox/budget.json` is written by you by hand and holds one number, `weekly_used_pct` (0 to 100): your weekly use of the Claude plan. If it is missing or old, write the real value now. A broken or missing file is read as "no information", it never stops a publish.

## B. Commands, in order

The kit folder is the one that holds `publish.cmd`. The release branch for this version is `release/stable-1.124.60`.

1. Before the script: the version must already be raised to 1.124.60 in three places. The script checks them and stops by itself if they differ:
   - `project-template/Claude/KIT-VERSION` contains `1.124.60`
   - every `project-template/Claude/hooks/agent-console*.html` carries `1.124.60`
   - `CHANGELOG.md` has a top entry that starts with `## v1.124.60`
   In this checkout `KIT-VERSION` still says 1.124.59, so the bump is NOT done yet; it is a planner step, not part of this checklist.
2. Double-click `publish.cmd` (it runs `publish.ps1` with the execution policy bypassed for that one run and waits at the end). Do not run it from a branch that is not `release/stable-1.124.60`.
3. What `publish.ps1` does, in order, and what to do when a step stops it. Every stop prints a line that ends with "nothing was published" or names the problem:
   - Version check: stops with `KIT-VERSION is not X.Y.Z`, `<page> does not carry version ...` or `CHANGELOG.md has no '## v... entry`. Fix that file and run again.
   - Community summary, recipes, genre skills, MCP evidence, What's new page, manual, kit numbers and wiki: each prints its own output; a failure prints `<script> failed: nothing was published`. Send the message to the planner.
   - Tests (`tests/run_all.py`): `Tests failed: nothing was published` means stop. A green run goes on to `[1/4] Tests passed. Staging release paths only...`.
   - `[1/4]` then `staged N release files; personal files outside release paths were left alone`: only the release folders are staged (CHANGELOG, publish and reset scripts, tools, tests, hooks, skills, templates, docs). Your other files are left alone.
   - `[2/4] Committing...` (the commit message is the CHANGELOG title).
   - `[3/4] Pushing to GitHub ...`: it does `git pull --rebase origin main` and then `git push origin HEAD`. If nothing happens for a minute, look for a GitHub sign-in window behind it. If `Stale lock .git\index.lock` appears, close other git programs, delete that file and run again.
   - `[4/4] Tag v1.124.60 (GitHub creates the Release)...`: the tag name is `v` plus the version, so `v1.124.60`. If it says `Tag v1.124.60 already exists`, follow the exact line it prints (it names the delete commands for an old tag), or raise the version.
   - Fine at the end: `Published v1.124.60. GitHub is now building the Release (about 1 minute)` followed by the two links. Open the Actions link and wait for the green run.
4. Main fast-forward. No script in the kit does this and no document gives a command for it, so there is nothing here to copy. The only fast-forward form the kit uses is `git merge --ff-only <sha>` (in `tools/integrate.py`, which merges package branches into a release branch and never touches `main`). `publish.ps1` itself only does `git pull --rebase origin main` and `git push origin HEAD` (step 3). If you want `main` to point at the tagged release, that is a manual git step you decide on; ask the planner for the exact line for your checkout. This is a gap, written down on purpose.

## C. When something is not fine

- Any script prints `nothing was published`: nothing left your PC. Fix the named problem and run `publish.cmd` again; it is safe to repeat.
- The push worked but the tag step failed: do not run the whole script again blindly (it would try to commit and push again). Read the printed tag message first.
- The GitHub Actions run is red: the tag is already public. Tell the planner; the way back is the previous tag (rollback = go back to the previous tag, see `docs/RELEASE-POLICY.md`).

## D. What the kit does NOT do

- It never pushes, tags, bumps the version or publishes by itself. Only you do, with `publish.cmd` (rule in `docs/RELEASE-POLICY.md`).
- It does not raise the version number or write the CHANGELOG entry for you in `publish.ps1`; they must be there before you start.
- It does not fast-forward `main` (see B.4).
- It does not create the GitHub Release by hand: GitHub creates it from the tag (workflow `release.yml`).
- It does not restart the console for you after a kit update; you run `console_restart.py` (A.2).
- It does not write `budget.json` for you (A.6).
- It does not check the Windows-only problems or the owner-PC smoke for you; you look at the pages in A.
