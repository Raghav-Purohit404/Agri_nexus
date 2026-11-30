param([switch]$StopDatabase)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$pidFile = Join-Path $projectRoot '.run\processes.json'
if (Test-Path -LiteralPath $pidFile) {
    $records = Get-Content -LiteralPath $pidFile -Raw | ConvertFrom-Json
    foreach ($name in @('frontend','worker','api')) {
        $record = $records.$name
        if ($null -eq $record) { continue }
        $process = Get-Process -Id ([int]$record.pid) -ErrorAction SilentlyContinue
        if ($process -and $process.StartTime.ToUniversalTime().Ticks -eq [long]$record.start) {
            Stop-Process -Id $process.Id -Force
            Write-Host "Stopped $name process $($record.pid)."
        }
    }
    Remove-Item -LiteralPath $pidFile -Force
}
if ($StopDatabase) {
    docker compose stop postgis
    if ($LASTEXITCODE -ne 0) { throw 'Could not stop PostGIS.' }
}
