# Claude/hooks/ensure-keeper.ps1 (KEEPER-1)
# Starts the model keeper loop (tools/model_keeper.py loop) when the owner has switched it on: model_keeper.enabled = true in
# Claude/config/kit-settings.json (default false; the Models page switch writes it). One hidden process per project, no pipeline.
# Does nothing when Claude/KEEPER-STOP exists. Called at every session start and when the Models page switch is turned on.
# Writes in Claude/logs/console-start.log. Always exits 0.
param([string]$ProjectDir = "", [switch]$Resolve)
try {
    if (-not $ProjectDir) { $ProjectDir = $env:CLAUDE_PROJECT_DIR }
    if (-not $ProjectDir) { exit 0 }
    $lab = Join-Path $ProjectDir "Claude"
    $log = Join-Path $lab "logs\console-start.log"
    function Log([string]$m) { if ($log) { try { Add-Content -LiteralPath $log -Value ("{0} keeper: {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m) } catch {} } }
    $settings = Join-Path $lab "config\kit-settings.json"
    if (-not (Test-Path $settings)) { exit 0 }
    $cfg = Get-Content -LiteralPath $settings -Raw | ConvertFrom-Json
    # KEEPER-4: on by default: a missing block or value means on; only an explicit false turns it off
    if ($cfg -and $cfg.model_keeper -and $cfg.model_keeper.enabled -eq $false) { exit 0 }
    if (Test-Path (Join-Path $lab "KEEPER-STOP")) { exit 0 }
    $script = if ($cfg -and $cfg.model_keeper) { [string]$cfg.model_keeper.script } else { "" }
    if (-not $script -or -not (Test-Path $script)) {
        $candidates = @(
            (Join-Path $lab "tools\model_keeper.py"),
            (Join-Path $env:USERPROFILE ".claude\kit-template\tools\model_keeper.py"),
            (Join-Path $PSScriptRoot "..\..\tools\model_keeper.py"),
            (Join-Path $PSScriptRoot "..\..\..\tools\model_keeper.py")
        )
        $script = $candidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    }
    if (-not $script -or -not (Test-Path $script)) { Log "model_keeper.py not found (run update-my-profile.cmd, or set model_keeper.script in kit-settings.json)"; exit 0 }
    if ($Resolve) { Write-Output $script; exit 0 }   # test mode: print the script that would run, start nothing
    $here = [regex]::Escape($lab)
    $running = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -match 'model_keeper\.py' -and $_.CommandLine -match '\bloop\b' -and $_.CommandLine -match $here
    })
    if ($running.Count -gt 0) { exit 0 }
    $py = Get-Command py -ErrorAction SilentlyContinue
    $args = @("`"$script`"", "loop", "--lab", "`"$lab`"")
    if ($py) { Start-Process -FilePath $py.Source -ArgumentList (@("-3") + $args) -WindowStyle Hidden }
    else { Start-Process -FilePath "python" -ArgumentList $args -WindowStyle Hidden }
    Log "keeper loop started (free models only, every interval_min minutes, no pipeline)"
} catch { }
exit 0
