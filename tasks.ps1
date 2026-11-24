<#
.SYNOPSIS
  Project task runner for Windows PowerShell.
.EXAMPLE
  .\tasks.ps1 test
  .\tasks.ps1 lint
  .\tasks.ps1 status
  .\tasks.ps1 up
  .\tasks.ps1 down
#>

param(
    [Parameter(Position=0)]
    [ValidateSet("test", "lint", "status", "test-index", "check-halo", "up", "down")]
    [string]$Command = "test"
)

$ErrorActionPreference = "Stop"
$PYTHON = ".\.venv311\Scripts\python.exe"
if (-not (Test-Path $PYTHON)) {
    $PYTHON = "python"
}

switch ($Command) {
    "test" {
        Write-Host "Running pytest suite..." -ForegroundColor Cyan
        & $PYTHON -m pytest
    }
    "lint" {
        Write-Host "Running ruff and mypy checks..." -ForegroundColor Cyan
        & $PYTHON -m ruff check farm_twin tests tools
        & $PYTHON -m mypy farm_twin/halo tests/halo tests/test_golden_pv.py tests/test_migrations.py tests/test_test_index_freshness.py
    }
    "status" {
        Write-Host "Regenerating and displaying status..." -ForegroundColor Cyan
        & $PYTHON tools/gen_status.py
        Get-Content docs/STATUS.md | Select-Object -First 30
    }
    "test-index" {
        Write-Host "Checking / regenerating test index..." -ForegroundColor Cyan
        & $PYTHON tools/gen_test_index.py
    }
    "check-halo" {
        Write-Host "Checking HALO docstrings..." -ForegroundColor Cyan
        & $PYTHON tools/check_halo_docstrings.py
    }
    "up" {
        Write-Host "Starting PostGIS daemon via Docker Compose..." -ForegroundColor Cyan
        docker compose up -d postgis
    }
    "down" {
        Write-Host "Stopping Docker Compose services..." -ForegroundColor Cyan
        docker compose down
    }
}
