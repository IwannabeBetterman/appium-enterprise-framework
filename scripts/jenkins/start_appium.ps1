param(
    [int]$Port = 4723,
    [int]$WaitSeconds = 15,
    [string]$LogFile = "appium-ci.log"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

& "$PSScriptRoot\stop_appium.ps1" -Port $Port

Write-Host "Starting Appium on port $Port..."
$logPath = Join-Path $ProjectRoot $LogFile
Start-Process -FilePath "appium" `
    -ArgumentList @("--port", $Port, "--log", $logPath) `
    -WindowStyle Hidden

$statusUrl = "http://127.0.0.1:$Port/status"
$ready = $false

for ($i = 1; $i -le $WaitSeconds; $i++) {
    Start-Sleep -Seconds 1
    try {
        $response = Invoke-RestMethod -Uri $statusUrl -Method Get -TimeoutSec 3
        if ($response.value.ready -eq $true) {
            $ready = $true
            break
        }
    } catch {
        Write-Host "Waiting for Appium... ($i/$WaitSeconds)"
    }
}

if (-not $ready) {
    Write-Error "Appium failed to start within ${WaitSeconds}s. Check $logPath"
}

Write-Host "Appium is ready at $statusUrl"
