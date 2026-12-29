# Claude/hooks/session-start-reminder.ps1
#
# Fires once when a new Claude Code session starts on this project (wired in
# .claude/settings.json as a SessionStart hook, matcher "startup" — so it fires when you launch
# `claude` fresh, not every time you /clear or /compact mid-session).
#
# v1.40: no longer ASKS whether to start the console — it deterministically ensures the console
# server is running and correctly scoped to THIS project before Claude's very first reply, so
# there's no round-trip needed and nothing to remember to say yes to. This also fixes a real bug:
# port 8765 is the same for every project, so switching to a different UEFN project while a
# previous project's server was still bound left you looking at the WRONG project's stale data
# (it looked "already running" from the outside, so the old ask-only logic never touched it).
#
# How the fix works: every server instance now exposes "/whoami", reporting which project
# folder it's actually serving (see agent-console-server.ps1/.py). On session start:
#   1. If nothing answers /whoami on 8765 correctly for THIS project's folder, whatever is
#      currently bound to the port (this project's own stale process from a crashed session, or
#      a different project's server, or nothing at all) is treated as needing a fresh start.
#   2. Before starting a new one, kill whatever's listening on 8765 — but ONLY if it looks like
#      one of our own server processes (powershell/pwsh/python), never an unrelated program that
#      happens to be using that port.
#   3. Start a fresh server bound to THIS project's own agent-console-server.ps1, in the
#      background (detached, so it keeps running after this hook returns).
#   4. If the existing server already answered /whoami with THIS project's own folder, it's
#      already correctly running — left untouched, no restart needed just because a session
#      started.
#
# There's also a backup: `CLAUDE.md`'s own "Rules for this project's agents" section carries the
# same deterministic-start instruction in plain prose, since CLAUDE.md is always loaded reliably
# — this hook is the faster/earlier path when it works, CLAUDE.md is the guaranteed fallback
# either way.
#
# Only fires if this project actually has the optional Agent Console installed
# (Claude/hooks/agent-console.html) — silent no-op otherwise, so this is safe even on a project
# set up with an older version of the kit that predates the console. Everything here is
# best-effort: any failure along the way is swallowed (the console is optional, this must never
# block a session from starting), and Claude still gets a context note either way.
#
# v1.43: also opens the console in the owner's default browser automatically, every session —
# an explicit owner preference (previously it only mentioned the URL and left opening it up to
# you). Fires once per fresh `claude` launch, same as everything else in this hook (the "startup"
# matcher, not every /clear or /compact) — best-effort, wrapped the same way as the rest of this
# script, never blocks the session if it fails.

param([switch]$Worker)
# T-1039: the hook only checks and answers; the slow console work runs in a hidden copy of this script (-Worker).

$ErrorActionPreference = "SilentlyContinue"
$projectDir = if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { (Get-Location).Path }
# v1.124.39: a one-shot run (claude -p: a piece, a test) does only its prompt. No console, no /relay, no learning notes:
# they made a `claude -p` test answer about the mailbox instead of calling the tool it was asked to call.
if ($env:UEFN_KIT_HEADLESS -eq "1" -or ("$env:CLAUDE_CODE_ENTRYPOINT" -like "sdk*")) {
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-router.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-brain.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-pipeline.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-keeper.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    @{ hookSpecificOutput = @{ hookEventName = "SessionStart"; additionalContext = "One-shot run: do only what the prompt asks. Do not start /relay, the console or any learning." } } | ConvertTo-Json -Depth 5 -Compress
    exit 0
}
$consolePath = Join-Path $projectDir "Claude\hooks\agent-console.html"
$serverScript = Join-Path $projectDir "Claude\hooks\agent-console-server.ps1"
$port = 8765

# v1.70.4: wrong-launch-folder detector. This kit's scaffold lives inside the project's Content/
# folder (see SETUP-INSTRUCTIONS.md), so ${CLAUDE_PROJECT_DIR} must point INSIDE Content/, not at
# the UEFN project's outer root. Launching `claude` from the wrong folder makes every hook in
# settings.json point at a Claude/hooks/ that doesn't exist there — they fail silently (no error
# surfaced), so the console never starts, agent-console.jsonl never gets written, and nothing
# looks obviously broken until you notice the console is stale. If that's what happened, this
# still fires (SessionStart always runs) even though the real Claude/hooks/ isn't where expected —
# it looks one level down at Content/Claude/hooks/ specifically to catch this exact mistake and
# say so up front, instead of failing quietly like everything else would.
if (-not (Test-Path $consolePath)) {
    $nestedConsolePath = Join-Path $projectDir "Content\Claude\hooks\agent-console.html"
    if (Test-Path $nestedConsolePath) {
        $warnContext = @"
WARNING - wrong launch folder for this project. This kit's scaffold (Claude/hooks/, Claude/docs/,
etc.) lives inside Content/, but this session was started from $projectDir, one level above it.
Every hook in .claude/settings.json uses the CLAUDE_PROJECT_DIR environment variable to build the
path to Claude/hooks/..., which does not exist at this level - so hooks are failing silently, the
Agent Console will not start, and
Claude/logs/agent-console.jsonl will not receive new events, with no visible error. Tell the owner
plainly, in your very first reply, to close this session and relaunch claude from inside the
Content folder (see Claude/SETUP-INSTRUCTIONS.md) - dont just proceed as if nothing's wrong.
"@
        $warnOutput = [ordered]@{
            hookSpecificOutput = [ordered]@{
                hookEventName     = "SessionStart"
                additionalContext = $warnContext
            }
        } | ConvertTo-Json -Depth 5 -Compress
        Write-Output $warnOutput
    }
}

if (Test-Path $consolePath) {
  if (-not $Worker) {
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$PSCommandPath`"", "-Worker") -WindowStyle Hidden } catch {}
  } else {
    # T-1039 worker begin
    $thisProject = $projectDir
    try { $thisProject = (Resolve-Path $projectDir).Path } catch {}
    $thisProject = $thisProject.TrimEnd('\', '/')

    # Every decision is written to Claude\logs\console-start.log, so a console that does not restart can be diagnosed.
    $startLog = Join-Path $projectDir "Claude\logs\console-start.log"
    function Write-StartLog([string]$msg) {
        try {
            $dir = Split-Path $startLog -Parent
            if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
            Add-Content -LiteralPath $startLog -Value ("{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg)
        } catch {}
    }

    # v1.124.15: the Dream Router (free models) is started first and WITHOUT waiting (a hidden process), so the 10-second
    # limit of this hook can never stop it: a Cod session in free mode needs it before its first request.
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-router.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-brain.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-pipeline.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}
    try { Start-Process powershell -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $PSScriptRoot 'ensure-keeper.ps1')`"", "-ProjectDir", "`"$projectDir`"") -WindowStyle Hidden } catch {}

    # v1.124.15: kit-sync runs at the same time as this hook. Wait (max 6 s, the hook has 10) only while the project kit is
    # OLDER than the reference copy, so the console does not restart with old files. A newer or equal project never waits
    # (in 1.124.4-1.124.14 a 25-second wait got this hook stopped: no console restart, no router).
    try {
        $refVer = Join-Path $env:USERPROFILE ".claude\kit-template\Claude\KIT-VERSION"
        $projVer = Join-Path $projectDir "Claude\KIT-VERSION"
        if (Test-Path $refVer) {
            $want = (Get-Content -LiteralPath $refVer -Raw).Trim()
            $deadline = (Get-Date).AddSeconds(6)
            while ((Get-Date) -lt $deadline) {
                $have = ""; try { $have = (Get-Content -LiteralPath $projVer -Raw).Trim() } catch {}
                $older = $false
                try { $older = ([version]$have) -lt ([version]$want) } catch { $older = $false }
                if (-not $older) { break }
                Start-Sleep -Milliseconds 400
            }
        }
    } catch {}

    $alreadyCorrect = $false
    $who = $null
    try {
        $resp = Invoke-WebRequest -Uri "http://127.0.0.1:$port/whoami" -TimeoutSec 2 -UseBasicParsing
        $who = $resp.Content | ConvertFrom-Json
        $servedProject = ([string]$who.project).TrimEnd('\', '/')
        # A server started before a kit update runs OLD code (the pages would call endpoints it does not have):
        # it only counts as correct when it was started from the same kit version that is on disk now.
        $kitNow = ""
        try { $kitNow = (Get-Content -LiteralPath (Join-Path $projectDir "Claude\KIT-VERSION") -Raw -ErrorAction Stop).Trim() } catch {}
        $kitServer = ""
        try { $kitServer = ([string]$who.kit_version).Trim() } catch {}
        if ($servedProject -eq $thisProject -and ($kitNow -eq "" -or $kitServer -eq $kitNow)) {
            $alreadyCorrect = $true
        }
        Write-StartLog ("whoami: project=[{0}] kit=[{1}] | this project=[{2}] kit on disk=[{3}] | server ok={4}" -f $servedProject, $kitServer, $thisProject, $kitNow, $alreadyCorrect)
    } catch {
        Write-StartLog "whoami: no answer on port $port"
        # Nothing answered /whoami — either nothing's listening on 8765, or something is but it
        # isn't one of our servers (or is a stale/hung one). Either way, fall through to restart.
    }

    if (-not $alreadyCorrect) {
        try {
            # The console server is a PowerShell HttpListener: Windows lists PID 4 (System) as the owner of the port, so the owner
            # of the port cannot be used to find it. Find the server by its command line instead (the .ps1 or the .py of any project).
            $servers = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match 'agent-console-server' -and $_.CommandLine -match ([regex]::Escape($projectDir.TrimEnd('\', '/')) + '(?=[\\/"''\s]|$)') -and $_.ProcessId -ne $PID })   # T-725/T-806: only THIS project's console, never another project's (the folder must end at a separator, a quote, a space or the end: a sibling folder that starts with the same name does not match)
            # T-849 begin: a console launched with a relative path has no folder in its command line. Its own /whoami says project and pid.
            # T-1036: the console that answers is replaced also when it belongs to another project (kit id, pid and command line).
            if ($who -and $who.kit_id -and "$($who.pid)" -match '^\d+$' -and @($servers | ForEach-Object { $_.ProcessId }) -notcontains [int]$who.pid) {
                $own = Get-CimInstance Win32_Process -Filter ("ProcessId={0}" -f [int]$who.pid) -ErrorAction SilentlyContinue
                if ($own -and $own.CommandLine -match 'agent-console-server') { $servers += $own }
            }
            # T-849 end
            foreach ($srv in $servers) {
                Stop-Process -Id $srv.ProcessId -Force -ErrorAction SilentlyContinue
                if (Get-Process -Id $srv.ProcessId -ErrorAction SilentlyContinue) { & taskkill.exe /F /PID $srv.ProcessId 2>&1 | Out-Null }
                Write-StartLog ("stopped old server: pid={0} process={1}" -f $srv.ProcessId, $srv.Name)
            }
            if ($servers.Count -gt 0) { Start-Sleep -Milliseconds 600 }
            if ($servers.Count -eq 0) { Write-StartLog "no console server process found by command line" }
            # anything else still holding the port (older kits ran it differently): the previous port-owner rule
            $lines = netstat -ano | Select-String ":$port\s" | Select-String "LISTENING"
            foreach ($line in $lines) {
                $procId = ($line -split '\s+')[-1]
                if ($procId -match '^\d+$' -and $procId -ne "4" -and $procId -ne "0") {
                    $procName = (Get-Process -Id $procId -ErrorAction SilentlyContinue).ProcessName
                    # T-725: a process that only holds the port is never stopped (it may be foreign); the kit stops only the console it started, found above by its command line
                    Write-StartLog ("port $port is held by pid={0} process={1}: NOT stopped (not started by this kit)" -f $procId, $procName)
                }
            }
        } catch { Write-StartLog ("error while stopping the old server: " + $_.Exception.Message) }

        try {
            # 2026-11-24: the full Python server comes first (it alone has /config, /architecture and every page route);
            # the PowerShell server is only the fallback when Python or the .py is missing.
            $serverPy = Join-Path $projectDir "Claude\hooks\agent-console-server.py"
            $pyExe = $null; $pyPre = @()
            if (Get-Command py -ErrorAction SilentlyContinue) { $pyExe = "py"; $pyPre = @("-3") } elseif (Get-Command python -ErrorAction SilentlyContinue) { $pyExe = "python" }
            if ($pyExe -and (Test-Path $serverPy)) {
                Start-Process $pyExe -ArgumentList ($pyPre + @("`"$serverPy`"")) -WorkingDirectory $projectDir -WindowStyle Hidden
                Write-StartLog "starting the Python console server"
            } else {
                Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$serverScript`"" -WindowStyle Hidden
                Write-StartLog "starting the PowerShell console server (Python not found)"
            }
        } catch {}
        Start-Sleep -Milliseconds 1500  # give the fresh server a moment to bind before opening it
        try {
            $w2 = (Invoke-WebRequest -Uri "http://127.0.0.1:$port/whoami" -TimeoutSec 2 -UseBasicParsing).Content | ConvertFrom-Json
            Write-StartLog ("started new server: kit=[{0}] project=[{1}]" -f $w2.kit_version, $w2.project)
        } catch { Write-StartLog "started new server: not answering yet (500 ms)" }
    }

    # The browser tab is opened only when this start (re)started the server. A server that was already correct
    # (another session of this project, or a quick relaunch) already has its tab: opening another one every time
    # piled up console pages.
    if (-not $alreadyCorrect) {
        try {
            Start-Process "http://127.0.0.1:$port/"
        } catch {}
    }
    # T-1039 worker end
    exit 0
  }

    $context = @"
This project's real-time Agent Console is being started (or, if it was
serving a different project on this same port, restarted) automatically for THIS project, and
opens in the owner's default browser when it had to be (re)started - no action needed from you and don't ask permission. Just
mention in your first reply that it's live at http://127.0.0.1:$port/ in case the owner closed
the tab or wants to reopen it. Only touch the console server yourself (stop/restart it) if the
owner reports a specific problem with it.
"@

    # v1.121.6: the mailbox worker (/relay) starts by itself: Fix buttons and planner commands wait in inbox/ until a session polls it.
    try {
        $rl = Join-Path $projectDir "Claude\relay"
        if ((Test-Path (Join-Path $rl "inbox")) -and -not (Test-Path (Join-Path $rl "STOP")) -and -not (Test-Path (Join-Path $rl "NO-AUTOSTART"))) {
            $hb = Join-Path $rl "outbox\HEARTBEAT.md"
            if (-not (Test-Path $hb) -or ((Get-Date) - (Get-Item $hb).LastWriteTime).TotalMinutes -gt 6) {
                $context += @"


The mailbox worker is not running for this project (no fresh Claude/relay/outbox/HEARTBEAT.md, no Claude/relay/STOP). The console's Fix buttons and the planner drop commands into Claude/relay/inbox/ and nothing happens until a session polls it. In your first reply, start it yourself with /relay (no permission needed) and say so in one line. If the owner wants this session to stay a plain chat, they say so; to switch the automatic start off for the project they create the file Claude/relay/NO-AUTOSTART.
"@
            }
        }
    } catch {}

    $output = [ordered]@{
        hookSpecificOutput = [ordered]@{
            hookEventName     = "SessionStart"
            additionalContext = $context
        }
    } | ConvertTo-Json -Depth 5 -Compress

    Write-Output $output
}
