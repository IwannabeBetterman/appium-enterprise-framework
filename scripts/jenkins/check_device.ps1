param(
    [string]$Device = "emulator-5554"
)

$ErrorActionPreference = "Stop"

Write-Host "Checking adb devices..."
adb devices

$devices = adb devices | Select-String -Pattern "^\S+\s+device$" | ForEach-Object { ($_ -split "\s+")[0] }
if ($devices -notcontains $Device) {
    Write-Error "Device '$Device' not found or not ready. Available: $($devices -join ', ')"
}

Write-Host "Device '$Device' is online."
adb -s $Device shell getprop ro.build.version.release
adb -s $Device shell getprop ro.product.model
