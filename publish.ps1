# Publishes the kit: checks, commit, push, tag. The GitHub Release is created by GitHub itself (workflow release.yml, title and notes from CHANGELOG.md).
# Run from this folder on your PC with git signed in to GitHub.
# Before: raise project-template\Claude\KIT-VERSION, the 5 agent-console*.html versions, and add a "## vX.Y.Z - title" entry at the top of CHANGELOG.md.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
# Log of EVERY run: the same text as on screen goes to _private\publish.log, overwritten at each run (a failed run leaves its reason in the file too).
$logFile = Join-Path $PSScriptRoot "_private\publish.log"
New-Item -ItemType Directory -Force -Path (Split-Path $logFile) | Out-Null
try { Stop-Transcript | Out-Null } catch { }
Start-Transcript -Path $logFile -Force | Out-Null
trap { Write-Host ("PUBLISH STOPPED: " + $_.Exception.Message); try { Stop-Transcript | Out-Null } catch { }; break }
$hasPy = [bool](Get-Command py -ErrorAction SilentlyContinue)

# 1. version consistency
$ver = (Get-Content "project-template\Claude\KIT-VERSION" -Raw).Trim()
if ($ver -notmatch '^\d+\.\d+\.\d+$') { throw "KIT-VERSION is not X.Y.Z: $ver" }
foreach ($f in Get-ChildItem "project-template\Claude\hooks\agent-console*.html") {
  if (-not (Select-String -Path $f.FullName -Pattern ([regex]::Escape($ver)) -Quiet)) { throw "$($f.Name) does not carry version $ver" }
}
$log = Get-Content "CHANGELOG.md" -Raw -Encoding UTF8
$m = [regex]::Match($log, '(?m)^## (v' + [regex]::Escape($ver) + '\b[^\r\n]*)\r?\n(.*?)(?=^## |\z)', 'Singleline')
if (-not $m.Success) { throw "CHANGELOG.md has no '## v$ver ...' entry" }
$title = $m.Groups[1].Value.Trim()
$notes = $m.Groups[2].Value.Trim()
$notesFile = Join-Path $env:TEMP "kit-release-notes.md"
Set-Content -Path $notesFile -Value $notes -Encoding UTF8

# 1b. What's new page data: the summary of community lessons for this release (shipped with the kit, the page works offline)
if ($hasPy) { py -3 tools/community_summary.py } else { python tools/community_summary.py }
if ($LASTEXITCODE -ne 0) { throw "community_summary.py failed: nothing was published" }

# 1b2. recipes you approved on the Skills page ("Share in the kit") join the official recipes of the kit (privacy checked; a refused one stops the release)
if ($hasPy) { py -3 tools/collect_recipes.py } else { python tools/collect_recipes.py }
if ($LASTEXITCODE -ne 0) { throw "collect_recipes.py refused a recipe (see above): nothing was published" }

# 1b3. the lessons you approved join the kit as community packs, and a NEW skill that has something to ship goes in whole (genre/<skill>/community/*.json): users get them as ONE proposal per skill
# in "To approve" and nothing changes until they approve. Privacy checked per file (a file with findings is skipped and reported). Needs the repo, not the profile, to change.
if ($hasPy) { py -3 tools/promote-genre-skills.py --apply --all --auto } else { python tools/promote-genre-skills.py --apply --all --auto }
if ($LASTEXITCODE -ne 0) { throw "promote-genre-skills.py failed: nothing was published" }

# 1b4. the UEFN MCP recipes your own work proved (any project of this computer) become "proven" in the kit's recipes.json (status only, never arguments or names)
if ($hasPy) { py -3 tools/collect_mcp_evidence.py } else { python tools/collect_mcp_evidence.py }
if ($LASTEXITCODE -ne 0) { throw "collect_mcp_evidence.py failed: nothing was published" }

# 1c. the HTML manual: rebuild it from docs/manual so the shipped copy (and GitHub Pages) is never stale
if ($hasPy) { py -3 tools/build_whats_new.py } else { python tools/build_whats_new.py }
if ($LASTEXITCODE -ne 0) { throw "build_whats_new.py failed: nothing was published" }
if ($hasPy) { py -3 tools/build_manual.py } else { python tools/build_manual.py }
if ($LASTEXITCODE -ne 0) { throw "build_manual.py failed: nothing was published" }
# 1d. kit numbers and wiki: collecting recipes and promoting skills above changes the counts, so rebuild them before the tests compare
if ($hasPy) { py -3 tools/build_kit_stats.py } else { python tools/build_kit_stats.py }
if ($LASTEXITCODE -ne 0) { throw "build_kit_stats.py failed: nothing was published" }
if ($hasPy) { py -3 tools/build_kit_wiki.py } else { python tools/build_kit_wiki.py }
if ($LASTEXITCODE -ne 0) { throw "build_kit_wiki.py failed: nothing was published" }

# 1e. translations (T-773): WARN when an English source changed after its translation. A warning only: it prints and the release goes on
if ($hasPy) { py -3 tools/i18n_fresh.py } else { python tools/i18n_fresh.py }

# 2. tests (tests, privacy scan, skill validator, token budget)
# the test output goes through the PowerShell pipeline so the log keeps EVERY line (which test failed, and why), not only the last ones
$prevEap = $ErrorActionPreference; $ErrorActionPreference = "Continue"
if ($hasPy) { py -3 tests/run_all.py 2>&1 | ForEach-Object { "$_" } } else { python tests/run_all.py 2>&1 | ForEach-Object { "$_" } }
$testExit = $LASTEXITCODE
$ErrorActionPreference = $prevEap
if ($testExit -ne 0) { throw "Tests failed (see the FAIL lines above): nothing was published" }

# 3. commit + push (every git step is checked: a failed commit must stop the script BEFORE the tag)
function Run-Git { & git.exe -c core.pager=cat @args; if ($LASTEXITCODE -ne 0) { throw "git $($args -join ' ') failed (exit $LASTEXITCODE)" } }
$tag = "v$ver"
if (Test-Path ".git\index.lock") { throw "Stale lock .git\index.lock: close other git programs, delete that file and run again" }
if (git tag --list $tag) {
  $tagCommit = (git rev-parse "$tag^{commit}").Trim()
  throw "Tag $tag already exists (on $($tagCommit.Substring(0,7))). If it points to an old commit: git tag -d $tag ; git push origin :refs/tags/$tag ; then run again. Otherwise raise the version."
}
# the new recipes are going out with this release: the console counts from here
if ($hasPy) { py -3 tools/new_recipes.py --published } else { python tools/new_recipes.py --published }
Write-Host "[1/4] Tests passed. Staging release paths only..."
$allowed = @("CHANGELOG.md", "README.md", "publish.ps1", "reset-lab.ps1", "tools", "tests", "user-level-hooks", "user-level-skills", "project-template", "second-brain-template", "docs", "i18n")
$changed = @(git diff --name-only --diff-filter=ACMR) + @(git ls-files --others --exclude-standard)
$stage = @()
foreach ($p in $changed) {
  $norm = ($p -replace '\\', '/')
  foreach ($a in $allowed) {
    $prefix = ($a -replace '\\', '/')
    if ($norm -eq $prefix -or $norm.StartsWith($prefix + '/', [System.StringComparison]::OrdinalIgnoreCase)) {
      $stage += $norm
      break
    }
  }
}
$stage = @($stage | Select-Object -Unique)

# 3a. gate: new images and secret patterns (runs BEFORE anything is staged, so a stop leaves the index untouched)
# Images: an image that is not in the last release tag and not listed in docs/approved-images.txt (one repo path per line, '#' comments) stops the release.
$lastTag = (& git.exe describe --tags --abbrev=0 2>$null)
$knownImages = @{}
if ($lastTag) { foreach ($k in @(& git.exe ls-tree -r --name-only $lastTag 2>$null)) { $knownImages[($k -replace '\\', '/')] = $true } }
if (Test-Path "docs\approved-images.txt") {
  foreach ($k in (Get-Content "docs\approved-images.txt" -Encoding UTF8)) { $k = $k.Trim(); if ($k -and -not $k.StartsWith('#')) { $knownImages[($k -replace '\\', '/')] = $true } }
}
$imgExt = '\.(png|jpe?g|gif|webp|bmp|ico|svg|tiff?)$'
$badImages = @($stage | Where-Object { $_ -match $imgExt -and (Test-Path -LiteralPath $_) -and -not $knownImages.ContainsKey($_) })
if ($badImages.Count -gt 0) { throw ("NEW IMAGE not approved: " + ($badImages -join ', ') + ". Check it has no personal data, then add its path to docs/approved-images.txt. Nothing was published.") }
# Secrets: key-like patterns in the text of every file about to be staged (the same shapes privacy_scan.py knows, plus private keys and cloud tokens).
$secretPatterns = [ordered]@{
  "Anthropic/OpenAI key" = '\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}\b'
  "GitHub token"         = '\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b'
  "Google API key"       = '\bAIza[0-9A-Za-z_-]{35}\b'
  "AWS access key"       = '\b(?:AKIA|ASIA)[0-9A-Z]{16}\b'
  "Slack token"          = '\bxox[abprs]-[A-Za-z0-9-]{10,}\b'
  "Private key block"    = '-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----'
}
$secretHits = @()
foreach ($p in $stage) {
  if ($p -match $imgExt -or $p -match '^tests/' -or -not (Test-Path -LiteralPath $p -PathType Leaf)) { continue }
  if ((Get-Item -LiteralPath $p).Length -gt 5MB) { continue }
  $txt = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot $p))
  foreach ($name in $secretPatterns.Keys) { if ($txt -match $secretPatterns[$name]) { $secretHits += "$p ($name)" } }
}
if ($secretHits.Count -gt 0) { throw ("SECRET PATTERN found in: " + ($secretHits -join '; ') + ". Remove it (and rotate the key if it was real). Nothing was published.") }
Write-Host "gate: no new unlisted images, no secret patterns"

foreach ($p in $stage) { Run-Git add -- $p }
Write-Host ("staged " + @($stage | Select-Object -Unique).Count + " release files; personal files outside release paths were left alone")
git -c core.pager=cat diff --cached --quiet
if ($LASTEXITCODE -ne 0) { Write-Host "[2/4] Committing..."; Run-Git commit -m ($title -replace [char]0x2014, "-") }
Write-Host "[3/4] Pushing to GitHub (if nothing happens for a minute, look for a GitHub sign-in window behind this one)..."
# the intake bot commits INTAKE.json / reputation.json to main by itself: bring those in first (they never touch the files of a release)
# main of GitHub must already be inside this branch (plain fast-forward push). A rebase here would rewrite a history with merges, so it is never done.
Run-Git fetch origin main
& git.exe merge-base --is-ancestor origin/main HEAD
if ($LASTEXITCODE -ne 0) { throw "origin/main has commits that this branch does not have: merge it by hand, nothing was pushed" }
Run-Git push origin HEAD

# 4. tag + Release
Write-Host "[4/4] Tag $tag (GitHub creates the Release)..."
Run-Git tag $tag
Run-Git push origin $tag
# The GitHub Release is created by .github/workflows/release.yml when the tag arrives (tests, title and notes from CHANGELOG.md): no gh needed here.
Write-Host "Published $tag. GitHub is now building the Release (about 1 minute): https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases and the run:  https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions"
try { Stop-Transcript | Out-Null } catch { }
