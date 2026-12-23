# Claude/hooks/agent-console-server.ps1
#
# Tiny local web server for the real-time "Agent Console" (Claude/hooks/agent-console.html).
# It does five things on http://127.0.0.1:<port>/ (default port 8765):
#   - "/"      serves agent-console.html as-is.
#   - "/log"   serves the current content of Claude/logs/agent-console.jsonl as a JSON array,
#              which the page polls once a second to animate agents in real time.
#   - "/tokens" serves the current content of Claude/logs/agent-console-tokens.json (or "{}" if
#              it doesn't exist yet) — the session's approximate cumulative token usage, see
#              agent-console-tokens.ps1 for how that file gets written.
#   - "/mcp"   serves the current content of Claude/logs/agent-console-mcp.jsonl as a JSON array
#              (same shape/pattern as "/log") — UEFN MCP server call start/stop events, see
#              agent-console-mcp.ps1.
#   - "/session" serves the current content of Claude/logs/agent-console-session.json (or
#              '{"active":false}' if it doesn't exist yet) — whether the main Claude Code
#              session is actively working or waiting on you, see agent-console-tokens.ps1 (sets
#              active:true) and agent-console-session-stop.ps1 (sets active:false).
#   - "/active-task" serves the current content of Claude/docs/.active-task (or "" if it doesn't
#              exist) — the ROADMAP task ID coder is currently working, per rule 13a in
#              ~/.claude/CLAUDE.md. Used only as a best-effort label on the console's miniflow
#              rail; the rail itself works fine without this file ever existing.
#   - "/stats" serves agent-console-stats.html — the "Stats" tab, real island metrics from the
#              public Fortnite Ecosystem API.
#   - "/island-metrics" / "/island-info" (added v1.71.0) proxy api.fortnite.com/ecosystem/v1 for
#              the island code in Claude/docs/.island-code, with a 5-min/1-hour server-side cache
#              (memory + a logs/*.json fallback file) so a page reload or a 429 rate-limit still
#              shows the last good data instead of an empty page.
#   - "/whoami" serves '{"project":"<absolute path to this project's folder>",
#              "started_at":"<ISO timestamp this server process actually started>"}'. The
#              "project" field is how session-start-reminder.ps1/.sh tells "this port is already
#              serving THIS project" apart from "a different/stale project's server is still
#              bound here" when a new session starts. The "started_at" field is what the console
#              page itself uses for its "Session running for" stat — v1.44 fix: that stat used to
#              be computed from the OLDEST line in agent-console.jsonl, which persists across
#              restarts by design (it's meant to keep activity history), so after using the kit
#              across several sessions it kept showing hours/days of elapsed time even seconds
#              after a fresh restart — looked exactly like "the server never actually restarted"
#              even when it had. Using this server process's own real start time fixes that
#              without touching the history file at all.
#
# --- v1.79.3 concurrency fix -------------------------------------------------------------------
# Before v1.79.3 this server handled exactly one HTTP request at a time: the main loop called
# $listener.GetContext() (blocks until a request arrives), handled that request FULLY and
# SYNCHRONOUSLY (including the "/island-metrics", "/island-info" and "/island-rankings" routes,
# which call out to the external Fortnite API with a 10s timeout), and only THEN looped back to
# accept the next connection. Claude/hooks/agent-console-docs.html fires 6-9 parallel fetch()
# calls on load; if any one of them (or a stray tab hitting the Stats page) landed on a slow/
# unreachable Fortnite API call, the entire server sat blocked on that ONE request for up to 10
# seconds, during which every other pending request from every other tab got no response at all.
# That was the actual cause of the Docs & Status console hanging on "loading..."/"connecting"
# indefinitely, intermittently. Fixed by keeping the accept loop itself synchronous (GetContext()
# is cheap — it only blocks waiting for a NEW connection, independent of how long previous
# requests take to handle) but dispatching each request's actual handling onto a small fixed-size
# RunspacePool (8 runspaces) instead of handling it inline, so the loop is free to accept and
# dispatch the next request immediately while a slow one is still in flight elsewhere. Every route
# keeps its exact prior response format/content-type/error handling — only the scheduling changed.
#
# No external dependencies (pure .NET HttpListener + System.Management.Automation.Runspaces, both
# built into Windows PowerShell 5.1 and PowerShell 7 — nothing to install). Run it from a terminal
# and leave it running while you work; Ctrl+C stops it.
#
#   powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
#
# Then open http://127.0.0.1:8765/ in your browser (any browser — this is a real local web
# server, not a file:// page, so there's nothing special to configure). To use a different port:
#
#   powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1 -Port 9000

param(
    [int]$Port = 8765
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$htmlPath = Join-Path $root "agent-console.html"
$logsDir = Join-Path (Split-Path -Parent $root) "logs"
$logFile = Join-Path $logsDir "agent-console.jsonl"
$tokensFile = Join-Path $logsDir "agent-console-tokens.json"
$mcpFile = Join-Path $logsDir "agent-console-mcp.jsonl"
$sessionFile = Join-Path $logsDir "agent-console-session.json"
$docsDir = Join-Path (Split-Path -Parent $root) "docs"
$activeTaskFile = Join-Path $docsDir ".active-task"
# Whitelist for /doc?name=<key> — see agent-console-server.py's matching $DOC_FILES comment
# (added v1.78.0, fixes the Docs & Status console showing hardcoded sample markdown for docs that
# don't reflect the real project at all).
$docFiles = @{
    "status"    = "STATUS.md"
    "roadmap"   = "ROADMAP.md"
    "bugs"      = "BUGS.md"
    "spec"      = "SPEC.md"
    "retention" = "RETENTION-NOTES.md"
    "release"   = "RELEASE-READINESS.md"
    "gamespec"  = "GAME-SPEC.md"
    "constitution" = "CONSTITUTION.md"
    "plan"      = "PLAN.md"
    "ownersteps" = "OWNER-STEPS.md"
    "audit"     = "AUDIT.md"
    "performance" = "PERFORMANCE.md"
    "demotimer" = "DEMO-TIMER.md"
    "delivery"  = "DELIVERY-GATE.md"
    "genre"     = ".genre"
    "genreprop" = "map/genre-proposal.json"
    "learnlog"  = "map/learn-log.json"
    "learnprogress" = "map/PROGRESS.md"
    "devices"   = "map/DEVICES.md"
    "mapmeta"   = "map/meta.json"
}
$projectGenreFile = Join-Path $docsDir ".genre"
$islandCodeFile = Join-Path $docsDir ".island-code"
$statsHtmlPath = Join-Path $root "agent-console-stats.html"
$docsHtmlPath = Join-Path $root "agent-console-docs.html"
$flowHtmlPath = Join-Path $root "agent-console-flow.html"
$skillsHtmlPath = Join-Path $root "agent-console-skills.html"
$newsHtmlPath = Join-Path $root "agent-console-news.html"
$scoreHtmlPath = Join-Path $root "agent-console-score.html"
$modelsHtmlPath = Join-Path $root "agent-console-models.html"
$manualDir = Join-Path $root "manual"
$musicDir = Join-Path (Split-Path $root -Parent) "music"   # v1.124.40: background music (Claude/music)
$skillsLibPath = Join-Path $root "skills_lib.py"
$metricsCacheFile = Join-Path $logsDir "fortnite-metrics-cache.json"
$infoCacheFile = Join-Path $logsDir "fortnite-island-info-cache.json"
$rankingsCacheFile = Join-Path $logsDir "fortnite-island-rankings-cache.json"
$fortniteApiBase = "https://api.fortnite.com/ecosystem/v1"
$metricsCacheTtlSec = 300   # 5 minutes
$infoCacheTtlSec = 3600     # 1 hour — island title/tags change rarely
$rankingsCacheTtlSec = 300  # 5 minutes
$projectDir = Split-Path -Parent (Split-Path -Parent $root)
$serverStartedAt = (Get-Date).ToUniversalTime().ToString("o")
$kitVersionAtStart = ""
try { $kitVersionAtStart = (Get-Content -LiteralPath (Join-Path (Split-Path -Parent $root) "KIT-VERSION") -Raw -ErrorAction Stop).Trim() } catch {}
# v1.124.70: the kit id of this console. /whoami returns it, so a sync can stop THIS console
# (the pid that answered) and never a foreign listener on the same port.
$buildId = ""
try {
    $gitHead = (& git -C $root rev-parse --short=8 HEAD 2>$null)
    if ($LASTEXITCODE -eq 0 -and $gitHead) { $buildId = $gitHead.Trim() }
} catch {}
if (-not $buildId) { $buildId = (Get-Item -LiteralPath $root).LastWriteTime.ToString("yyyyMMdd-HHmmss") }
$kitId = "kit-$(Split-Path -Leaf $projectDir)-$buildId"
$serverPid = $PID
$genreSkillsDir = Join-Path $env:USERPROFILE ".claude\skills\genre"
$tagsKnownFile = Join-Path $genreSkillsDir "fortnite-tags-known.json"

if (-not (Test-Path $htmlPath)) {
    Write-Error "agent-console.html not found next to this script (expected at $htmlPath)."
    exit 1
}

# --- Shared state for the runspace pool -----------------------------------------------------
# Runspaces do NOT share this script's scope, so every piece of state a request handler needs
# (paths, config, and the Fortnite API's in-memory caches) is bundled into one synchronized
# hashtable and passed explicitly into each dispatched handler invocation. The cache fields are
# on the SAME synchronized hashtable (not per-runspace copies) so concurrent requests still share
# one real cache, same as the old single-threaded version did with its $script: variables.
$State = [hashtable]::Synchronized(@{
    HtmlPath            = $htmlPath
    LogFile             = $logFile
    TokensFile          = $tokensFile
    McpFile             = $mcpFile
    SessionFile         = $sessionFile
    DocsDir             = $docsDir
    ActiveTaskFile      = $activeTaskFile
    DocFiles            = $docFiles
    ProjectGenreFile    = $projectGenreFile
    IslandCodeFile      = $islandCodeFile
    StatsHtmlPath       = $statsHtmlPath
    DocsHtmlPath        = $docsHtmlPath
    FlowHtmlPath        = $flowHtmlPath
    SkillsHtmlPath      = $skillsHtmlPath
    NewsHtmlPath        = $newsHtmlPath
    ScoreHtmlPath       = $scoreHtmlPath
    ModelsHtmlPath      = $modelsHtmlPath
    ManualDir           = $manualDir
    MusicDir            = $musicDir
    SkillsLibPath       = $skillsLibPath
    MetricsCacheFile    = $metricsCacheFile
    InfoCacheFile       = $infoCacheFile
    RankingsCacheFile   = $rankingsCacheFile
    FortniteApiBase     = $fortniteApiBase
    MetricsCacheTtlSec  = $metricsCacheTtlSec
    InfoCacheTtlSec     = $infoCacheTtlSec
    RankingsCacheTtlSec = $rankingsCacheTtlSec
    ProjectDir          = $projectDir
    ServerStartedAt     = $serverStartedAt
    KitVersion          = $kitVersionAtStart
    KitId               = $kitId
    ServerPid           = $serverPid
    BuildId             = $buildId
    FabLab              = $env:UEFN_FAB_LAB
    TagsKnownFile       = $tagsKnownFile
    Port                = $Port
    # Fortnite API in-memory caches (shared, mutable — same role as the old $script:* variables)
    MetricsMemCache     = $null
    MetricsMemCacheAt   = [datetime]::MinValue
    InfoMemCache        = $null
    InfoMemCacheAt      = [datetime]::MinValue
    RankingsMemCache    = $null
    RankingsMemCacheAt  = [datetime]::MinValue
})

# --- The per-request handler, run inside a pooled runspace ----------------------------------
# Everything a single request needs — including the Fortnite API proxy/cache functions — lives
# in this one script block so it can be shipped whole into a runspace with AddScript(). $Context
# is this request's unique HttpListenerContext (never touched by any other runspace), and $State
# is the shared hashtable above.
$RequestHandler = {
    param($Context, $State)

    $request = $Context.Request
    $response = $Context.Response
    $origin = $request.Headers["Origin"]
    $allowed = @("http://127.0.0.1:$($State.Port)", "http://localhost:$($State.Port)")
    if ($allowed -contains $origin) { $response.Headers.Add("Access-Control-Allow-Origin", $origin) }

    # T-844: the daily rotation moves past days to archive/<log>-<day>.gz; the counts need them back.
    function Get-LogLines {
        param([string]$Path)
        $dir = Join-Path (Split-Path -Parent $Path) "archive"
        $name = Split-Path -Leaf $Path
        if (Test-Path $dir) {
            $pattern = "^" + [regex]::Escape($name) + "-\d{4}-\d{2}-\d{2}\.gz$"
            foreach ($f in @(Get-ChildItem -Path $dir -File | Where-Object { $_.Name -match $pattern } | Sort-Object Name)) {
                $reader = $null
                try {
                    $gz = New-Object System.IO.Compression.GZipStream([System.IO.File]::OpenRead($f.FullName), [System.IO.Compression.CompressionMode]::Decompress)
                    $reader = New-Object System.IO.StreamReader($gz, [System.Text.Encoding]::UTF8)
                    while ($null -ne ($line = $reader.ReadLine())) { if ($line.Trim() -ne "") { $line } }
                } catch {
                    # a broken archive must not break the page
                } finally {
                    if ($reader) { $reader.Dispose() }
                }
            }
        }
        if (Test-Path $Path) { Get-Content -Path $Path -Encoding UTF8 | Where-Object { $_.Trim() -ne "" } }
    }

    function Get-IslandCode {
        if (Test-Path $State.IslandCodeFile) {
            $code = (Get-Content -Path $State.IslandCodeFile -Raw -Encoding UTF8).Trim()
            if ($code) { return $code }
        }
        return $null
    }

    function Update-KnownTags {
        param([string[]]$Tags, [string]$IslandCode)
        if (-not $Tags -or $Tags.Count -eq 0) { return }
        try {
            if (-not (Test-Path $State.TagsKnownFile)) { return }
            $data = Get-Content -Path $State.TagsKnownFile -Raw -Encoding UTF8 | ConvertFrom-Json
            $observed = @($data.observedOnIslands)
            $today = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd")
            $changed = $false
            foreach ($tag in $Tags) {
                $entry = $observed | Where-Object { $_.tag -eq $tag } | Select-Object -First 1
                if (-not $entry) {
                    $entry = [PSCustomObject]@{
                        tag = $tag; firstSeen = $today; lastSeen = $today
                        timesObserved = 1; islandsObservedOn = @($IslandCode)
                    }
                    $observed += $entry
                    $changed = $true
                } else {
                    if ($entry.lastSeen -ne $today) {
                        $entry.lastSeen = $today
                        $entry.timesObserved = $entry.timesObserved + 1
                        $changed = $true
                    }
                    if ($entry.islandsObservedOn -notcontains $IslandCode) {
                        $entry.islandsObservedOn = @($entry.islandsObservedOn) + $IslandCode
                        $changed = $true
                    }
                }
            }
            if ($changed) {
                $data.observedOnIslands = $observed
                ($data | ConvertTo-Json -Depth 10) | Set-Content -Path $State.TagsKnownFile -Encoding utf8
            }
        } catch {
            # best-effort — swallow any error, never break the info endpoint over this
        }
    }

    function Get-IslandMetricsJson {
        $now = [datetime]::UtcNow
        if ($State.MetricsMemCache -and ($now - $State.MetricsMemCacheAt).TotalSeconds -lt $State.MetricsCacheTtlSec) {
            return $State.MetricsMemCache
        }
        $code = Get-IslandCode
        if (-not $code) { return (@{ error = "no-island-code" } | ConvertTo-Json -Compress) }

        $toDt = [datetime]::UtcNow
        $fromDt = $toDt.AddDays(-7)
        $url = "$($State.FortniteApiBase)/islands/$code/metrics/day?from=$($fromDt.ToString('yyyy-MM-ddTHH:mm:ssZ'))&to=$($toDt.ToString('yyyy-MM-ddTHH:mm:ssZ'))"

        try {
            $payload = Invoke-RestMethod -Uri $url -Method Get -TimeoutSec 10
            $body = @{ payload = $payload; cachedAt = $now.ToString("o"); rateLimited = $false } | ConvertTo-Json -Depth 10 -Compress
            $State.MetricsMemCache = $body
            $State.MetricsMemCacheAt = $now
            Set-Content -Path $State.MetricsCacheFile -Value $body -Encoding utf8
            return $body
        } catch {
            $statusCode = $null
            if ($_.Exception.Response) { $statusCode = [int]$_.Exception.Response.StatusCode }
            if ($statusCode -eq 429 -and (Test-Path $State.MetricsCacheFile)) {
                $stale = Get-Content -Path $State.MetricsCacheFile -Raw -Encoding UTF8
                $obj = $stale | ConvertFrom-Json
                $obj.rateLimited = $true
                $body = $obj | ConvertTo-Json -Depth 10 -Compress
                $State.MetricsMemCache = $body
                $State.MetricsMemCacheAt = $now  # don't hammer the API again until TTL passes
                return $body
            }
            if (Test-Path $State.MetricsCacheFile) {
                return (Get-Content -Path $State.MetricsCacheFile -Raw -Encoding UTF8)
            }
            $msg = if ($statusCode) { ("Fortnite API error $statusCode" + $(if ($statusCode -in 401,403,404) { " - Epic has no public data for this island yet (not published?). The kit works without it: the genre is taken from the code." } else { "" })) } else { "could not reach the Fortnite API" }
            return (@{ error = $msg } | ConvertTo-Json -Compress)
        }
    }

    function Get-IslandInfoJson {
        $now = [datetime]::UtcNow
        if ($State.InfoMemCache -and ($now - $State.InfoMemCacheAt).TotalSeconds -lt $State.InfoCacheTtlSec) {
            return $State.InfoMemCache
        }
        $code = Get-IslandCode
        if (-not $code) { return (@{ error = "no-island-code" } | ConvertTo-Json -Compress) }

        try {
            $payload = Invoke-RestMethod -Uri "$($State.FortniteApiBase)/islands/$code" -Method Get -TimeoutSec 10
            $body = $payload | ConvertTo-Json -Depth 10 -Compress
            $State.InfoMemCache = $body
            $State.InfoMemCacheAt = $now
            Set-Content -Path $State.InfoCacheFile -Value $body -Encoding utf8
            if ($payload.tags) { Update-KnownTags -Tags @($payload.tags) -IslandCode $code }
            return $body
        } catch {
            if (Test-Path $State.InfoCacheFile) {
                return (Get-Content -Path $State.InfoCacheFile -Raw -Encoding UTF8)
            }
            return (@{ error = "could not reach the Fortnite API" } | ConvertTo-Json -Compress)
        }
    }

    function Get-IslandRankingsJson {
        $now = [datetime]::UtcNow
        if ($State.RankingsMemCache -and ($now - $State.RankingsMemCacheAt).TotalSeconds -lt $State.RankingsCacheTtlSec) {
            return $State.RankingsMemCache
        }
        $code = Get-IslandCode
        if (-not $code) { return (@{ error = "no-island-code" } | ConvertTo-Json -Compress) }

        $toDt = [datetime]::UtcNow
        $fromDt = $toDt.AddDays(-7)
        $url = "$($State.FortniteApiBase)/islands/$code/rankings?from=$($fromDt.ToString('yyyy-MM-ddTHH:mm:ssZ'))&to=$($toDt.ToString('yyyy-MM-ddTHH:mm:ssZ'))"

        try {
            $payload = Invoke-RestMethod -Uri $url -Method Get -TimeoutSec 10
            $body = @{ payload = $payload; cachedAt = $now.ToString("o"); rateLimited = $false } | ConvertTo-Json -Depth 10 -Compress
            $State.RankingsMemCache = $body
            $State.RankingsMemCacheAt = $now
            Set-Content -Path $State.RankingsCacheFile -Value $body -Encoding utf8
            return $body
        } catch {
            $statusCode = $null
            if ($_.Exception.Response) { $statusCode = [int]$_.Exception.Response.StatusCode }
            if ($statusCode -eq 429 -and (Test-Path $State.RankingsCacheFile)) {
                $stale = Get-Content -Path $State.RankingsCacheFile -Raw -Encoding UTF8
                $obj = $stale | ConvertFrom-Json
                $obj.rateLimited = $true
                $body = $obj | ConvertTo-Json -Depth 10 -Compress
                $State.RankingsMemCache = $body
                $State.RankingsMemCacheAt = $now
                return $body
            }
            if (Test-Path $State.RankingsCacheFile) {
                return (Get-Content -Path $State.RankingsCacheFile -Raw -Encoding UTF8)
            }
            $msg = if ($statusCode) { ("Fortnite API error $statusCode" + $(if ($statusCode -in 401,403,404) { " - Epic has no public data for this island yet (not published?). The kit works without it: the genre is taken from the code." } else { "" })) } else { "could not reach the Fortnite API" }
            return (@{ error = $msg } | ConvertTo-Json -Compress)
        }
    }

    # T-864: static page text from i18n/<lang>/console.<page>.json. Same rules and patterns as agent-console-server.py:
    # English, no catalog or nothing to replace gives the file's own bytes; a data-i18n element with children stays English.
    function Read-Page([string]$Path) {
        $bytes = [System.IO.File]::ReadAllBytes($Path)
        try {
            $claude = Join-Path $State.ProjectDir "Claude"
            $globalFile = if ($env:KIT_GLOBAL_SETTINGS) { $env:KIT_GLOBAL_SETTINGS } else { Join-Path $env:USERPROFILE ".dream-bot-team\kit-settings.json" }
            $lang = "en"
            foreach ($f in @($globalFile, (Join-Path $claude "config\kit-settings.json"))) {
                try { $l = ([System.IO.File]::ReadAllText($f) | ConvertFrom-Json).console.language; if ($l -ceq "it" -or $l -ceq "en" -or $l -ceq "es-419") { $lang = $l } } catch { }
            }
            if ($lang -eq "en") { return ,$bytes }
            $page = [System.IO.Path]::GetFileNameWithoutExtension($Path) -replace '^(agent-console-|console-)', ''
            $hooks = Split-Path -Parent $Path
            $dirs = @(Join-Path (Split-Path -Parent $hooks) "i18n")
            $template = Split-Path -Parent (Split-Path -Parent $hooks)
            if ((Split-Path -Leaf $template) -eq "project-template") { $dirs += Join-Path (Split-Path -Parent $template) "i18n" }
            $catalog = $null
            foreach ($d in $dirs) {
                $file = Join-Path $d "$lang\console.$page.json"
                if (Test-Path -LiteralPath $file) { $catalog = [System.IO.File]::ReadAllText($file, [System.Text.Encoding]::UTF8) | ConvertFrom-Json; break }
            }
            if (-not $catalog) { return ,$bytes }
            $utf8 = New-Object System.Text.UTF8Encoding($false, $true)
            $html = $utf8.GetString($bytes)
            $tokenRe = [regex]::new('<!--.*?-->|<(script|style)\b(?:[^>"'']|"[^"]*"|''[^'']*'')*>.*?</\1\s*>|<([A-Za-z][\w:-]*)((?:[^>"'']|"[^"]*"|''[^'']*'')*)>', 'IgnoreCase, Singleline')
            $attrRe = [regex]'([^\s"''=<>/]+)(?:\s*=\s*(?:"([^"]*)"|''([^'']*)''|([^\s"''=<>`]+)))?'
            $void = @("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr")
            function Get-Value($Found, [string]$Name) {
                $a = $Found[$Name]
                if (-not $a) { return $null }
                $key = $a.Groups[2].Value + $a.Groups[3].Value + $a.Groups[4].Value
                $p = $catalog.PSObject.Properties[$key]
                if (-not $p -or $p.Name -cne $key -or $p.Value -isnot [string]) { return $null }
                return $p.Value.Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;").Replace('"', "&quot;").Replace("'", "&#x27;")
            }
            $edits = New-Object System.Collections.Generic.List[object]
            # T-763: a <script type="application/json" data-i18n-json> block: each value the catalog has is replaced (same as the .py server)
            $jsonPairRe = [regex]'"([^"\\]+)"(\s*:\s*)"((?:[^"\\]|\\.)*)"'
            $jsonEval = [System.Text.RegularExpressions.MatchEvaluator]{
                param($p)
                $pp = $catalog.PSObject.Properties[$p.Groups[1].Value]
                if (-not $pp -or $pp.Value -isnot [string]) { return $p.Value }
                $enc = $pp.Value.Replace('\', '\\').Replace('"', '\"').Replace('<', '\u003c').Replace("`n", '\n').Replace("`r", '\r').Replace("`t", '\t')
                return '"' + $p.Groups[1].Value + '"' + $p.Groups[2].Value + '"' + $enc + '"'
            }
            foreach ($m in $tokenRe.Matches($html)) {
                if ($m.Groups[1].Value -ieq "script") {
                    $headEnd = $html.IndexOf(">", $m.Index) + 1
                    if ($headEnd -gt $m.Index -and $html.Substring($m.Index, $headEnd - $m.Index).Contains("data-i18n-json")) {
                        $close = $html.LastIndexOf("</script", $m.Index + $m.Length - 1)
                        if ($close -ge $headEnd) {
                            $inner = $html.Substring($headEnd, $close - $headEnd)
                            $newInner = $jsonPairRe.Replace($inner, $jsonEval)
                            if ($newInner -cne $inner) { $edits.Add(@($headEnd, ($close - $headEnd), $newInner)) }
                        }
                    }
                    continue
                }
                $tag = $m.Groups[2].Value; $attrs = $m.Groups[3].Value
                if (-not $tag -or -not $attrs.Contains("data-i18n")) { continue }
                $found = @{}
                foreach ($a in $attrRe.Matches($attrs)) { $found[$a.Groups[1].Value] = $a }
                foreach ($name in @("title", "placeholder")) {
                    $v = Get-Value $found "data-i18n-$name"
                    if ($null -ne $v -and $found[$name]) {
                        $edits.Add(@(($m.Groups[3].Index + $found[$name].Index), $found[$name].Length, "$name=`"$v`""))
                    }
                }
                $v = Get-Value $found "data-i18n"
                if ($null -eq $v -or $void -contains $tag -or $attrs.EndsWith("/")) { continue }
                $from = $m.Index + $m.Length
                $to = $html.IndexOf("<", $from)
                if ($to -lt 0 -or -not ([regex]::new("\G</$([regex]::Escape($tag))[\s>]", 'IgnoreCase')).Match($html, $to).Success) { continue }
                $text = $html.Substring($from, $to - $from)
                $lead = $text.Substring(0, $text.Length - $text.TrimStart().Length)
                $tail = if ($text.Trim()) { $text.Substring($text.TrimEnd().Length) } else { "" }
                $edits.Add(@($from, $text.Length, "$lead$v$tail"))
            }
            if ($edits.Count -eq 0) { return ,$bytes }
            foreach ($e in @($edits | Sort-Object { $_[0] } -Descending)) { $html = $html.Remove($e[0], $e[1]).Insert($e[0], $e[2]) }
            return ,$utf8.GetBytes($html)
        } catch {
            return ,$bytes   # a broken catalog never breaks a page
        }
    }

    try {
        if ($request.Url.AbsolutePath -eq "/log") {
            $lines = @(Get-LogLines $State.LogFile)
            $json = "[" + ($lines -join ",") + "]"
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/tokens") {
            $json = "{}"
            if (Test-Path $State.TokensFile) {
                $content = (Get-Content -Path $State.TokensFile -Raw -Encoding UTF8).Trim()
                if ($content) { $json = $content }
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/mcp") {
            $lines = @(Get-LogLines $State.McpFile)
            $json = "[" + ($lines -join ",") + "]"
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/session") {
            $json = '{"active":false}'
            if (Test-Path $State.SessionFile) {
                $content = (Get-Content -Path $State.SessionFile -Raw -Encoding UTF8).Trim()
                if ($content) { $json = $content }
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/active-task") {
            $text = ""
            if (Test-Path $State.ActiveTaskFile) {
                $text = (Get-Content -Path $State.ActiveTaskFile -Raw -Encoding UTF8).Trim()
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($text)
            $response.ContentType = "text/plain; charset=utf-8"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/doc") {
            $key = $request.QueryString["name"]
            $filename = if ($key) { $State.DocFiles[$key] } else { $null }
            if (-not $filename) {
                $json = (@{ error = "unknown doc key" } | ConvertTo-Json -Compress)
            } else {
                $docPath = Join-Path $State.DocsDir $filename
                $exists = Test-Path $docPath
                $content = ""
                # v1.79.4 fix: use .NET File.ReadAllText directly instead of Get-Content -Raw.
                # Get-Content can, under some PS host/pipeline edge cases, still bind as a line
                # array even with -Raw specified, which ConvertTo-Json then serializes as a JSON
                # array instead of a single string -- the client's .replace()/.trim() calls then
                # fail with "not a function" on real, large, real-world docs. ReadAllText always
                # returns exactly one string, unambiguously, and is faster on large files too.
                if ($exists) { $content = [System.IO.File]::ReadAllText($docPath, [System.Text.Encoding]::UTF8) }
                $json = (@{ name = $filename; exists = [bool]$exists; content = $content } | ConvertTo-Json -Compress)
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/project-genre") {
            $text = ""
            if (Test-Path $State.ProjectGenreFile) {
                $text = (Get-Content -Path $State.ProjectGenreFile -Raw -Encoding UTF8).Trim()
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($text)
            $response.ContentType = "text/plain; charset=utf-8"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/kit-status") {
            $tplDir = if ($env:UEFN_KIT_TEMPLATE) { $env:UEFN_KIT_TEMPLATE } else { Join-Path $env:USERPROFILE ".claude\kit-template" }
            $pv = ""; $tv = ""
            try { $pv = (Get-Content -Raw (Join-Path $State.ProjectDir "Claude\KIT-VERSION")).Trim() } catch {}
            try { $tv = (Get-Content -Raw (Join-Path $tplDir "Claude\KIT-VERSION")).Trim() } catch {}
            $out = $false
            try { if ($tv) { $out = ([version]$tv) -gt $(if ($pv) { [version]$pv } else { [version]"0.0" }) } } catch {}
            $json = (@{ project = $pv; template = $tv; outdated = $out } | ConvertTo-Json -Compress)
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/whoami") {
            $json = (@{ project = $State.ProjectDir; started_at = $State.ServerStartedAt; kit_version = $State.KitVersion; build_id = $State.BuildId; kit_id = $State.KitId; pid = $State.ServerPid; fab = [bool]$State.FabLab; caps = @("quit", "fab_product") } | ConvertTo-Json -Compress)
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/island-metrics") {
            $json = Get-IslandMetricsJson
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/island-info") {
            $json = Get-IslandInfoJson
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/island-rankings") {
            $json = Get-IslandRankingsJson
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/stats" -or $request.Url.AbsolutePath -eq "/agent-console-stats.html") {
            if (-not (Test-Path $State.StatsHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.StatsHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/docs" -or $request.Url.AbsolutePath -eq "/agent-console-docs.html") {
            if (-not (Test-Path $State.DocsHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.DocsHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/to-delete" -or $request.Url.AbsolutePath -eq "/to-delete-act" -or $request.Url.AbsolutePath -eq "/kit-numbers" -or $request.Url.AbsolutePath -eq "/skills-data" -or $request.Url.AbsolutePath -eq "/skills-act" -or $request.Url.AbsolutePath -eq "/skills-check" -or $request.Url.AbsolutePath -eq "/learning-data" -or $request.Url.AbsolutePath -eq "/genre-confirm" -or $request.Url.AbsolutePath -eq "/gate-tick" -or $request.Url.AbsolutePath -eq "/fix-request" -or $request.Url.AbsolutePath -eq "/map-learn" -or $request.Url.AbsolutePath -eq "/community-state" -or $request.Url.AbsolutePath -eq "/community-act" -or $request.Url.AbsolutePath -eq "/community-summary" -or $request.Url.AbsolutePath -eq "/agent-costs" -or $request.Url.AbsolutePath -eq "/uefn-mcp-map" -or $request.Url.AbsolutePath -eq "/score-data") {
            $sk = { param($Lib, $CliArgs)
                foreach ($cand in @(@("py","-3"), @("python"), @("python3"))) {
                    $exe = Get-Command $cand[0] -ErrorAction SilentlyContinue
                    if (-not $exe) { continue }
                    try {
                        $pre = @(); if ($cand.Count -gt 1) { $pre = @($cand[1]) }
                        $o = & $exe.Source @pre $Lib @CliArgs 2>&1 | Out-String
                        if ($o -and $o.TrimStart().StartsWith("{")) { return $o }
                    } catch { }
                }
                return '{"ok": false, "error": "Python 3 not found - install Python to use the Knowledge page"}'
            }
            $json = $null; $code = 200
            $path = $request.Url.AbsolutePath
            if ($path -eq "/skills-data") {
                $json = & $sk $State.SkillsLibPath @("summary")
            } elseif ($path -eq "/agent-costs") {
                $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "agent_cost.py") @($State.ProjectDir, "--budget", "2")
            } elseif ($path -eq "/score-data") {
                $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "score.py") @($State.ProjectDir, "--json")
            } elseif ($path -eq "/uefn-mcp-map") {
                $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "mcp_map.py") @("--summary")
            } elseif ($path -eq "/to-delete") {
                $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "to_delete.py") @("list", $State.ProjectDir)
            } elseif ($path -eq "/learning-data") {
                $json = & $sk $State.SkillsLibPath @("learning", "--project", $State.ProjectDir)
            } elseif ($path -eq "/community-state") {
                $json = & $sk $State.SkillsLibPath @("community", "state", "--project", $State.ProjectDir)
            } elseif ($path -eq "/kit-numbers") {
                $ksFile = Join-Path (Split-Path (Split-Path $State.SkillsLibPath -Parent) -Parent) "community\kit-stats.json"
                $o = [ordered]@{ agents = $null; skills = $null; lessons = $null; recipes = $null; mcp_tools = $null; version = $null; brain = $null }
                try { if (Test-Path $ksFile) { $k = [System.IO.File]::ReadAllText($ksFile, [System.Text.Encoding]::UTF8) | ConvertFrom-Json; $o.agents = $k.agents; $o.skills = $k.skills; $o.lessons = $k.lessons; $o.recipes = $k.recipes_earlier_uefn; $o.mcp_tools = $k.mcp_tools; $o.version = $k.version } } catch { }
                try { $sm = (& $sk $State.SkillsLibPath @("summary")) | ConvertFrom-Json; if ([int]$sm.totals.patterns -gt 0) { $o.lessons = [int]$sm.totals.patterns } } catch { }
                try { $o.brain = (& $sk $State.SkillsLibPath @("brain")) | ConvertFrom-Json } catch { }
                $json = $o | ConvertTo-Json -Compress
            } elseif ($path -eq "/community-summary") {
                $sumFile = Join-Path (Split-Path (Split-Path $State.SkillsLibPath -Parent) -Parent) "community\community-summary.json"
                if (Test-Path $sumFile) { $json = [System.IO.File]::ReadAllText($sumFile, [System.Text.Encoding]::UTF8) } else { $json = "{}" }
            } else {
                $origin = $request.Headers["Origin"]
                $own = "http://" + $request.Url.Authority
                if ($request.HttpMethod -ne "POST" -or $request.Headers["X-Skills-Action"] -ne "1" -or ($origin -and $origin -ne $own)) {
                    $code = 403; $json = '{"ok": false, "error": "forbidden"}'
                } else {
                    try {
                        $reader = New-Object System.IO.StreamReader($request.InputStream, [System.Text.Encoding]::UTF8)
                        $body = $reader.ReadToEnd()
                        if ($body.Length -gt 65536) { throw "body too large" }
                        $d = $body | ConvertFrom-Json
                        $g = [string]$d.genre
                        if ($path -eq "/to-delete-act") {
                            $ta = [string]$d.action
                            if ($ta -eq "open") { $a = @("open", $State.ProjectDir) }
                            elseif ($ta -eq "clean") { $a = @("clean", $State.ProjectDir, [string]$d.name) }
                            else { throw "unknown action" }
                            $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "to_delete.py") $a
                        } elseif ($path -eq "/skills-check") {
                            $a = @("check"); if ($g) { $a += $g }
                        } elseif ($path -eq "/gate-tick") {
                            $onoff = "off"; if ($d.on) { $onoff = "on" }
                            $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "release_gate.py") @("tick", $State.ProjectDir, [string]$d.line, $onoff, [string]$d.h, [string]$d.file)
                        } elseif ($path -eq "/fix-request") {
                            $ids = @($d.ids | ForEach-Object { [string]$_ })
                            $dry = @(); if ($d.dry) { $dry = @("--dry") }
                            if ($d.state) { $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "fix_request.py") @($State.ProjectDir, "--status") }
                            else {
                                $json = & $sk (Join-Path (Split-Path $State.SkillsLibPath -Parent) "fix_request.py") (@($State.ProjectDir) + $dry + $ids)
                            }
                        } elseif ($path -eq "/map-learn") {
                            $a = @("map-learn", "--project", $State.ProjectDir)
                        } elseif ($path -eq "/genre-confirm") {
                            $a = @("confirm-genre", $g, "--variant", [string]$d.variant, "--project", $State.ProjectDir)
                        } elseif ($path -eq "/community-act") {
                            $ca = [string]$d.action
                            if ($ca -eq "on" -or $ca -eq "off") { $a = @("community", $ca) }
                            elseif ($ca -eq "export") { $a = @("contribute", $g, [string]$d.id) }
                            elseif ($ca -eq "shared") { $a = @("mark-shared", $g, [string]$d.id) }
                            else { throw "unknown action" }
                        } else {
                            $a = @("act", $g, [string]$d.proposal, [string]$d.action)
                            if ($d.statement) { $a += @("--statement", [string]$d.statement) }
                            foreach ($x in @($d.exclude)) { if ($x) { $a += @("--exclude", [string]$x) } }
                        }
                        if ($path -ne "/to-delete-act" -and $path -ne "/gate-tick" -and $path -ne "/fix-request") { $json = & $sk $State.SkillsLibPath $a }
                    } catch { $code = 400; $json = '{"ok": false, "error": "bad request"}' }
                }
            }
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.StatusCode = $code
            $response.ContentType = "application/json; charset=utf-8"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath -eq "/music") {
            # v1.124.40: the audio files of Claude/music, alphabetical (the play order)
            $ext = @{ ".mp3" = "audio/mpeg"; ".m4a" = "audio/mp4"; ".mp4" = "video/mp4"; ".ogg" = "audio/ogg"; ".wav" = "audio/wav" }
            $tracks = @()
            if (Test-Path $State.MusicDir) {
                Get-ChildItem -LiteralPath $State.MusicDir -File | Where-Object { $ext.ContainsKey($_.Extension.ToLower()) } | Sort-Object Name | ForEach-Object {
                    $tracks += @{ name = $_.Name; url = "/music/" + [System.Uri]::EscapeDataString($_.Name) }
                }
            }
            $json = @{ tracks = @($tracks) } | ConvertTo-Json -Depth 4 -Compress
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $response.ContentType = "application/json; charset=utf-8"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        } elseif ($request.Url.AbsolutePath.StartsWith("/music/")) {
            # the file name must be one of the listed files: the request string never builds the path; Range lets the browser resume
            $ext = @{ ".mp3" = "audio/mpeg"; ".m4a" = "audio/mp4"; ".mp4" = "video/mp4"; ".ogg" = "audio/ogg"; ".wav" = "audio/wav" }
            $want = [System.Uri]::UnescapeDataString($request.Url.AbsolutePath.Substring(7))
            $file = $null
            if (Test-Path $State.MusicDir) {
                $file = Get-ChildItem -LiteralPath $State.MusicDir -File | Where-Object { $_.Name -ceq $want -and $ext.ContainsKey($_.Extension.ToLower()) } | Select-Object -First 1
            }
            if (-not $file) {
                $response.StatusCode = 404
            } else {
                $size = $file.Length; $start = 0; $end = $size - 1; $partial = $false
                $rg = $request.Headers["Range"]
                if ($rg -and $rg -match '^bytes=(\d*)-(\d*)$' -and ($Matches[1] -or $Matches[2])) {
                    $partial = $true
                    if ($Matches[1]) { $start = [int64]$Matches[1]; if ($Matches[2]) { $end = [int64]$Matches[2] } } else { $start = [Math]::Max(0, $size - [int64]$Matches[2]) }
                    if ($end -gt $size - 1) { $end = $size - 1 }
                }
                if ($start -gt $end) {
                    $response.StatusCode = 416
                } else {
                    $len = $end - $start + 1
                    $response.ContentType = $ext[$file.Extension.ToLower()]
                    $response.Headers.Add("Accept-Ranges", "bytes")
                    if ($partial) { $response.StatusCode = 206; $response.Headers.Add("Content-Range", "bytes $start-$end/$size") }
                    $response.ContentLength64 = $len
                    $fs = [System.IO.File]::OpenRead($file.FullName)
                    try {
                        [void]$fs.Seek($start, [System.IO.SeekOrigin]::Begin)
                        $buf = New-Object byte[] 65536; $left = $len
                        while ($left -gt 0) { $n = $fs.Read($buf, 0, [int][Math]::Min($buf.Length, $left)); if ($n -le 0) { break }; $response.OutputStream.Write($buf, 0, $n); $left -= $n }
                    } catch {} finally { $fs.Close() }
                }
            }
        } elseif ($request.Url.AbsolutePath -eq "/manual") {
            # the manual (v1.100): its pages use relative links, so the folder URL needs the trailing slash
            $response.StatusCode = 302
            $response.Headers.Add("Location", "/manual/")
        } elseif ($request.Url.AbsolutePath.StartsWith("/manual/")) {
            # only plain chapter names (a-z, 0-9, dash) with .html, .css or .png, read from the manual folder: no path can climb out of it
            $mp = $request.Url.AbsolutePath
            if ($mp -eq "/manual/") { $mp = "/manual/index.html" }
            if ($mp -cmatch '^/manual/([a-z0-9-]+\.(html|css|png))$' -and (Test-Path (Join-Path $State.ManualDir $Matches[1]))) {
                $bytes = [System.IO.File]::ReadAllBytes((Join-Path $State.ManualDir $Matches[1]))
                $response.ContentType = $(if ($Matches[2] -eq "css") { "text/css; charset=utf-8" } elseif ($Matches[2] -eq "png") { "image/png" } else { "text/html; charset=utf-8" })
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            } else {
                $response.StatusCode = 404
            }
        } elseif ($request.Url.AbsolutePath -eq "/news" -or $request.Url.AbsolutePath -eq "/agent-console-news.html") {
            if (-not (Test-Path $State.NewsHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.NewsHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/score" -or $request.Url.AbsolutePath -eq "/agent-console-score.html") {
            if (-not (Test-Path $State.ScoreHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.ScoreHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/models" -or $request.Url.AbsolutePath -eq "/agent-console-models.html") {
            try { & (Join-Path (Split-Path $State.ModelsHtmlPath -Parent) "ensure-router.ps1") } catch { }
            if (-not (Test-Path $State.ModelsHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.ModelsHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/skills" -or $request.Url.AbsolutePath -eq "/agent-console-skills.html") {
            if (-not (Test-Path $State.SkillsHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.SkillsHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } elseif ($request.Url.AbsolutePath -eq "/flow" -or $request.Url.AbsolutePath -eq "/agent-console-flow.html") {
            if (-not (Test-Path $State.FlowHtmlPath)) {
                $response.StatusCode = 404
            } else {
                $bytes = Read-Page $State.FlowHtmlPath
                $response.ContentType = "text/html; charset=utf-8"
                $response.ContentLength64 = $bytes.Length
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } else {
            $bytes = Read-Page $State.HtmlPath
            $response.ContentType = "text/html; charset=utf-8"
            $response.ContentLength64 = $bytes.Length
            $response.OutputStream.Write($bytes, 0, $bytes.Length)
        }
    } catch {
        $response.StatusCode = 500
    } finally {
        $response.OutputStream.Close()
    }
}

# --- Runspace pool: bounds concurrency to a small fixed number of workers -------------------
$MaxConcurrency = 8
$initialSessionState = [System.Management.Automation.Runspaces.InitialSessionState]::CreateDefault()
$runspacePool = [System.Management.Automation.Runspaces.RunspaceFactory]::CreateRunspacePool(1, $MaxConcurrency, $initialSessionState, $Host)
$runspacePool.Open()

# In-flight dispatches, so we can reap finished ones (Dispose them, EndInvoke to surface any
# terminating error from the handler itself) instead of leaking a PowerShell instance per request
# for the life of the process.
$inFlight = New-Object System.Collections.Generic.List[object]

function Complete-FinishedDispatches {
    param([bool]$WaitForAll = $false)
    for ($i = $inFlight.Count - 1; $i -ge 0; $i--) {
        $item = $inFlight[$i]
        if ($WaitForAll -or $item.AsyncResult.IsCompleted) {
            try {
                $item.PS.EndInvoke($item.AsyncResult) | Out-Null
            } catch {
                # A handler-level exception already resulted in a 500 inside its own try/catch;
                # this just prevents a stray exception from EndInvoke itself going unobserved.
            }
            $item.PS.Dispose()
            $inFlight.RemoveAt($i)
        }
    }
}

# v1.124.7: the Dream Router (free models) runs with the console; ensure-router.ps1 starts or replaces it
try { & (Join-Path $root "ensure-router.ps1") -ProjectDir (Split-Path (Split-Path $root -Parent) -Parent) } catch { }
$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://127.0.0.1:$Port/")
try {
    $listener.Start()
} catch {
    Write-Error "Could not start the server on port $Port (already in use? try -Port 9000). $_"
    exit 1
}

Write-Host "Agent Console running at http://127.0.0.1:$Port/  (Ctrl+C to stop)"

try {
    while ($listener.IsListening) {
        # GetContext() only blocks waiting for a NEW connection to arrive — it does not wait for
        # any previously-accepted request to finish being handled, since handling now happens on
        # a pooled runspace, not inline here. This is what lets multiple in-flight requests
        # (including one stuck for up to 10s on a slow Fortnite API call) coexist without one
        # blocking the others.
        $context = $listener.GetContext()

        # Each request gets its own PowerShell instance bound to the shared pool; the pool caps
        # how many run at once (MaxConcurrency), so this never spawns unbounded threads even
        # under a burst of requests. $context is unique per request, so no two dispatches ever
        # touch the same HttpListenerContext/response.
        $ps = [System.Management.Automation.PowerShell]::Create()
        $ps.RunspacePool = $runspacePool
        [void]$ps.AddScript($RequestHandler).AddArgument($context).AddArgument($State)
        $asyncResult = $ps.BeginInvoke()
        $inFlight.Add([PSCustomObject]@{ PS = $ps; AsyncResult = $asyncResult })

        # Reap anything that's already finished so $inFlight (and its PowerShell instances) don't
        # grow unbounded over a long-running dev session.
        Complete-FinishedDispatches
    }
} finally {
    $listener.Stop()
    $listener.Close()
    # Let any still-running requests finish (they already have real client sockets open), then
    # dispose every PowerShell instance and close the pool so nothing is leaked on shutdown.
    Complete-FinishedDispatches -WaitForAll $true
    $runspacePool.Close()
    $runspacePool.Dispose()
}
