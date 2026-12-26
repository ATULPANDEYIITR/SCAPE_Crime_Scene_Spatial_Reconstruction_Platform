param(
    [string]$InstallDirectory = (Split-Path -Parent $PSScriptRoot),
    [string]$DataDirectory = (Join-Path $env:LOCALAPPDATA "SCAPE\data\scenes")
)

$ErrorActionPreference = "Stop"

$Root = (Resolve-Path -LiteralPath $InstallDirectory).Path
$PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($PythonLauncher) {
    $PythonExecutable = $PythonLauncher.Source
    $PythonArguments = @("-3")
} else {
    $PythonCommand = Get-Command python -ErrorAction Stop
    $PythonExecutable = $PythonCommand.Source
    $PythonArguments = @()
}

& $PythonExecutable @PythonArguments -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw "SCAPE requires Python 3.11 or newer."
}

$VenvDirectory = Join-Path $Root ".venv"
$VenvPython = Join-Path $VenvDirectory "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $VenvPython)) {
    & $PythonExecutable @PythonArguments -m venv $VenvDirectory
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the SCAPE virtual environment."
    }
}

& $VenvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw "Could not update pip in the SCAPE virtual environment."
}

& $VenvPython -m pip install $Root
if ($LASTEXITCODE -ne 0) {
    throw "SCAPE installation failed."
}

New-Item -ItemType Directory -Force -Path $DataDirectory | Out-Null

Write-Host ""
Write-Host "SCAPE installation completed."
Write-Host "Application: $Root"
Write-Host "Data folder: $DataDirectory"
Write-Host "CLI: .\scripts\run-scape.ps1 --help"
Write-Host "Desktop: .\scripts\run-desktop.ps1"
