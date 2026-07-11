#!/usr/bin/env pwsh
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$ResultsDir = Join-Path $ProjectRoot "reports\allure-results"
$ReportDir = Join-Path $ProjectRoot "reports\allure-report"

if (-not (Get-Command allure -ErrorAction SilentlyContinue)) {
    Write-Error "allure CLI not found. Install it first: npm install -g allure-commandline"
    exit 1
}

if (-not (Test-Path $ResultsDir) -or -not (Get-ChildItem $ResultsDir -ErrorAction SilentlyContinue)) {
    Write-Error "No Allure results found in $ResultsDir. Run tests first."
    exit 1
}

Write-Host "Generating Allure report..."
allure generate $ResultsDir -o $ReportDir --clean
Write-Host "Report generated at: $ReportDir"
Write-Host "Open with: allure open $ReportDir"
