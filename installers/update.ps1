<#
.SYNOPSIS
    One-click updater for installed socratic-k12-tutor skills across WorkBuddy, Antigravity, Codex, CodeBuddy, Claude Code, and Cursor.
.EXAMPLE
    .\installers\update.ps1
    .\installers\update.ps1 -LocalOnly
    .\installers\update.ps1 -InstallTTS
#>

param(
    [switch]$LocalOnly,
    [switch]$InstallTTS,
    [string]$Proxy = "http://127.0.0.1:7897"
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillSource = Join-Path $RepoRoot "skills\socratic-k12-tutor"
$ManifestPath = Join-Path $RepoRoot "plugin.json"

if (-not (Test-Path (Join-Path $SkillSource "SKILL.md"))) {
    throw "Cannot find skill source at: $SkillSource"
}

if (-not $LocalOnly -and (Test-Path (Join-Path $RepoRoot ".git"))) {
    Push-Location $RepoRoot
    try {
        $origin = git remote get-url origin 2>$null
        if ($origin) {
            Write-Host "=== Pulling latest socratic-k12-tutor from GitHub ===" -ForegroundColor Cyan
            $pulled = $false
            try {
                git pull --ff-only origin main
                if ($LASTEXITCODE -eq 0) { $pulled = $true }
            } catch {}

            if (-not $pulled -and $Proxy) {
                Write-Host "  Direct pull failed; retrying via proxy $Proxy ..." -ForegroundColor Yellow
                git -c "http.proxy=$Proxy" -c "https.proxy=$Proxy" pull --ff-only origin main
                if ($LASTEXITCODE -ne 0) {
                    Write-Warning "git pull failed. Continuing with local files..."
                }
            }
        }
    } finally {
        Pop-Location
    }
}

$Version = "unknown"
if (Test-Path $ManifestPath) {
    $Version = (Get-Content $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json).version
}

$Candidates = @(
    @{ Name = "WorkBuddy";   Path = (Join-Path $HOME ".workbuddy\skills\socratic-k12-tutor") },
    @{ Name = "Antigravity"; Path = (Join-Path $HOME ".gemini\config\skills\socratic-k12-tutor") },
    @{ Name = "Codex";       Path = (Join-Path $HOME ".codex\skills\socratic-k12-tutor") },
    @{ Name = "CodeBuddy";   Path = (Join-Path $HOME ".codebuddy\skills\socratic-k12-tutor") },
    @{ Name = "Claude Code"; Path = (Join-Path $HOME ".claude\skills\socratic-k12-tutor") },
    @{ Name = "Cursor";      Path = (Join-Path $HOME ".cursor\skills\socratic-k12-tutor") }
)

Write-Host "=== Updating installed socratic-k12-tutor (v$Version) ===" -ForegroundColor Cyan
$UpdatedCount = 0

foreach ($item in $Candidates) {
    if (Test-Path $item.Path) {
        Remove-Item -Path $item.Path -Recurse -Force
        Copy-Item -Path $SkillSource -Destination $item.Path -Recurse -Force
        Write-Host "  [UPDATED] $($item.Name) -> $($item.Path) (v$Version)" -ForegroundColor Green
        $UpdatedCount++
    }
}

if ($UpdatedCount -eq 0) {
    Write-Host "  No existing user-level installations found. Installing to WorkBuddy, Antigravity, and Codex..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "install.ps1") -Target antigravity,codex,workbuddy -Scope user -InstallTTS:$InstallTTS
    exit $LASTEXITCODE
}

if ($InstallTTS) {
    Write-Host ""
    Write-Host "=== Updating optional neural TTS dependency (edge-tts) ===" -ForegroundColor Cyan
    python -m pip install -U -r (Join-Path $SkillSource "scripts\requirements-tts.txt")
}

Write-Host ""
Write-Host "Done! Updated $UpdatedCount installation(s) to v$Version. Start a new chat session in WorkBuddy/Agent to use the latest version." -ForegroundColor Cyan
