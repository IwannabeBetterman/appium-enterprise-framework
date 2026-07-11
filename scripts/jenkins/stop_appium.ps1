param(
    [int]$Port = 4723
)

$connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
if (-not $connections) {
    Write-Host "No process listening on port $Port."
    return
}

$pids = $connections.OwningProcess | Sort-Object -Unique
foreach ($procId in $pids) {
    try {
        Stop-Process -Id $procId -Force -ErrorAction Stop
        Write-Host "Stopped process $procId on port $Port."
    } catch {
        Write-Warning "Failed to stop process ${procId}: $_"
    }
}
