# Claude/hooks/agent-console-shutdown.ps1
#
# SessionEnd hook: on exit, stop every background service the session start launched.
# Console server and pipeline guardian are stopped for THIS project only; the Dream Router
# (shared by all projects) is stopped only when no other CLI session is running.
# Does nothing on /clear, resume or compact. Never fails loudly: always exits 0.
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

    # One process snapshot: Get-CimInstance is slow and the exit budget is short.
    $all = @(Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine })
    $here = [regex]::Escape($projectDir + '\')

    function Stop-Matching([string]$label, $list) {
        foreach ($p in @($list)) {
            if (-not $p) { continue }
            & taskkill.exe /PID $p.ProcessId /T /F 2>&1 | Out-Null
            Log "$label pid=$($p.ProcessId) taskkill=$LASTEXITCODE"
        }
    }

    # Pipeline guardian first, so it cannot start anything again.
    Stop-Matching "pipeline-guardian" ($all | Where-Object {
        $_.CommandLine -match 'pipeline_guardian\.py' -and $_.CommandLine -match 'supervise' -and $_.CommandLine.Replace('/', '\') -match $here })
    Stop-Matching "console-server" ($all | Where-Object {
        $_.CommandLine -match 'agent-console-server\.(py|ps1)' -and $_.CommandLine.Replace('/', '\') -match $here })

    # CLI sessions only: the Claude desktop app is also called claude.exe and must not be counted.
    $sessions = @($all | Where-Object {
        ($_.Name -match '^(claude|opencode)(\.exe)?$' -or ($_.Name -match '^node(\.exe)?$' -and $_.CommandLine -match 'claude-code|@anthropic-ai|opencode')) -and
        $_.ExecutablePath -notmatch 'AnthropicClaude|WindowsApps' -and
        $_.CommandLine -notmatch '--type=' })
    foreach ($s in $sessions) { Log "session pid=$($s.ProcessId) name=$($s.Name) path=$($s.ExecutablePath)" }

    if ($sessions.Count -le 1) {
        Stop-Matching "router-guardian" ($all | Where-Object { $_.CommandLine -match 'dream_router\.py' -and $_.CommandLine -match 'supervise' })
        Stop-Matching "router" ($all | Where-Object { $_.CommandLine -match 'dream_router\.py' -and $_.CommandLine -notmatch 'supervise' })
    } else {
        Log "router left running: $($sessions.Count) CLI sessions"
    }
    Log "hook finished"
} catch {
    if ($debug) { Add-Content -LiteralPath (Join-Path $logs "shutdown.log") -Value "error: $($_.Exception.Message)" }
}
exit 0