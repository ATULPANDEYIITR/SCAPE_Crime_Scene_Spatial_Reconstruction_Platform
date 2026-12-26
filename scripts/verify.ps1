$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$VenvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (Test-Path -LiteralPath $VenvPython) {
    $PythonExecutable = $VenvPython
} else {
    $PythonCommand = Get-Command python -ErrorAction Stop
    $PythonExecutable = $PythonCommand.Source
}

Push-Location $Root
try {
    & $PythonExecutable -m ruff check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff checks failed." }

    & $PythonExecutable -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw "Test suite failed." }

    & $PythonExecutable -m compileall -q src main.py tests
    if ($LASTEXITCODE -ne 0) { throw "Python bytecode compilation failed." }

    Write-Host "SCAPE development verification passed."
}
finally {
    Pop-Location
}
