# Publish the Lumesova website: rebuild, commit, push to GitHub, then tell Vercel to deploy.
# Usage (from the lumesova-website folder):   .\tools\publish.ps1 "What changed"
# Needs: Python, Git, GitHub CLI signed in as a collaborator, and the private file .deploy-hook
# (the Vercel deploy hook URL - kept only on this computer, never committed).
param([string]$Message = "Update website")
$ErrorActionPreference = "Continue"   # git prints progress on stderr; check exit codes instead
function Assert-Ok($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed (exit $LASTEXITCODE)" } }
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
Set-Location (Split-Path $PSScriptRoot -Parent)

python tools\build.py; Assert-Ok "Build"
git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { git commit -m $Message; Assert-Ok "Commit" } else { Write-Host "No file changes to commit." }
git push 2>&1 | Out-Host; Assert-Ok "Push"

if (-not (Test-Path .deploy-hook)) { throw "Missing .deploy-hook (Vercel deploy hook URL). Create it in Vercel > Project > Settings > Git > Deploy Hooks." }
$hook = (Get-Content .deploy-hook -Raw).Trim()
$job = Invoke-RestMethod -Method Post -Uri $hook
Write-Host "Vercel deploy started (job $($job.job.id)). lumesova.com updates in about a minute."

# Ping Bing/Yandex/etc. once the new version is live
Start-Sleep -Seconds 60
& "$PSScriptRoot\indexnow.ps1"
