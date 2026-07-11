$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

Write-Host "Starting full Docker stack (Jenkins + Appium)..."
docker compose up -d jenkins appium

Write-Host ""
Write-Host "Services:"
Write-Host "  Jenkins : http://localhost:8080"
Write-Host "  Appium  : http://localhost:4723/status"
Write-Host ""
Write-Host "Run smoke tests:"
Write-Host "  .\scripts\docker\run_smoke.ps1"
Write-Host ""
Write-Host "Get Jenkins initial password:"
Write-Host "  docker exec appium-jenkins cat /var/jenkins_home/secrets/initialAdminPassword"
