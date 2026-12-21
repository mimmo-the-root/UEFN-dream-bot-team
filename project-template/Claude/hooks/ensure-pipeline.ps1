# Claude/hooks/ensure-pipeline.ps1 (v1.0.0)
# (T-711) Never starts the guardian at session start: with no guardian alive it writes Claude/STOP (born stopped) and the console Start runs it.
# The guardian (tools/pipeline_guardian.py supervise) runs the relay
# pipeline every pipeline.interval_min minutes, restarts a cycle that fails and replaces an older version after an
# update. Hidden window, never starts twice for the same project, respects STOP and pipeline.enabled false.
# Writes in Claude/logs/console-start.log and always exits 0. No Windows scheduler.
# SessionStart: this runs at every session start; the guardian it starts reclaims orphaned packages (dead owner pid)
# once at its start (reclaim_orphans, logged in Claude/logs/relay-reclaim.log). A live pid is never touched.
param([string]$ProjectDir = "")
try {
    if (-not $ProjectDir) { $ProjectDir = $env:CLAUDE_PROJECT_DIR }
    if (-not $ProjectDir) { exit 0 }
    $lab = Join-Path $ProjectDir "Claude"
    $log = Join-Path $lab "logs\console-start.log"
    function Log([string]$m) { if ($log) { try { Add-Content -LiteralPath $log -Value ("{0} pipeline: {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m) } catch {} } }
    $settings = Join-Path $lab "config\kit-settings.json"
    if (Test-Path $settings) {
        $cfg = Get-Content -LiteralPath $settings -Raw | ConvertFrom-Json
        if ($cfg -and $cfg.pipeline -and $cfg.pipeline.enabled -eq $false) { exit 0 }
    }
    if (Test-Path (Join-Path $lab "STOP")) { exit 0 }
    $guard = $env:PIPELINE_GUARDIAN
    if (-not $guard -or -not (Test-Path $guard)) {
        $candidates = @(
            (Join-Path $ProjectDir "Claude\tools\pipeline_guardian.py"),
            (Join-Path $env:USERPROFILE ".claude\hooks\pipeline_guardian.py"),
            (Join-Path $env:USERPROFILE ".claude\kit-template\tools\pipeline_guardian.py"),
            (Join-Path $PSScriptRoot "..\..\tools\pipeline_guardian.py"),
            (Join-Path $PSScriptRoot "..\..\..\tools\pipeline_guardian.py")
        )
        $guard = $candidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    }
    if (-not $guard -or -not (Test-Path $guard)) { Log "guardian not installed (pipeline_guardian.py not found)"; exit 0 }
    # C:/x/Content and C:\x\Content are the same folder: match the path with either slash, any case, no trailing slash.
    $here = (($ProjectDir.TrimEnd('\','/') -split '[\\/]+') | ForEach-Object { [regex]::Escape($_) }) -join '[\\/]+'
    $guardians = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -match 'pipeline_guardian\.py' -and $_.CommandLine -match 'supervise' -and $_.CommandLine -match $here
    })
    Log ("guardian check: {0} running" -f $guardians.Count)
    if ($guardians.Count -gt 0) { exit 0 }
    # T-711: nobody of this project is running the pipeline, so a restart must NOT bring it back by itself. Write Claude/STOP and
    # leave the guardian off: the console shows Stopped and Start (which removes STOP) runs it for this session. Claude/relay/STOP
    # is a different file and is never touched here, so /relay keeps working. A guardian that is alive is left alone (above).
    try { New-Item -ItemType File -Path (Join-Path $lab "STOP") -Force | Out-Null; Log "no guardian alive: pipeline left stopped (Claude/STOP written); Start on the console runs it" } catch { Log "could not write Claude/STOP" }
    try { $nd = Join-Path $lab "plan"; New-Item -ItemType Directory -Force -Path $nd | Out-Null; Add-Content -LiteralPath (Join-Path $nd ("NIGHT-LOG-{0}.md" -f (Get-Date -Format "yyyy-MM-dd"))) -Value ("{0} | session-start | pipeline-stopped | ok | no guardian alive at session start: Claude/STOP written, pipeline is OFF until Start on the console (T-830)" -f (Get-Date -Format "HH:mm")) } catch { }
} catch { }
exit 0
