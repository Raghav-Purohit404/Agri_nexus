# Local run orchestrator. Secrets are loaded into this process only and never printed.
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $projectRoot
$envFile = Join-Path $projectRoot '.env'
if (-not (Test-Path -LiteralPath $envFile)) { throw '.env is missing; create it from .env.example and generate local secrets.' }
foreach ($entry in Get-Content -LiteralPath $envFile) {
    $line = $entry.Trim()
    if (-not $line -or $line.StartsWith('#')) { continue }
    $equals = $line.IndexOf('=')
    if ($equals -le 0) { continue }
    $name = $line.Substring(0, $equals).Trim()
    $value = $line.Substring($equals + 1).Trim()
    [Environment]::SetEnvironmentVariable($name, $value, 'Process')
}
$env:FARM_TWIN_CORS_ORIGINS = $env:CORS_ORIGINS
$python = Join-Path $projectRoot '.venv311\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Pinned Python environment .venv311 is missing.' }
$apiPort = [int]$env:API_PORT
$frontendPort = [int]$env:FRONTEND_PORT
$apiUrl = "http://127.0.0.1:$apiPort"
$frontendUrl = "http://127.0.0.1:$frontendPort"
$logDir = Join-Path $projectRoot 'logs'
New-Item -ItemType Directory -Force $logDir | Out-Null
$pidFile = Join-Path $projectRoot '.run\processes.json'
New-Item -ItemType Directory -Force (Split-Path $pidFile) | Out-Null
$started = @{}

try {
    docker version --format '{{.Server.Version}}' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Docker Engine is unavailable.' }
    docker compose up -d postgis
    if ($LASTEXITCODE -ne 0) { throw 'PostGIS container did not start.' }
    $healthy = $false
    for ($i = 0; $i -lt 60; $i++) {
        $containerId = docker compose ps -q postgis
        if ($containerId) {
            $health = docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}starting{{end}}' $containerId
            if ($health -eq 'healthy') { $healthy = $true; break }
        }
        Start-Sleep -Seconds 2
    }
    if (-not $healthy) { throw 'PostGIS did not become healthy within 120 seconds.' }

    & $python -m alembic upgrade head
    if ($LASTEXITCODE -ne 0) { throw 'Alembic migration failed.' }
    & $python scripts/seed_demo.py
    if ($LASTEXITCODE -ne 0) { throw 'Demo seed failed.' }

    $api = Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','farm_twin.api.runtime:app','--host','127.0.0.1','--port',"$apiPort") `
        -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logDir 'api.log') -RedirectStandardError (Join-Path $logDir 'api.err.log')
    $started.api = @{ pid = $api.Id; start = $api.StartTime.ToUniversalTime().Ticks }
    $worker = Start-Process -FilePath $python -ArgumentList @('-m','farm_twin.api.worker') `
        -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logDir 'worker.log') -RedirectStandardError (Join-Path $logDir 'worker.err.log')
    $started.worker = @{ pid = $worker.Id; start = $worker.StartTime.ToUniversalTime().Ticks }

    $npm = (Get-Command npm.cmd -ErrorAction Stop).Source
    if (-not (Test-Path (Join-Path $projectRoot 'frontend\node_modules'))) {
        $install = Start-Process -FilePath $npm -ArgumentList @('install','--no-audit','--no-fund') -WorkingDirectory (Join-Path $projectRoot 'frontend') -NoNewWindow -PassThru -Wait
        if ($install.ExitCode -ne 0) { throw 'npm install failed.' }
    }
    $frontend = Start-Process -FilePath $npm -ArgumentList @('run','dev','--','--host','127.0.0.1','--port',"$frontendPort") `
        -WorkingDirectory (Join-Path $projectRoot 'frontend') -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logDir 'frontend.log') -RedirectStandardError (Join-Path $logDir 'frontend.err.log')
    $started.frontend = @{ pid = $frontend.Id; start = $frontend.StartTime.ToUniversalTime().Ticks }
    $started | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $pidFile

    $ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        try {
            $healthResponse = Invoke-RestMethod -Uri "$apiUrl/health" -TimeoutSec 2
            $readyResponse = Invoke-RestMethod -Uri "$apiUrl/ready" -TimeoutSec 2
            $frontendResponse = Invoke-WebRequest -Uri $frontendUrl -TimeoutSec 2 -UseBasicParsing
            if ($healthResponse.status -eq 'ok' -and $readyResponse.status -eq 'ready' -and $frontendResponse.StatusCode -eq 200) {
                $ready = $true; break
            }
        } catch { }
        Start-Sleep -Seconds 2
    }
    if (-not $ready) { throw "API/frontend did not become ready. Inspect logs in $logDir." }

    Write-Host "API:      $apiUrl"
    Write-Host "Frontend: $frontendUrl"
    Write-Host 'Demo users: farmer, adviser, viewer, admin (passwords are in ignored .env.local-credentials).'
    Start-Process $frontendUrl
} catch {
    foreach ($record in $started.Values) {
        try { Stop-Process -Id ([int]$record.pid) -Force -ErrorAction SilentlyContinue } catch { }
    }
    throw
}
