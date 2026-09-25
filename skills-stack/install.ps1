# skills-stack installer for Windows (PowerShell)
# Run: .\install.ps1
# This script installs all CLI tools and skills for a fresh pi setup.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Write-Host "`n=== Skills Stack Installer for Windows ===" -ForegroundColor Cyan
Write-Host ""

# --- Check prerequisites ---
Write-Host "[1/6] Checking prerequisites..." -ForegroundColor Yellow

$tools = @()
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Write-Host "  ✗ Node.js not found" } else { $tools += "node" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { Write-Host "  ✗ npm not found" } else { $tools += "npm" }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Host "  ✗ git not found" } else { $tools += "git" }
if (-not (Get-Command npx -ErrorAction SilentlyContinue)) { Write-Host "  ✗ npx not found" } else { $tools += "npx" }

if ($tools.Count -lt 4) {
    Write-Host "`n  ERROR: Missing required tools. Install Node.js 18+ and Git first.`n" -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ Node.js, npm, npx, git available" -ForegroundColor Green

# --- Install CLI tools ---
Write-Host "`n[2/6] Installing CLI tools..." -ForegroundColor Yellow

# OCR (open-code-review)
Write-Host "  Installing ocr (open-code-review)..."
npm install -g @alibaba-group/open-code-review --allow-scripts 2>$null
if (Get-Command ocr -ErrorAction SilentlyContinue) {
    $ver = & ocr --version 2>$null
    Write-Host "  ✓ ocr installed: $ver" -ForegroundColor Green
} else {
    Write-Host "  ✗ ocr install failed" -ForegroundColor Red
}

# BrowserSkill CLI
if (-not (Get-Command bsk -ErrorAction SilentlyContinue)) {
    Write-Host "  Installing bsk (BrowserSkill)..."
    try {
        irm https://raw.githubusercontent.com/Tencent/BrowserSkill/main/install.ps1 | iex
        Write-Host "  ✓ bsk installed" -ForegroundColor Green
    } catch {
        Write-Host "  ✗ bsk install failed: $_" -ForegroundColor Red
    }
} else {
    $ver = & bsk --version 2>$null
    Write-Host "  ✓ bsk already installed: $ver" -ForegroundColor Green
}

# --- Install skills ---
Write-Host "`n[3/6] Installing skills (this may take 2-3 minutes)..." -ForegroundColor Yellow

$packages = @(
    "affaan-m/ECC",
    "cloudflare/security-audit-skill",
    "addyosmani/agent-skills",
    "tt-a1i/archify",
    "Tencent/BrowserSkill",
    "alibaba/open-code-review",
    "vectorize-io/hindsight"
)

foreach ($pkg in $packages) {
    Write-Host "  Installing $pkg..." -NoNewline
    $result = npx skills add $pkg -g --agent '*' -y 2>&1
    if ($result -match "Done!") {
        Write-Host " ✓" -ForegroundColor Green
    } else {
        Write-Host " (partial)" -ForegroundColor Yellow
    }
}

# Tech Leads Club (large, may time out — retry once)
Write-Host "  Installing tech-leads-club/agent-skills..." -NoNewline
$result = npx skills add tech-leads-club/agent-skills -g --agent '*' -y 2>&1
if ($result -match "Done!") {
    Write-Host " ✓" -ForegroundColor Green
} else {
    Write-Host " (retrying)..." -NoNewline
    Start-Sleep -Seconds 5
    $result = npx skills add tech-leads-club/agent-skills -g --agent '*' -y 2>&1
    if ($result -match "Done!") { Write-Host " ✓" -ForegroundColor Green }
    else { Write-Host " ✗" -ForegroundColor Red }
}

# --- Copy custom config ---
Write-Host "`n[4/6] Deploying custom configuration..." -ForegroundColor Yellow

$raincodeAgents = "$env:USERPROFILE\.raincode\agents"
$agentsDir = Join-Path $PSScriptRoot "agents"
$configDir = Join-Path $PSScriptRoot "config"

if (Test-Path $agentsDir) {
    Get-ChildItem $agentsDir -Filter "*.md" | ForEach-Object {
        Copy-Item $_.FullName (Join-Path $raincodeAgents $_.Name) -Force
        Write-Host "  ✓ $($_.Name)" -ForegroundColor Green
    }
}

if (Test-Path $configDir) {
    if (Test-Path (Join-Path $configDir "raincode-agents.md")) {
        Copy-Item (Join-Path $configDir "raincode-agents.md") "$env:USERPROFILE\.raincode\AGENTS.md" -Force
        Write-Host "  ✓ AGENTS.md (raincode)" -ForegroundColor Green
    }
    if (Test-Path (Join-Path $configDir "project-agents.md")) {
        Copy-Item (Join-Path $configDir "project-agents.md") ".\AGENTS.md" -Force
        Write-Host "  ✓ AGENTS.md (project)" -ForegroundColor Green
    }
}

# Custom skills
$skillsDir = Join-Path $env:USERPROFILE ".agents\skills"
$customSkillsDir = Join-Path $PSScriptRoot "skills"
if (Test-Path $customSkillsDir) {
    Get-ChildItem $customSkillsDir -Recurse -Filter "SKILL.md" | ForEach-Object {
        $destDir = Join-Path $skillsDir $_.Directory.Name
        if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
        Copy-Item $_.FullName (Join-Path $destDir "SKILL.md") -Force
        Write-Host "  ✓ $($_.Directory.Name)/SKILL.md" -ForegroundColor Green
    }
}

# --- Verify ---
Write-Host "`n[5/6] Verification..." -ForegroundColor Yellow

$totalSkills = (Get-ChildItem $skillsDir -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }).Count
Write-Host "  Skills installed: $totalSkills" -ForegroundColor $(if ($totalSkills -ge 400) { "Green" } else { "Yellow" })

$ocrOk = Get-Command ocr -ErrorAction SilentlyContinue
$bskOk = Get-Command bsk -ErrorAction SilentlyContinue
Write-Host "  ocr CLI: $(if ($ocrOk) { '✓' } else { '✗' })"
Write-Host "  bsk CLI: $(if ($bskOk) { '✓' } else { '✗' })"

# --- Next steps ---
Write-Host "`n[6/6] Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  1. Install BrowserSkill extension:" -ForegroundColor White
Write-Host "     Chrome: https://chromewebstore.google.com/detail/hhcmgoofomhgciiibhipgmgkgnoenaoi"
Write-Host "     Edge:   https://microsoftedge.microsoft.com/addons/detail/browserskill/emacgiaaaiojkkpkddmmdfhmokgmnikg"
Write-Host ""
Write-Host "  2. Verify connection:"
Write-Host "     bsk doctor"
Write-Host ""
Write-Host "  3. Optional — Hindsight memory (long-term):"
Write-Host "     uvx hindsight-embed configure"
Write-Host "     uvx hindsight-embed daemon start"
Write-Host ""
Write-Host "  4. Optional — ECC hooks:"
Write-Host "     npx ecc-universal setup"
Write-Host ""
Write-Host "  5. Restart pi for skills to be discovered"
Write-Host ""

Write-Host "=== Installation complete! ===" -ForegroundColor Green
