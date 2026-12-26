$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$DesktopExecutable = Join-Path $Root ".venv\Scripts\scape-desktop.exe"

if (-not (Test-Path -LiteralPath $DesktopExecutable)) {
    throw "SCAPE desktop app is not installed. Run .\scripts\install.ps1 first."
}

if ([string]::IsNullOrWhiteSpace($env:SCAPE_DATA_DIR)) {
    $env:SCAPE_DATA_DIR = Join-Path $env:LOCALAPPDATA "SCAPE\data\scenes"
}

New-Item -ItemType Directory -Force -Path $env:SCAPE_DATA_DIR | Out-Null

& $DesktopExecutable @args
exit $LASTEXITCODE
