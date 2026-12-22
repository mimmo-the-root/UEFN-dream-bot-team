@echo off
rem Updates YOUR Claude profile (~/.claude) from this kit copy. Safe to run again.
rem Never overwrites what the skills learned (local\ and pack\ folders are skipped).
set SRC=%~dp0
set DST=%USERPROFILE%\.claude
echo Kit template (project files)...
robocopy "%SRC%project-template" "%DST%\kit-template" /E /NFL /NDL /NJH /NJS
echo Agents...
robocopy "%SRC%user-level-agents" "%DST%\agents" /E /NFL /NDL /NJH /NJS
echo Commands...
if exist "%SRC%user-level-commands" robocopy "%SRC%user-level-commands" "%DST%\commands" /E /NFL /NDL /NJH /NJS
:: v1.114: the Italian command names were renamed (piano, compiti, ambiente, coerenza, consegna): remove the old files so they do not linger
for %%F in (piano compiti ambiente coerenza consegna) do if exist "%DST%\commands\%%F.md" del /q "%DST%\commands\%%F.md"
echo Skills (learned data protected)...
py -3 "%SRC%tools\copy-profile-skills.py" "%SRC%user-level-skills" "%DST%" || python "%SRC%tools\copy-profile-skills.py" "%SRC%user-level-skills" "%DST%"
rem This copy has publish.ps1: it is the maintainer's. The Skills page then releases from the console (no GitHub sending, release boxes).
if exist "%SRC%publish.ps1" (
  if not exist "%DST%\skills" mkdir "%DST%\skills"
  echo {"maintainer": true}> "%DST%\skills\maintainer.json"
)
echo Official packs for technique skills...
if exist "%SRC%user-level-skills\genre\llm-npc-conversations\official" robocopy "%SRC%user-level-skills\genre\llm-npc-conversations\official" "%DST%\skills\genre\llm-npc-conversations\official" /E /NFL /NDL /NJH /NJS
if exist "%SRC%user-level-skills\genre\materials\official" robocopy "%SRC%user-level-skills\genre\materials\official" "%DST%\skills\genre\materials\official" /E /NFL /NDL /NJH /NJS
echo Epic Verse UI Kit guide (private, never published)...
if exist "%SRC%_private\epic\AGENTS.md" (
  if not exist "%DST%\skills\verse-ui-kit\references\epic" mkdir "%DST%\skills\verse-ui-kit\references\epic"
  copy /Y "%SRC%_private\epic\AGENTS.md" "%DST%\skills\verse-ui-kit\references\epic\AGENTS.md" >nul
)
echo Short base rules (v1.124.19: full texts in kit-rules, read only when needed; backup kept)...
py -3 "%SRC%tools\install-lean-profile.py" "%SRC%user-level-memory" "%DST%" || python "%SRC%tools\install-lean-profile.py" "%SRC%user-level-memory" "%DST%"
echo User-level rule 14 (old kits update themselves)...
py -3 "%SRC%tools\install-rule14.py" "%SRC%user-level-memory\section-14-kit-self-update.md" "%DST%\CLAUDE.md" || python "%SRC%tools\install-rule14.py" "%SRC%user-level-memory\section-14-kit-self-update.md" "%DST%\CLAUDE.md"
echo User-level rule 15 (second brain in a session)...
py -3 "%SRC%tools\install-rule15.py" "%SRC%user-level-memory\section-15-second-brain-session.md" "%DST%\CLAUDE.md" || python "%SRC%tools\install-rule15.py" "%SRC%user-level-memory\section-15-second-brain-session.md" "%DST%\CLAUDE.md"
echo Global update hook (old kits update themselves at session start)...
if not exist "%DST%\hooks" mkdir "%DST%\hooks"
copy /Y "%SRC%user-level-hooks\kit-sync-global.py" "%DST%\hooks\kit-sync-global.py" >nul
copy /Y "%SRC%user-level-hooks\kit_install.py" "%DST%\hooks\kit_install.py" >nul
copy /Y "%SRC%user-level-hooks\fab_pack.py" "%DST%\hooks\fab_pack.py" >nul
copy /Y "%SRC%user-level-hooks\economy_sim.py" "%DST%\hooks\economy_sim.py" >nul
copy /Y "%SRC%user-level-hooks\log_signals.py" "%DST%\hooks\log_signals.py" >nul
copy /Y "%SRC%user-level-hooks\fab_lab.py" "%DST%\hooks\fab_lab.py" >nul
copy /Y "%SRC%user-level-hooks\fab_assets.py" "%DST%\hooks\fab_assets.py" >nul
copy /Y "%SRC%user-level-hooks\fab_clean_cycle.py" "%DST%\hooks\fab_clean_cycle.py" >nul
copy /Y "%SRC%user-level-hooks\fab_checklist.py" "%DST%\hooks\fab_checklist.py" >nul
copy /Y "%SRC%user-level-hooks\map_trace.py" "%DST%\hooks\map_trace.py" >nul
rem Second brain: session brief, free checks and hot update (no restart needed)
copy /Y "%SRC%project-template\Claude\hooks\brain_brief.py" "%DST%\hooks\brain_brief.py" >nul
copy /Y "%SRC%project-template\Claude\hooks\brain_upkeep.py" "%DST%\hooks\brain_upkeep.py" >nul
copy /Y "%SRC%tools\brain_hot.py" "%DST%\hooks\brain_hot.py" >nul
echo Relay guardian (automatic project work)...
if not exist "%DST%\tools" mkdir "%DST%\tools"
copy /Y "%SRC%tools\pipeline_guardian.py" "%DST%\hooks\pipeline_guardian.py" >nul
for %%F in (kit_config.py orchestrate.py watchdog.py pm_routine.py dc_auto.py lab_permissions.py auditor.py dc_rows.py plan_json.py pm_queue.py brain_hot.py) do copy /Y "%SRC%tools\%%F" "%DST%\tools\%%F" >nul
rem v1.124.0: Dream Router (free models for Cod) and the cod.cmd launcher
copy /Y "%SRC%user-level-hooks\dream_router.py" "%DST%\hooks\dream_router.py" >nul
rem KEEPER-4: the model keeper and every module it imports, in kit-template\tools (ensure-keeper.ps1 looks there), with the data they read
if not exist "%DST%\kit-template\tools" mkdir "%DST%\kit-template\tools"
if not exist "%DST%\kit-template\data" mkdir "%DST%\kit-template\data"
for %%F in (model_keeper.py model_kinds.py model_translate.py model_health.py model_sweep.py model_catalog.py model_route.py router_select.py budget_governor.py budget_read.py plan_state.py kit_config.py mcp_battery.py mcp_manifest.py) do copy /Y "%SRC%tools\%%F" "%DST%\kit-template\tools\%%F" >nul
for %%F in (provider-catalog.json tiers.json mcp-tool-class.json) do if exist "%SRC%data\%%F" copy /Y "%SRC%data\%%F" "%DST%\kit-template\data\%%F" >nul
copy /Y "%SRC%user-level-hooks\model_history.py" "%DST%\hooks\model_history.py" >nul
copy /Y "%SRC%user-level-hooks\bandit_routing.py" "%DST%\hooks\bandit_routing.py" >nul
copy /Y "%SRC%user-level-hooks\shadow_sampling.py" "%DST%\hooks\shadow_sampling.py" >nul
copy /Y "%SRC%user-level-hooks\router_errors.py" "%DST%\hooks\router_errors.py" >nul
copy /Y "%SRC%tools\plan_state.py" "%DST%\hooks\plan_state.py" >nul
copy /Y "%SRC%user-level-hooks\dream-router.cmd" "%DST%\hooks\dream-router.cmd" >nul
copy /Y "%SRC%user-level-hooks\cod.cmd" "%DST%\hooks\cod.cmd" >nul
py -3 "%SRC%tools\install-global-hook.py" "%DST%\settings.json" "%DST%\hooks\kit-sync-global.py" || python "%SRC%tools\install-global-hook.py" "%DST%\settings.json" "%DST%\hooks\kit-sync-global.py"
rem T-815: managed auto-mode block. Shows the diff; writes only if you type GO. Remove it with: python tools\auto_mode_block.py remove
rem To trust a test project too: set DREAM_KIT_LAB=<project>\Content before running this.
echo Auto-mode block (optional, press Enter to skip)...
set PY=python
where py >nul 2>nul && set PY=py -3
%PY% "%SRC%tools\auto_mode_block.py" apply
echo.
echo Done. Now open a project session: the kit updates the project by itself and the
echo official LLM pack appears on the Skills page for your approval.
pause
