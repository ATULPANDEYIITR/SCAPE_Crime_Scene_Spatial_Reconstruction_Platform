$ErrorActionPreference = "Stop"

$TempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("scape-smoke-" + [guid]::NewGuid().ToString("N"))
$SourceData = Join-Path $TempRoot "source"
$RestoredData = Join-Path $TempRoot "restored"
$BackupPath = Join-Path $TempRoot "scene-001.scape-backup.json"
$ScapeExecutable = Join-Path (Split-Path -Parent $PSScriptRoot) ".venv\Scripts\scape.exe"
$DesktopExecutable = Join-Path (Split-Path -Parent $PSScriptRoot) ".venv\Scripts\scape-desktop.exe"

if (-not (Test-Path -LiteralPath $ScapeExecutable)) {
    throw "SCAPE is not installed. Run .\scripts\install.ps1 first."
}
if (-not (Test-Path -LiteralPath $DesktopExecutable)) {
    throw "SCAPE desktop entry point was not installed."
}

& $DesktopExecutable --self-test
if ($LASTEXITCODE -ne 0) { throw "Desktop functional self-test failed." }

try {
    New-Item -ItemType Directory -Force -Path $SourceData, $RestoredData | Out-Null

    & $ScapeExecutable --data-dir $SourceData create-scene --scene-id scene-001 --title "Synthetic smoke test"
    if ($LASTEXITCODE -ne 0) { throw "Scene creation failed." }

    & $ScapeExecutable --data-dir $SourceData add-evidence --scene-id scene-001 --item-id marker-001 --label "Synthetic marker" --category marker --x 1 --y 2 --z 3 --metadata '{"source":"smoke-test"}'
    if ($LASTEXITCODE -ne 0) { throw "Evidence recording failed." }

    & $ScapeExecutable --data-dir $SourceData verify --scene-id scene-001
    if ($LASTEXITCODE -ne 0) { throw "Source verification failed." }

    & $ScapeExecutable --data-dir $SourceData backup-scene --scene-id scene-001 --output $BackupPath
    if ($LASTEXITCODE -ne 0) { throw "Scene backup failed." }

    & $ScapeExecutable --data-dir $RestoredData restore-scene --input $BackupPath
    if ($LASTEXITCODE -ne 0) { throw "Scene restore failed." }

    & $ScapeExecutable --data-dir $RestoredData verify --scene-id scene-001
    if ($LASTEXITCODE -ne 0) { throw "Restored scene verification failed." }

    Write-Host "SCAPE synthetic backup/restore smoke test passed."
}
finally {
    if (Test-Path -LiteralPath $TempRoot) {
        Remove-Item -LiteralPath $TempRoot -Recurse -Force
    }
}
