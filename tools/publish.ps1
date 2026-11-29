# Publish the Lumesova website: rebuild, commit, push to GitHub, then tell Vercel to deploy.
# Usage (from the lumesova-website folder):   .\tools\publish.ps1 "What changed"
# Needs: Python, Git, GitHub CLI signed in as a collaborator, and the private file .deploy-hook
# (the Vercel deploy hook URL - kept only on this computer, never committed).
param([string]$Message = "Update website")
$ErrorActionPreference = "Stop"
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
Set-Location (Split-Path $PSScriptRoot -Parent)

python tools\build.py
git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { git commit -m $Message } else { Write-Host "No file changes to commit." }
git push

if (-not (Test-Path .deploy-hook)) { throw "Missing .deploy-hook (Vercel deploy hook URL). Create it in Vercel > Project > Settings > Git > Deploy Hooks." }
$hook = (Get-Content .deploy-hook -Raw).Trim()
$job = Invoke-RestMethod -Method Post -Uri $hook
Write-Host "Vercel deploy started (job $($job.job.id)). lumesova.com updates in about a minute."
