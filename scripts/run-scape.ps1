$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$ScapeExecutable = Join-Path $Root ".venv\Scripts\scape.exe"

if (-not (Test-Path -LiteralPath $ScapeExecutable)) {
    throw "SCAPE is not installed in this checkout. Run .\scripts\install.ps1 first."
}

if ([string]::IsNullOrWhiteSpace($env:SCAPE_DATA_DIR)) {
    $env:SCAPE_DATA_DIR = Join-Path $env:LOCALAPPDATA "SCAPE\data\scenes"
}

New-Item -ItemType Directory -Force -Path $env:SCAPE_DATA_DIR | Out-Null

& $ScapeExecutable @args
exit $LASTEXITCODE
