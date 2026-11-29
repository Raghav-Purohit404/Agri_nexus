param(
    [ValidateSet('backup', 'restore')][string]$Action = 'backup',
    [string]$BackupFile = '',
    [string]$SourceDatabase = 'farm_twin',
    [string]$RestoreDatabase = ''
)
$ErrorActionPreference = 'Stop'
$container = 'farm_twin_postgis'

function Invoke-Db([string[]]$CmdArgs) {
    & docker exec $container @CmdArgs
    if ($LASTEXITCODE -ne 0) { throw "docker exec failed ($LASTEXITCODE): $($CmdArgs -join ' ')" }
}

if ($Action -eq 'backup') {
    if (-not $BackupFile) {
        $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
        $BackupFile = Join-Path 'backups' "farm_twin-$stamp.dump"
    }
    $absolute = [IO.Path]::GetFullPath($BackupFile)
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $absolute) | Out-Null
    if (Test-Path -LiteralPath $absolute) { throw "Refusing to overwrite backup: $absolute" }
    $remote = "/tmp/farm-twin-$([guid]::NewGuid().ToString('N')).dump"
    Invoke-Db @('pg_dump', '-U', 'farm_twin', '-d', $SourceDatabase, '-Fc', '-f', $remote)
    & docker cp "${container}:$remote" $absolute
    if ($LASTEXITCODE -ne 0) { throw 'docker cp of backup failed' }
    Invoke-Db @('rm', '-f', $remote)
    Write-Output "Backup created: $absolute"
    exit 0
}

if (-not $BackupFile -or -not (Test-Path -LiteralPath $BackupFile -PathType Leaf)) { throw 'Provide an existing -BackupFile.' }
if (-not $RestoreDatabase -or $RestoreDatabase -eq $SourceDatabase) { throw 'Provide a distinct -RestoreDatabase; source is never a restore target.' }
if ($RestoreDatabase -notmatch '^[a-zA-Z_][a-zA-Z0-9_]{0,62}$') { throw 'Restore database name must use only letters, digits, and underscores.' }
$existing = Invoke-Db @('psql', '-U', 'farm_twin', '-d', 'postgres', '-tAc', "SELECT 1 FROM pg_database WHERE datname='$RestoreDatabase'")
if ($existing -match '1') { throw "Refusing to overwrite existing database: $RestoreDatabase" }
$remote = "/tmp/farm-twin-restore-$([guid]::NewGuid().ToString('N')).dump"
& docker cp ([IO.Path]::GetFullPath($BackupFile)) "${container}:$remote"
if ($LASTEXITCODE -ne 0) { throw 'docker cp of restore file failed' }
Invoke-Db @('createdb', '-U', 'farm_twin', $RestoreDatabase)
Invoke-Db @('pg_restore', '-U', 'farm_twin', '-d', $RestoreDatabase, '--no-owner', '--exit-on-error', $remote)
$count = Invoke-Db @('psql', '-U', 'farm_twin', '-d', $RestoreDatabase, '-tAc', "SELECT count(*) FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog','information_schema')")
Invoke-Db @('rm', '-f', $remote)
if ([int]::Parse(($count | Out-String).Trim()) -le 0) { throw 'Restore completed but no user tables were found.' }
Write-Output "Restore verified: database=$RestoreDatabase tables=$(($count | Out-String).Trim())"
