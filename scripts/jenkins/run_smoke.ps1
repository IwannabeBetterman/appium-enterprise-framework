param(
    [string]$Platform = "android",
    [string]$Env = "dev",
    [string]$Device = "emulator-5554",
    [string]$TestPath = "tests/android/test_home.py -m smoke",
    [int]$Reruns = 1
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

$pytestExe = Join-Path $ProjectRoot ".venv\Scripts\pytest.exe"
if (-not (Test-Path $pytestExe)) {
    Write-Error "pytest not found at $pytestExe. Run pip install -r requirements.txt first."
}

$pytestArgs = [System.Collections.ArrayList]@()
foreach ($part in ($TestPath -split '\s+')) {
    if ($part) { [void]$pytestArgs.Add($part) }
}
[void]$pytestArgs.AddRange(@("--platform=$Platform", "--env=$Env", "--device=$Device", "-v", "--reruns", $Reruns))

Write-Host "Running: $pytestExe $($pytestArgs -join ' ')"
& $pytestExe @pytestArgs
exit $LASTEXITCODE
