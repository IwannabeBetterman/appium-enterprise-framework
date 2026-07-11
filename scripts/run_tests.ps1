#!/usr/bin/env pwsh
param(
    [string]$Platform = "android",
    [string]$Env = "dev",
    [int]$Workers = 1,
    [int]$Reruns = 0
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

$cmd = "pytest tests/$Platform/ --platform=$Platform --env=$Env -v"

if ($Workers -gt 1) {
    $cmd += " -n $Workers"
}

if ($Reruns -gt 0) {
    $cmd += " --reruns $Reruns"
}

Write-Host "Running: $cmd"
Set-Location $ProjectRoot
Invoke-Expression $cmd

Write-Host ""
Write-Host "To view Allure report:"
Write-Host "  allure serve reports/allure-results"
