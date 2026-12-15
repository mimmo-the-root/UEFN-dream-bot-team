@echo off
rem Updates YOUR OpenCode profile (~/.config/opencode) from this kit copy.
rem Safe to run again. Learned skill folders (local\ and pack\) are never overwritten.
set SRC=%~dp0
set PY=python
where py >nul 2>nul && set PY=py -3
echo Installing the UEFN Dream Team kit into your OpenCode profile...
%PY% "%SRC%tools\install-opencode-profile.py"
if errorlevel 1 (
  echo Profile install failed. Check that Python 3 is installed and try again.
)
pause
