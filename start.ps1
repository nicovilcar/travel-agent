$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCmd = "py"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = "python"
} else {
    Write-Host "Python 3.11 o superior no esta instalado."
    exit 1
}

if (!(Test-Path ".venv")) {
    & $pythonCmd -m venv .venv
}

.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Write-Host ""
Write-Host "Aplicacion lista en: http://127.0.0.1:8000/"
Write-Host "Para apagarla, pulsa Control + C."
Write-Host ""

uvicorn app:app --reload
