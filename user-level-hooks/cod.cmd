@echo off
rem Start Cod (Claude Code) in this folder in the mode chosen on the Models page of the console (v1.124.2):
rem   paid = work on your Claude plan through the router; it switches to free models on its own at the budget threshold
rem   mixed = work on free models, with the plan used only for the safety check while login and budget allow (default)
rem   free = free models only: your plan is never used
rem Force a mode with:  cod.cmd --paid | --mixed | --free   (other arguments go to claude).
set MODE=
if /i "%~1"=="--paid" (set MODE=paid& shift)
if /i "%~1"=="--mixed" (set MODE=mixed& shift)
if /i "%~1"=="--free" (set MODE=free& shift)
if not defined MODE for /f %%M in ('py -3 "%~dp0dream_router.py" mode 2^>nul') do set MODE=%%M
if not defined MODE set MODE=mixed
rem v1.124.21: the mode goes in a per-session settings file (claude --settings), which outranks the env the router wrote
rem in settings.json: so --paid / --mixed / --free really win for this session, and the Models page is not changed.
set SETF=
for /f "delims=" %%S in ('py -3 "%~dp0dream_router.py" session-settings %MODE% 2^>nul') do set "SETF=%%S"
py -3 "%~dp0dream_router.py" status >nul 2>&1 || call "%~dp0dream-router.cmd"
timeout /t 2 /nobreak >nul
if /i "%MODE%"=="free" (
  echo Cod starts on FREE models only. Your Claude plan is not used.
) else if /i "%MODE%"=="mixed" (
  echo Cod starts MIXED: work on free models through the router, your plan login is kept for the safety check.
) else (
  echo Cod starts PAID: work on your Claude plan; at the budget threshold it switches to free models in this same session.
)
rem v1.124.39: the router's values in the user settings.json outrank --settings (owner's debug log, test 062), so paid
rem mode (the plan only) skips the user settings for this one session (--setting-sources project,local): the project's hooks
rem and permissions stay.
if /i "%MODE%"=="paid" if defined SETF (
  claude --setting-sources project,local --settings "%SETF%" %1 %2 %3 %4 %5 %6 %7 %8 %9
  goto :eof
)
if defined SETF (
  claude --settings "%SETF%" %1 %2 %3 %4 %5 %6 %7 %8 %9
) else (
  claude %1 %2 %3 %4 %5 %6 %7 %8 %9
)
