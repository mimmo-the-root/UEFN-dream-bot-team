# Restart the automatic feed after this update (2026-11-27)

Do these steps only after the update is merged. Each step ends with a visible result.

1. Look at what is running now. Result: the listing shows the old guardian **and its child**, plus any newer guardian, with their process numbers and command lines.
2. Stop the old pair, child first, then its parent. Result: the old pair no longer appears in a fresh listing; nothing else is touched.
3. Start exactly one guardian for this project. Result: one new guardian process appears, and its command line points at the kit tools, not at an old installed copy.
4. Confirm the watchdog really runs now. Result: the watchdog log gains a new line at the next cycle, and no line says "missing script".
5. Watch the log for six minutes. Result: the line count rises once per guardian cycle (the current setting is one cycle every five minutes), so the automatic feed is alive again.

Do not push, publish or change the version. These steps only restart a local process.

Technical:
- Step 1, read-only listing, from PowerShell in any folder:
  `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'pipeline_guardian\.py' -and $_.CommandLine -match 'supervise' } | Select-Object ProcessId, ParentProcessId, CommandLine | Format-List`
- Step 2, stop the old pair recorded in the diagnosis (child 26008, parent 32336), in this order:
  `taskkill /PID 26008 /F`
  `taskkill /PID 32336 /F`
  If a process number no longer exists, `taskkill` says so; continue with the other one. The old parent was the copy installed in the user's hooks folder; the new one must be the kit copy.
- Step 3, start one guardian with the kit command (the same command the session hook uses):
  `py -3 "C:\UEFNDreamTeamBot\tools\pipeline_guardian.py" supervise --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude"`
  Run it in a hidden window, for example from PowerShell:
  `Start-Process -FilePath py -ArgumentList @('-3','"C:\UEFNDreamTeamBot\tools\pipeline_guardian.py"','supervise','--lab','"C:\UEFN_Progetti\root_ai_lab\Content\Claude"') -WindowStyle Hidden`
  Do not start it twice: a second supervisor exits at once because one process holds the lock in `Claude/logs/pipeline-guardian.lock`.
- The guardian re-reads `Claude/config/kit-settings.json` at every cycle. The watchdog command it must run is the one already in that file:
  `python "C:\UEFNDreamTeamBot\tools\watchdog.py" --lab "C:\UEFN_Progetti\root_ai_lab\Content\Claude"`
  A configured path inside a real kit tools folder is now used as written; a missing script is reported in one line that names the configured path.
- Step 4, read the last lines (read-only):
  `Get-Content "C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\watchdog.log" -Tail 10`
  Look for a line from today and no `start_decision_unavailable` or `missing script` text.
- Step 5, count lines once a minute for six minutes:
  `1..6 | ForEach-Object { $c = (Get-Content "C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\watchdog.log").Count; "{0}: {1} lines" -f (Get-Date -Format 'HH:mm:ss'), $c; Start-Sleep 60 }`
  With `pipeline.interval_min` set to 5 the count rises about once every five minutes. Set that key to 1 in `kit-settings.json` if you want one line per minute instead.
- Proof that this fix was tested without touching the live processes: `tests/test_pipeline_guardian.py` (18 tests) and `tests/test_watchdog.py` both pass on the package branch, including two tests that were red before the fix.
