# Claude/start-pipeline.ps1
# Starts ONLY the automatic pipeline (and the free-model router) in the background:
# no console page, no browser, no UEFN, no Claude session. Safe to run twice.
$lab = $PSScriptRoot
$project = Split-Path $lab -Parent

# The console's lookup first (PIPELINE_GUARDIAN, the project's tools\, the kit repo's tools\), then the installed kit
# copies the session-start hook (ensure-pipeline.ps1) also knows.
$dirs = @()
if ($env:PIPELINE_GUARDIAN) { $dirs += Split-Path $env:PIPELINE_GUARDIAN -Parent }
$dirs += Join-Path $project "tools"
$dirs += Join-Path (Split-Path $project -Parent) "tools"
$dirs += Join-Path $lab "tools"
$dirs += Join-Path $env:USERPROFILE ".claude\hooks"
$dirs += Join-Path $env:USERPROFILE ".claude\kit-template\tools"
$guard = $dirs | Where-Object { $_ } | ForEach-Object { Join-Path $_ "pipeline_guardian.py" } |
    Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1

function Get-Guardians {
    $here = (($lab.TrimEnd('\','/') -split '[\\/]+') | ForEach-Object { [regex]::Escape($_) }) -join '[\\/]+'
    @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -match 'pipeline_guardian\.py' -and $_.CommandLine -match 'supervise' -and $_.CommandLine -match "$here[\\/]*(`"|\s|$)" })
}

# The Lock switch of the console: a lock file marked "manual".
function Test-Locked {
    try { [bool](Get-Content -LiteralPath (Join-Path $lab "logs\pipeline-guardian.lock") -Raw -ErrorAction Stop | ConvertFrom-Json).manual }
    catch { $false }
}
$unlock = "To unlock: open the Agent Console, Roadmap page, and turn the Lock switch off."

$router = Join-Path $lab "hooks\ensure-router.ps1"
if (Test-Path -LiteralPath $router) { & $router -ProjectDir $project }

if ((Get-Guardians).Count -gt 0) {
    Write-Host "Pipeline already running."
    if (Test-Locked) { Write-Host "The pipeline is locked: once it stops, no new one starts. $unlock" }
    exit 0
}
if (Test-Locked) { Write-Host "The pipeline is locked, so it was not started. $unlock"; exit 1 }
if (-not $guard) { Write-Host "ERROR: pipeline_guardian.py not found"; exit 1 }

$stop = Join-Path $lab "STOP"
if (Test-Path -LiteralPath $stop) { Remove-Item -LiteralPath $stop -Force }

# Hidden window, NOT detached: child processes reuse the hidden console, so no black windows pop up.
$exe = "python"; $pre = @()
if (Get-Command py -ErrorAction SilentlyContinue) { $exe = "py"; $pre = @("-3") }
Start-Process -FilePath $exe -ArgumentList ($pre + @("`"$guard`"", "supervise", "--lab", "`"$lab`"")) -WorkingDirectory $lab -WindowStyle Hidden
Start-Sleep -Seconds 6

if ((Get-Guardians).Count -gt 0) { Write-Host "Pipeline started." }
else {
    Write-Host "ERROR: the pipeline did not stay up. Last log lines:"
    Get-Content -LiteralPath (Join-Path $lab "logs\pipeline-guardian.log") -Tail 5 -ErrorAction SilentlyContinue
    exit 1
}
