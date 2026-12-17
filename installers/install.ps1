<#
.SYNOPSIS
    One-click installer for socratic-k12-tutor across Antigravity, Codex, WorkBuddy, CodeBuddy, Claude Code, and Cursor.
.EXAMPLE
    .\installers\install.ps1 -Target all -Scope user
    .\installers\install.ps1 -Target antigravity,codex,workbuddy -Scope user -InstallTTS
#>

param(
    [ValidateSet("all", "antigravity", "codex", "workbuddy", "codebuddy", "claude", "cursor")]
    [string[]]$Target = @("all"),

    [ValidateSet("user", "project")]
    [string]$Scope = "user",

    [string]$ProjectDir = (Get-Location).Path,

    [switch]$InstallTTS
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillSource = Join-Path $RepoRoot "skills\socratic-k12-tutor"

if (-not (Test-Path (Join-Path $SkillSource "SKILL.md"))) {
    throw "Cannot find skill source at: $SkillSource"
}

$Targets = if ($Target -contains "all") {
    @("antigravity", "codex", "workbuddy", "codebuddy", "claude", "cursor")
} else {
    $Target
}

function Get-DestinationPath([string]$Platform) {
    $Base = if ($Scope -eq "user") { $HOME } else { $ProjectDir }
    switch ($Platform) {
        "antigravity" {
            if ($Scope -eq "user") { return Join-Path $Base ".gemini\config\skills\socratic-k12-tutor" }
            else { return Join-Path $Base ".agents\skills\socratic-k12-tutor" }
        }
        "codex"     { return Join-Path $Base ".codex\skills\socratic-k12-tutor" }
        "workbuddy" { return Join-Path $Base ".workbuddy\skills\socratic-k12-tutor" }
        "codebuddy" { return Join-Path $Base ".codebuddy\skills\socratic-k12-tutor" }
        "claude"    { return Join-Path $Base ".claude\skills\socratic-k12-tutor" }
        "cursor"    { return Join-Path $Base ".cursor\skills\socratic-k12-tutor" }
    }
}

Write-Host "=== Installing socratic-k12-tutor ($Scope scope) ===" -ForegroundColor Cyan

foreach ($Platform in $Targets) {
    $Dest = Get-DestinationPath $Platform
    $Parent = Split-Path -Parent $Dest
    if (-not (Test-Path $Parent)) {
        New-Item -ItemType Directory -Path $Parent -Force | Out-Null
    }
    if (Test-Path $Dest) {
        Remove-Item -Path $Dest -Recurse -Force
    }
    Copy-Item -Path $SkillSource -Destination $Dest -Recurse -Force
    Write-Host "  [OK] $Platform -> $Dest" -ForegroundColor Green
}

if ($InstallTTS) {
    Write-Host ""
    Write-Host "=== Installing optional neural TTS dependency (edge-tts) ===" -ForegroundColor Cyan
    $ReqFile = Join-Path $SkillSource "scripts\requirements-tts.txt"
    python -m pip install -r $ReqFile
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] edge-tts installed! Neural Chinese teacher voices enabled." -ForegroundColor Green
    } else {
        Write-Warning "edge-tts installation returned non-zero exit code. Browser Web Speech API fallback still works out of the box."
    }
}

Write-Host ""
Write-Host "Done! Restart or refresh your Agent client to activate socratic-k12-tutor." -ForegroundColor Cyan
