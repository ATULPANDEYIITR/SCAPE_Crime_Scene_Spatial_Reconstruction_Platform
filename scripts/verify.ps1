$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Push-Location $Root
try {
    python -m ruff check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff checks failed." }

    python -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw "Test suite failed." }

    python -m compileall -q src main.py tests
    if ($LASTEXITCODE -ne 0) { throw "Python bytecode compilation failed." }

    Write-Host "SCAPE development verification passed."
}
finally {
    Pop-Location
}
