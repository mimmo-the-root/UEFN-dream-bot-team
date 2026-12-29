# Claude/hooks/agent-console-session-stop.ps1
#
# Feeds the Agent Console's "YOU" node: marks the session idle (Claude yielded back to you,
# waiting for your next message) the moment the main session's own Stop hook fires. Paired with
# agent-console-tokens.ps1, which marks the session active on every tool call — this is the one
# authoritative "went idle" signal, since Stop only fires when the main agent is genuinely done
# producing a turn, not on every tool call the way PostToolUse does.
#
# Wired in .claude/settings.json as a second command under the existing "Stop" hook (alongside
# the STATUS.md reminder echo) — no matcher; Stop doesn't use one.
#
# MUST NEVER fail loudly: every error is swallowed, script always exits 0.

$ErrorActionPreference = "Stop"
try {
    $projectDir = if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { (Get-Location).Path }
    $stdin = [Console]::In.ReadToEnd()

    $logDir = Join-Path $projectDir "Claude\logs"
    New-Item -ItemType Directory -Force -Path $logDir | Out-Null
    $sessionFile = Join-Path $logDir "agent-console-session.json"

    [ordered]@{ active = $false; ts = (Get-Date).ToUniversalTime().ToString("o") } |
        ConvertTo-Json -Compress | Set-Content -Path $sessionFile -Encoding utf8
    # T-1049: end of the turn: count the tokens of the last minute and write the waiting editor calls
    if ($stdin -match '"transcript_path"') {
        $env:KIT_TOKENS_FLUSH = "1"
        $stdin | & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "agent-console-tokens.ps1") | Out-Null
        $env:KIT_TOKENS_FLUSH = ""
    }
    $logFile = Join-Path $logDir "agent-console-mcp.jsonl"
    $key = [BitConverter]::ToString([Security.Cryptography.SHA1]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($logFile.ToLower()))).Replace("-", "").Substring(0, 16)
    $waiting = Join-Path $env:USERPROFILE ".claude\kit-buffers\$key.jsonl"
    if (Test-Path $waiting) {
        Add-Content -Path $logFile -Value @(Get-Content -LiteralPath $waiting -Encoding UTF8) -Encoding utf8
        Remove-Item -LiteralPath $waiting -Force
    }
} catch {
    # Swallow everything — see the header comment above.
}
exit 0
