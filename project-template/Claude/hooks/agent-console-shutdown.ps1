# Claude/hooks/agent-console-shutdown.ps1
#
# SessionEnd hook: on exit, stop every background service the session start launched.
# Console server and pipeline guardian are stopped for THIS project only; the Dream Router
# (shared by all projects) is stopped only when no other CLI session is running.
# Does nothing on /clear, resume or compact, and nothing at all when the ending session is a headless WORKER
# (claude -p, or UEFN_PACKAGE_ID / COD_PACKAGE_ID / CLAUDE_PACKAGE_ID / UEFN_RUN_TOKEN set). An interactive session
# stops the console server and the guardian only when it is the last Claude Code session of this project (T-830, T-1037);
# opencode and sessions of other projects keep only the router.
# Test hooks: UEFN_SHUTDOWN_FAKE_PROCS=<json file of {ProcessId,ParentProcessId,Name,CommandLine,ExecutablePath}>,
# UEFN_SHUTDOWN_DRYRUN=1 (log "would stop" instead of taskkill), UEFN_SHUTDOWN_SELF_PID=<pid of the ending session>.
# Never fails loudly: always exits 0.
# Debug log: create Claude/logs/shutdown-debug.on, then read Claude/logs/shutdown.log.

$ErrorActionPreference = "SilentlyContinue"
try {
    $projectDir = if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { (Get-Location).Path }
    $projectDir = $projectDir.Replace('/', '\').TrimEnd('\')
    $logs = Join-Path $projectDir "Claude\logs"
    $debug = Test-Path (Join-Path $logs "shutdown-debug.on")
    function Log([string]$m) {
        if ($debug) { Add-Content -LiteralPath (Join-Path $logs "shutdown.log") -Value ("{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss.fff"), $m) }
    }

    $payload = $null
    try { $payload = [Console]::In.ReadToEnd() | ConvertFrom-Json } catch {}
    $reason = if ($payload -and $payload.reason) { [string]$payload.reason } else { "other" }
    Log "hook started, reason=$reason project=$projectDir"
    if ($reason -in @("clear", "resume", "compact")) { exit 0 }

    # (1) A worker session stops nothing.
    foreach ($v in @("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID", "UEFN_RUN_TOKEN")) {
        if ([Environment]::GetEnvironmentVariable($v)) { Log "worker session: nothing stopped ($v set)"; exit 0 }
    }

    # One process snapshot: Get-CimInstance is slow and the exit budget is short.
    if ($env:UEFN_SHUTDOWN_FAKE_PROCS) {
        $all = @((Get-Content -Raw -LiteralPath $env:UEFN_SHUTDOWN_FAKE_PROCS | ConvertFrom-Json) | ForEach-Object { $_ })
    } else {
        $all = @(Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine })
    }
    $here = [regex]::Escape($projectDir + '\')

    function Stop-Matching([string]$label, $list) {
        foreach ($p in @($list)) {
            if (-not $p) { continue }
            if ($env:UEFN_SHUTDOWN_DRYRUN) { Log "$label pid=$($p.ProcessId) would stop"; continue }
            & taskkill.exe /PID $p.ProcessId /T /F 2>&1 | Out-Null
            Log "$label pid=$($p.ProcessId) taskkill=$LASTEXITCODE"
        }
    }

    # CLI sessions only: the Claude desktop app is also called claude.exe and must not be counted.
    $sessions = @($all | Where-Object {
        ($_.Name -match '^(claude|opencode)(\.exe)?$' -or ($_.Name -match '^node(\.exe)?$' -and $_.CommandLine -match 'claude-code|@anthropic-ai|opencode')) -and
        $_.ExecutablePath -notmatch 'AnthropicClaude|WindowsApps' -and
        $_.CommandLine -notmatch '--type=' })
    foreach ($s in $sessions) { Log "session pid=$($s.ProcessId) name=$($s.Name) path=$($s.ExecutablePath)" }
    $isWorker = { param($c) $c.CommandLine -match '(^|\s)(-p|--print)(\s|$)' }

    # The ending session = nearest session ancestor of this hook (or the id given by the test hook).
    $selfPid = $null
    if ($env:UEFN_SHUTDOWN_SELF_PID) { $selfPid = [int]$env:UEFN_SHUTDOWN_SELF_PID }
    else {
        $cur = (Get-CimInstance Win32_Process -Filter "ProcessId=$PID").ParentProcessId
        for ($i = 0; $i -lt 8 -and $cur; $i++) {
            if ($sessions | Where-Object { $_.ProcessId -eq $cur }) { $selfPid = $cur; break }
            $cur = (Get-CimInstance Win32_Process -Filter "ProcessId=$cur").ParentProcessId
        }
    }
    $me = $sessions | Where-Object { $_.ProcessId -eq $selfPid } | Select-Object -First 1
    if ($me -and (& $isWorker $me)) { Log "worker session: nothing stopped (claude -p)"; exit 0 }
    # Other interactive sessions: not the ending one, not workers.
    # T-1037: a session's own helper (claude.exe "rg --ant-search-server", child of a session) is not a session.
    $ids = @($sessions | ForEach-Object { $_.ProcessId })
    $others = @($sessions | Where-Object {
        $_.ProcessId -ne $selfPid -and -not (& $isWorker $_) -and
        -not ($_.CommandLine -match '--ant-' -and $ids -contains $_.ParentProcessId) })

    # T-1037: console and guardian belong to this project, so only a Claude Code session of THIS project keeps them.
    # The session's folder is in ~/.claude/sessions/<pid>.json; a session with no readable folder counts as ours.
    $sessionsDir = Join-Path $env:USERPROFILE ".claude\sessions"
    $mine = @($others | Where-Object {
        if ($_.Name -match '^opencode' -or $_.CommandLine -match 'opencode') { return $false }
        $cwd = ""
        try { $cwd = [string](Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $sessionsDir "$($_.ProcessId).json") | ConvertFrom-Json).cwd } catch {}
        -not $cwd -or ($cwd.Replace('/', '\').TrimEnd('\') + '\') -match ('^' + $here) })

    if ($mine.Count -gt 0) {
        Log "left running: $($mine.Count) other sessions of this project (console and guardian untouched)"
        exit 0
    }

    # Last session of this project: pipeline guardian first, so it cannot start anything again.
    Stop-Matching "pipeline-guardian" ($all | Where-Object {
        $_.CommandLine -match 'pipeline_guardian\.py' -and $_.CommandLine -match 'supervise' -and $_.CommandLine.Replace('/', '\') -match $here })
    # T-1041: the model keeper loop of this project stops with it, like the guardian
    Stop-Matching "model-keeper" ($all | Where-Object {
        $_.CommandLine -match 'model_keeper\.py' -and $_.CommandLine -match '\bloop\b' -and $_.CommandLine.Replace('/', '\') -match $here })
    Stop-Matching "console-server" ($all | Where-Object {
        $_.CommandLine -match 'agent-console-server\.(py|ps1)' -and $_.CommandLine.Replace('/', '\') -match $here })

    if ($others.Count -eq 0) {
        Stop-Matching "router-guardian" ($all | Where-Object { $_.CommandLine -match 'dream_router\.py' -and $_.CommandLine -match 'supervise' })
        Stop-Matching "router" ($all | Where-Object { $_.CommandLine -match 'dream_router\.py' -and $_.CommandLine -notmatch 'supervise' })
        # T-1061: the router is gone, so its address must leave the settings (a Cod without it goes straight to Claude)
        $router = Join-Path $env:USERPROFILE ".claude\hooks\dream_router.py"
        if ($env:UEFN_SHUTDOWN_DRYRUN) { Log "router address would be released" }
        elseif (Test-Path -LiteralPath $router) { & py -3 $router release 2>&1 | Out-Null; Log "router address released: exit=$LASTEXITCODE" }
    } else {
        Log "router left running: $($others.Count) other sessions"
    }
    Log "hook finished"
} catch {
    if ($debug) { Add-Content -LiteralPath (Join-Path $logs "shutdown.log") -Value "error: $($_.Exception.Message)" }
}
exit 0