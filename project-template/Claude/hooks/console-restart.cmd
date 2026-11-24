@echo off
rem Restart the Agent Console server of THIS project (double-click it, or type /riavvia-server in Claude Code).
rem Starts the full Python server (it has /config, /architecture and every page route) and only falls back to the PowerShell
rem server when Python is not installed. Pages stay where they are: press Ctrl+F5.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$h='%~dp0'; $proj=(Resolve-Path (Join-Path $h '..\..')).Path; $s=@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'agent-console-server' -and $_.ProcessId -ne $PID }); foreach($p in $s){ Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }; Start-Sleep -Milliseconds 700; $py=Join-Path $h 'agent-console-server.py'; $ps1=Join-Path $h 'agent-console-server.ps1'; $exe=$null; $pre=@(); if(Get-Command py -ErrorAction SilentlyContinue){ $exe='py'; $pre=@('-3') } elseif(Get-Command python -ErrorAction SilentlyContinue){ $exe='python' }; if($exe -and (Test-Path $py)){ Start-Process $exe -ArgumentList ($pre + @('\"'+$py+'\"')) -WorkingDirectory $proj -WindowStyle Hidden; 'starting the Python server' } else { Start-Process powershell -ArgumentList ('-ExecutionPolicy Bypass -File \"' + $ps1 + '\"') -WindowStyle Hidden; 'starting the PowerShell server (Python not found)' }; Start-Sleep -Seconds 3; try { (Invoke-WebRequest -Uri 'http://127.0.0.1:8765/whoami' -TimeoutSec 3 -UseBasicParsing).Content } catch { 'not answering yet' }"
echo.
echo Console restarted. Press Ctrl+F5 on the console page.
timeout /t 5 >nul
