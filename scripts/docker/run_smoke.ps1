param(
    [string]$Env = "docker",
    [string]$Device = "host.docker.internal:5554",
    [string]$TestPath = "tests/android/test_home.py -m smoke",
    [int]$Reruns = 1
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

Write-Host "Starting Appium container..."
docker compose up -d appium
docker compose ps

Write-Host "Waiting for Appium healthcheck..."
Start-Sleep -Seconds 15

$pytestArgs = ($TestPath -split '\s+') + @(
    "--platform=android",
    "--env=$Env",
    "--device=$Device",
    "-v",
    "--reruns",
    $Reruns
)

Write-Host "Running tests in container: docker compose run --rm test-runner pytest $($pytestArgs -join ' ')"
docker compose run --rm test-runner pytest @pytestArgs
exit $LASTEXITCODE
